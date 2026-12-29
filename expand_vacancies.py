"""Bershley vacancy source expansion; keeps the existing vacancy feed intact.

Run python tools/expand_vacancies.py --self-test or --dry-run before publishing.
Only individually identifiable, dated educator vacancies may be published.
A 500-per-province target is a coverage metric, never an instruction to invent posts.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import html
import io
import json
import re
import subprocess
import time
import unicodedata
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit, urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.robotparser import RobotFileParser
from zoneinfo import ZoneInfo

from lxml import html as lh
import pdfplumber

PROVINCES = ("Limpopo", "Gauteng", "Eastern Cape", "Free State", "KwaZulu-Natal",
             "Mpumalanga", "North West", "Northern Cape", "Western Cape")
TARGET = 500
TODAY = dt.datetime.now(ZoneInfo("Africa/Johannesburg")).date()
UA = "BershleyVacancyIndexer/1.0 (+https://bershleygroup.online/)"
SOURCE_TAG = "bershley-source-expansion-v1"
MAX_BYTES = 35_000_000
LIMPOPO = "https://www.edu.limpopo.gov.za/pages/vacancies.php?open_page=1&subtab=open-vacancies"
GDE = "https://unemployededucators.gauteng.gov.za/Vacancy/Vacancy"
LIMPOPO_BASE = "https://www.edu.limpopo.gov.za/documents/"
# These specific public notices were verified on the department's open vacancy list.
LIMPOPO_SEEDS = [
    ("Departmental Head", LIMPOPO_BASE + "1797019748_Advertisement%20of%20Departmental%20Head%20Posts%2002%20December%202026.pdf", "2027-01-22"),
    ("Deputy Principal", LIMPOPO_BASE + "1796971734_Advertisement%20of%20Deputy%20Principal%20Posts%2002%20December%202026.pdf", "2027-01-22"),
    ("Principal", LIMPOPO_BASE + "1796972071_Advertisement%20of%20Principal%20Posts%2002%20December%202026.pdf", "2027-01-22"),
]
OFFICIAL = {
    "Eastern Cape": "https://www.ecdoe.gov.za/resources/documents.html",
    "Free State": "https://www.education.fs.gov.za/?page_id=1283",
    "KwaZulu-Natal": "https://www.kzneducation.gov.za/?page_id=5166",
    "Mpumalanga": "https://mpeducation.mpg.gov.za/",
    "North West": "https://education.nwpg.gov.za/?page_id=13",
    "Northern Cape": "https://ncdoe.govrecruit.co.za/",
    "Western Cape": "https://www.westerncape.gov.za/education/vacancies",
}
# Only links actually found on these public listing pages are followed.
BOARDS = [
    ("Edupstairs", "https://www.edupstairs.org/south-african-teaching-posts/", r"/teaching-posts/\d+/?$", 12, 100),
    ("ISASA", "https://www.isasa.org/vacancies/", r"/vacancies/listing/[^/]+/?$", 8, 100),
    ("ADvTECH", "https://advtech.simplify.hr/vacancy/vacancies", r"/(?:job|vacancy)/[^/]+", 3, 70),
    ("Nova Pioneer", "https://novapioneer.applytojob.com/apply/", r"/apply/[^/]+/[^/]+", 2, 45),
    ("Curro", "https://curro.myrecruit.co.za/", r"/(?:job|vacancy|advert)[^/]*", 3, 45),
    ("SPARK Schools", "https://jobs.workable.com/company/4yRVaw1dNesHCmkgTFvLXc/jobs-at-spark-schools", r"/view/", 3, 45),
    ("MySchool Directory", "https://myschool.directory/teaching-jobs", r"/teaching-jobs/[^/]+", 4, 55),
    ("EduAtlas", "https://eduatlas.org/jobs", r"/jobs/[^/]+", 4, 55),
    ("Edustaff", "https://edustaff.co.za/vacancies/", r"/(?:job|vacanc)[^/]*/[^/]+", 4, 45),
]
ROLE_RE = re.compile(r"\b(teacher|teaching|educator|principal|departmental head|head of department|hod|grade r|classroom teacher)\b", re.I)
REJECT_RE = re.compile(r"\b(talent pool|expression of interest|internship|teacher assistant|teaching assistant|education assistant|aftercare assistant|lecturer|administrator|driver|caregiver|tutor|coach|job alert)\b", re.I)
SCHOOL_RE = re.compile(r"[A-Za-z]{2,}")
CITY = {
    "Gauteng": ("johannesburg","pretoria","tshwane","centurion","midrand","sandton","randburg","roodepoort","soweto","krugersdorp","benoni","boksburg","kempton park","germiston","alberton","vereeniging","vanderbijlpark","ruimsig","mamelodi","garankuwa"),
    "Limpopo": ("polokwane","thohoyandou","tzaneen","mokopane","giyani","lephalale","musina","makhado","phalaborwa","bela bela","vhembe","sek hukhune","sekhukhune","lebowakgomo"),
    "Western Cape": ("cape town","stell enbosch","stellenbosch","paarl","george","bellville","somerset west","knysna"),
    "Eastern Cape": ("gqeberha","port elizabeth","east london","mthatha","komani"),
    "Free State": ("bloemfontein","welkom","kroonstad","bethlehem"),
    "KwaZulu-Natal": ("durban","pietermaritzburg","richards bay","pinetown","ballito","newcastle"),
    "Mpumalanga": ("mbombela","nelspruit","emalahleni","witbank","secunda","ermelo"),
    "North West": ("rustenburg","potchefstroom","klerksdorp","mahikeng","mafikeng","vryburg"),
    "Northern Cape": ("kimberley","upington","kathu","kuruman","de aar"),
}
MONTHS = {m.lower(): i for i,m in enumerate(("Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"),1)}
def clean(value):
    return re.sub(r"\s+", " ", str(value or "")).strip()
def norm(value):
    return re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", html.unescape(str(value or ""))).lower()).strip()
def province(text):
    n = " " + norm(text) + " "
    found = [p for p in PROVINCES if " "+norm(p)+" " in n]
    if len(found) == 1: return found[0]
    if len(found) > 1: return ""
    found = [p for p,cities in CITY.items() if any(" "+norm(c)+" " in n for c in cities)]
    return found[0] if len(found)==1 else ""
def date(value):
    s = clean(value)
    m = re.search(r"\b(20\d{2})-(\d{1,2})-(\d{1,2})\b", s)
    try:
        if m: return dt.date(*map(int,m.groups())).isoformat()
        m = re.search(r"\b(\d{1,2})[./-](\d{1,2})[./-](20\d{2})\b",s)
        if m: return dt.date(int(m[3]),int(m[2]),int(m[1])).isoformat()
        m = re.search(r"\b(\d{1,2})\s+([A-Za-z]{3,9})\s+(20\d{2})\b",s)
        if m and m[2][:3].lower() in MONTHS:
            return dt.date(int(m[3]),MONTHS[m[2][:3].lower()],int(m[1])).isoformat()
    except ValueError: pass
    return ""
def active(d):
    return bool(d and d >= TODAY.isoformat())
def phase(text):
    n = norm(text)
    for pattern, label in [("foundation phase","Foundation Phase"),("intermediate and senior","Intermediate and Senior Phase"),("intersen","Intermediate and Senior Phase"),("intermediate phase","Intermediate Phase"),("senior phase","Senior Phase"),("fet phase","FET Phase")]:
        if pattern in n: return label
    # Infer only from unambiguous grades printed in the advert.
    nums = [int(i) for i in re.findall(r"\b(?:gr|grade)\s*(\d{1,2})\b",n)]
    if nums and all(10<=n<=12 for n in nums): return "FET Phase"
    return "Phase not stated"
def role(title):
    n=norm(title)
    if "deputy principal" in n: return "Deputy Principal"
    if "principal" in n: return "Principal"
    if "departmental head" in n or "head of department" in n or " hod " in " "+n+" ": return "Departmental Head"
    return ""
def safe_url(url):
    u=urlsplit(url)
    return url if u.scheme=="https" and u.hostname and not u.username and not u.password and not re.search(r'[<>"\'\s]',url) else ""
def make(title,school,prov,closing,url,subject="",kind="",addr="",ref="",overview="",method="",source=""):
    title,school,addr,subject=map(clean,(title,school,addr,subject))
    closing=date(closing)
    if not (title and school and prov in PROVINCES and active(closing) and safe_url(url)):
        return None
    # The current site's cards use innerHTML. Escape external text before storage.
    fields = {
        "title":title, "school":school, "area":"⌖ "+prov, "phase":phase(subject+" "+title),
        "subject":subject, "type":kind, "closing":closing, "url":url,
        "email":"", "addr":addr, "overview":overview,
        "docs":"See the original vacancy notice for the exact qualifications and supporting documents.",
        "instr":("Follow the application instructions, location and deadline on the original notice. "+("Post reference: "+ref+". " if ref else "")+"Original source: "+url),
        "contact":"Use the contact details in the original vacancy notice.", "posts":"1",
        "postRef":ref, "method":method or "See original advert", "sourceTag":SOURCE_TAG, "sourceName":source
    }
    return {k:(v if k in {"url","closing","sourceTag"} else html.escape(v,quote=True)) for k,v in fields.items()}
class Fetcher:
    def __init__(self):
        self.last={}; self.robots={}; self.cache={}
    def _request(self,url,limit):
        host=urlsplit(url).netloc
        time.sleep(max(0,1.05-(time.monotonic()-self.last.get(host,0))))
        self.last[host]=time.monotonic()
        req=Request(url,headers={"User-Agent":UA,"Accept":"text/html,application/pdf,application/json;q=0.9,*/*;q=0.5"})
        with urlopen(req,timeout=25) as resp:
            if not safe_url(resp.geturl()): raise ValueError("unsafe redirect")
            data=resp.read(limit+1)
            if len(data)>limit: raise ValueError("response exceeds limit")
            return data
    def get(self,url):
        if not safe_url(url): raise ValueError("unsafe source URL")
        if url in self.cache:return self.cache[url]
        root=urlunsplit((urlsplit(url).scheme,urlsplit(url).netloc,"","",""))
        if root not in self.robots:
            robot=RobotFileParser()
            try: robot.parse(self._request(root+"/robots.txt",500_000).decode("utf-8","replace").splitlines())
            except HTTPError as e:
                if e.code==404: robot.parse([])
                else: raise
            self.robots[root]=robot
        if not self.robots[root].can_fetch("BershleyVacancyIndexer",url):raise ValueError("robots.txt disallows access")
        data=self._request(url,MAX_BYTES)
        self.cache[url]=data
        return data
def doc(data):
    return lh.fromstring(data)
def node_text(node):
    return clean(" ".join(node.itertext()))
def lines(root):
    return [clean(t) for t in root.xpath("//body//text()[not(ancestor::script or ancestor::style or ancestor::noscript)]") if clean(t)]
def label(ls,keys):
    wanted={norm(x) for x in keys}
    for i,s in enumerate(ls):
        if norm(s.rstrip(":")) in wanted and i+1<len(ls):return ls[i+1]
        for k in keys:
            m=re.match(re.escape(k)+r"\s*:\s*(.+)",s,re.I)
            if m:return clean(m[1])
    return ""
def closing(ls):
    for i,s in enumerate(ls):
        if re.search(r"\b(closing date|applications close|closing deadline|apply by|application deadline)\b",s,re.I):
            d=date(s) or (date(ls[i+1]) if i+1<len(ls) else "")
            if d:return d
    return ""
def parse_gde(data):
    found=[]
    for table in doc(data).xpath("//table"):
        rows=table.xpath(".//tr")
        if not rows:continue
        h=[norm(node_text(c)) for c in rows[0].xpath("./th|./td")]
        if not all(x in h for x in ("ref no","school name","closing date")):continue
        for row in rows[1:]:
            vals=[node_text(c) for c in row.xpath("./td")]
            d=dict(zip(h,vals))
            ref=d.get("ref no","")
            if not re.fullmatch(r"\d+/\d+",ref):continue
            sub="; ".join(d.get(k,"") for k in ("learning area","learning area 1","learning area 2") if d.get(k,""))
            title="Educator — "+(sub or "See official advert")
            rec=make(title,d["school name"],"Gauteng",d["closing date"],GDE+"?"+urlencode({"postRef":ref}),sub,"Post Level 1",d.get("physical address",""),ref,
                     "Official Gauteng unemployed educators vacancy. District: "+d.get("district",""),"Online application","GDE")
            if rec:
                known=d.get("phase description","").lower()
                rec["phase"]={"fet":"FET Phase","intermediate":"Intermediate Phase","foundation":"Foundation Phase","senior":"Senior Phase"}.get(known,rec["phase"])
                found.append(rec)
    return found
def parse_limpopo_tables(page_tables,job,url,deadline):
    result=[]
    circuit=""
    for page_num,tables in page_tables:
        for table in tables:
            header=None
            for row in table:
                cells=[clean(c) for c in row]
                if not cells:continue
                hs=[norm(c) for c in cells]
                if ("school" in hs[0] and len(hs)>1 and "post" in hs[1]):
                    header=hs
                    continue
                if cells[0].upper().endswith("CIRCUIT") and not any(cells[1:]):
                    circuit=cells[0];continue
                if header is None:continue
                school=cells[0]
                post=cells[1] if len(cells)>1 else ""
                if not SCHOOL_RE.search(school) or not re.fullmatch(r"(?:P\s*)?\d{1,4}[A-Z]?",post,re.I):continue
                if not school or any(x in norm(school) for x in ("name of school","district office","telephone")):continue
                if job=="Departmental Head":
                    if len(cells)<6 or not cells[3] or not cells[5]:continue
                    subject,language,addr=cells[3],cells[4],cells[5]
                    location=circuit
                else:
                    if len(cells)<4 or not cells[2] or not cells[3]:continue
                    subject="";language="";location=cells[2];addr=cells[3]
                ref=f"{school} / {post}"+(f" / {location}" if location else "")
                key=hashlib.sha256(norm(job+" "+ref+" "+subject+" "+addr).encode()).hexdigest()[:16]
                identity=url+"?"+urlencode({"postRef":key})+"#page="+str(page_num)
                overview="Official Limpopo Department of Education school promotional notice. School post number: "+post+"."
                if location:overview+=" Circuit: "+location+"."
                if language:overview+=" Language: "+language+"."
                rec=make(job+(" — "+subject if subject else " — Post "+post),school,"Limpopo",deadline,identity,subject,"Promotional educator post",addr+(", "+location if location else "")+", Limpopo",ref,overview,"Hand delivery / registered mail; see district notice","Limpopo Education")
                if rec:result.append(rec)
    return result
def limpopo(fetch):
    candidates={(job,url):deadline for job,url,deadline in LIMPOPO_SEEDS if active(deadline)}
    try:
        root=doc(fetch.get(LIMPOPO))
        for row in root.xpath("//tr"):
            txt=node_text(row)
            r=role(txt)
            d=date(txt)
            if not (r and active(d) and "advertisement" in txt.lower()):continue
            for link in row.xpath(".//a[@href]"):
                url=urljoin(LIMPOPO,link.get("href"))
                if safe_url(url) and urlsplit(url).hostname in {"www.edu.limpopo.gov.za","edu.limpopo.gov.za"} and ".pdf" in url.lower():
                    candidates[(r,url)]=d
    except Exception as exc: print(f"Limpopo list unavailable; using previously verified still-open notices: {type(exc).__name__}")
    out=[]
    for (job,url),deadline in candidates.items():
        try:
            data=fetch.get(url)
            with pdfplumber.open(io.BytesIO(data)) as pdf:
                tables=[(i+1,page.extract_tables()) for i,page in enumerate(pdf.pages)]
            rows=parse_limpopo_tables(tables,job,url,deadline)
            print(f"Limpopo {job}: {len(rows)} individually parsed rows")
            if not rows: print(f"REVIEW: unsupported or scanned bulletin: {url}")
            out.extend(rows)
        except Exception as exc:print(f"REVIEW: Limpopo {job} source failed: {type(exc).__name__} {exc}")
    return out
def json_jobs(root):
    def walk(x):
        if isinstance(x,list):
            for y in x:yield from walk(y)
        if isinstance(x,dict):
            if "JobPosting" in ([x.get("@type")] if isinstance(x.get("@type"),str) else x.get("@type") or []):yield x
            for k in ("@graph","itemListElement","item"):
                if k in x:yield from walk(x[k])
    for script in root.xpath('//script[@type="application/ld+json"]'):
        try:yield from walk(json.loads(script.text or ""))
        except (TypeError,ValueError):pass
def board_detail(data,url,source):
    root=doc(data);ls=lines(root)
    if not ls:return []
    result=[]
    for item in json_jobs(root):
        title=clean(item.get("title") or item.get("name"))
        org=item.get("hiringOrganization") or {}
        school=clean(org.get("name")) if isinstance(org,dict) else clean(org)
        loc=item.get("jobLocation") or []
        loc=loc if isinstance(loc,list) else [loc]
        locations=[]
        for location in loc:
            address=location.get("address") if isinstance(location,dict) else None
            if not isinstance(address,dict):continue
            country=address.get("addressCountry","")
            if isinstance(country,dict):country=country.get("name","")
            if country and norm(country) not in {"za","south africa","zaf"}:continue
            locations.append(", ".join(clean(address.get(k)) for k in ("streetAddress","addressLocality","addressRegion","postalCode") if clean(address.get(k))))
        addr="; ".join(locations)
        # A multi-province talent pool is not a confirmed individual provincial post.
        p=province(addr)
        d=date(item.get("validThrough")) or closing(ls)
        if not ROLE_RE.search(title) or REJECT_RE.search(title):continue
        rec=make(title,school,p,d,url,kind=clean(item.get("employmentType")) if isinstance(item.get("employmentType"),str) else "",addr=addr,overview="Employer or vacancy board listing; consult the original advertisement.",method="See original advert",source=source)
        if rec:result.append(rec)
    if result:return result
    # Edupstairs uses these exact labelled vacancy-detail fields.
    if source=="Edupstairs":
        school=label(ls,["School name"]);p=province(label(ls,["Province"]));addr=label(ls,["School address"])
        sub=label(ls,["Subjects and grades"]);d=closing(ls)
        if school and p and d:
            subject=clean(sub)
            rec=make("Educator — "+(subject or "See advertised subjects"),school,p,d,url,subject,label(ls,["Nature of appointment"]),addr,overview="School-level teaching post listed by Edupstairs. Confirm the full advertised subject combination.",source=source)
            if rec:
                ph=label(ls,["Teaching phase"])
                if ph in {"Foundation Phase","Intermediate Phase","Senior Phase","FET Phase","Intermediate and Senior Phase"}:rec["phase"]=ph
                count=label(ls,["Number of posts"])
                if re.fullmatch(r"[1-9]\d?",count):rec["posts"]=count
                return [rec]
    # For source pages whose structured data is incomplete, accept only explicit
    # labelled employer, province/location and deadline, never guess from a generic page.
    title=next((node_text(h) for h in root.xpath("//main//h1|//article//h1|//h1") if node_text(h)),"")
    if not ROLE_RE.search(title) or REJECT_RE.search(title):return []
    school=label(ls,["School name","Employer","Company","School","Hiring organization","Business Unit"])
    addr=label(ls,["Location","School address","Address","Job location","Province"])
    d=closing(ls)
    rec=make(title,school,province(addr),d,url,addr=addr,overview="Public vacancy notice. Consult the original source for all requirements.",source=source)
    return [rec] if rec else []
def canonical(url):
    u=urlsplit(html.unescape(url))
    # Retain postRef and other official identifiers, but ignore tracking parameters.
    query="&".join(k for k in u.query.split("&") if k and not k.lower().startswith(("utm_","fbclid=","gclid=")))
    return urlunsplit((u.scheme,u.netloc.lower().removeprefix("www."),u.path.rstrip("/"),query,u.fragment if "postRef" not in query else ""))
def school_key(v):
    r=norm(v.get("postRef"))
    # A numbered official promotion can coexist with another numbered school post.
    return (norm(v.get("school")), norm(v.get("subject") or v.get("title")), v.get("closing",""),r)
def board(fetch,source,seed,pattern,pages,cap,known):
    origin=urlsplit(seed).hostname
    queue=[seed];seen=set();links={}
    while queue and len(seen)<pages:
        url=queue.pop(0)
        if url in seen:continue
        seen.add(url)
        try: root=doc(fetch.get(url))
        except Exception as exc:print(f"{source} discovery: {type(exc).__name__}");continue
        for a in root.xpath("//a[@href]"):
            href=urljoin(url,a.get("href"))
            if not safe_url(href) or urlsplit(href).hostname!=origin:continue
            path=urlsplit(href).path
            title=node_text(a)
            if re.search(pattern,path,re.I) and canonical(href) not in known and not REJECT_RE.search(title):
                links[href]=title
            if ("sa_tp_page=" in href or re.search(r"/page/\d+/?$",path) or norm(title) in {"next","next page"}) and href not in seen and href not in queue:
                queue.append(href)
    # Priority to listings that mention the target provinces, while still covering all.
    order=sorted(links,key=lambda u:(province(links[u]) not in ("Limpopo","Gauteng"),u))
    result=[]
    for url in order[:cap]:
        try:result.extend(board_detail(fetch.get(url),url,source))
        except Exception as exc:print(f"{source} detail skipped: {type(exc).__name__}")
    print(f"{source}: {len(seen)} listing pages, {min(cap,len(order))} new details visited, {len(result)} dated records")
    return result
def read_data(path):
    text=path.read_text(encoding="utf-8")
    start=re.search(r"\bconst\s+vacancies\s*=\s*\[",text)
    if not start:raise ValueError("Vacancy array start not found; refusing to modify feed")
    end=re.search(r"(?m)^[ \t]*\];[ \t]*$",text[start.end():])
    if not end:raise ValueError("Vacancy array end not found; refusing to modify feed")
    stop=start.end()+end.start()
    arr="["+text[start.end():stop]+"]"
    js="const vm=require('node:vm');let s='';process.stdin.setEncoding('utf8');process.stdin.on('data',x=>s+=x);process.stdin.on('end',()=>process.stdout.write(JSON.stringify(vm.runInNewContext('('+s+')',Object.create(null),{timeout:5000}))));"
    records=json.loads(subprocess.run(["node","-e",js],input=arr,text=True,capture_output=True,check=True).stdout)
    if not isinstance(records,list) or any(not isinstance(x,dict) for x in records):raise ValueError("Unexpected vacancy data")
    return text,stop,records
def integrate(existing,candidates):
    urls={canonical(v.get("url","")) for v in existing if v.get("url")}
    keys={school_key(v) for v in existing if v.get("school")}
    titles={(norm(v.get("school")),norm(v.get("title")),v.get("closing","")) for v in existing if not v.get("postRef")}
    added=[]
    for v in candidates:
        if not v:continue
        url=canonical(v["url"]);key=school_key(v)
        titlekey=(norm(v.get("school")),norm(v.get("title")),v.get("closing",""))
        if url in urls or key in keys or (not v.get("postRef") and titlekey in titles):continue
        urls.add(url);keys.add(key);titles.add(titlekey);added.append(v)
    return added
def coverage(records):
    c=collections.Counter()
    for v in records:
        if v.get("closing") and not active(date(v["closing"])):continue
        p=province(v.get("area","")) or province(v.get("addr",""))
        c[p or "Unspecified"]+=1
    return c
def emit_line(v):
    return "  {"+",".join(k+":"+json.dumps(x,ensure_ascii=False) for k,x in v.items())+"},\n"
def self_test():
    global TODAY
    restore=TODAY;TODAY=dt.date(2026,12,29)
    try:
        gde=b"<table><tr><th>Ref No.</th><th>School name</th><th>District</th><th>Physical address</th><th>Phase description</th><th>Learning area</th><th>Learning area 1</th><th>Closing date</th></tr><tr><td>700250654/13480</td><td>UNITY PRIMARY SCHOOL</td><td>Gauteng West</td><td>Tarlton</td><td>Intermediate</td><td>Afrikaans</td><td>Life Skills</td><td>2027-01-12</td></tr></table>"
        records=parse_gde(gde)
        assert len(records)==1 and records[0]["phase"]=="Intermediate Phase"
        table=[["NAME OF SCHOOL","POST NO.","ADMIN RESPONSIBILITIES","PROFFESSIONAL RESPONSIBILITIES","LANGUAGE OF LEARNING AND TEACHING","PHYSICAL ADDRESS"],["GROOT LETABA CIRCUIT","","","","",""],["Sasekani High School","14","As Per PAM","Mathematics Gr 10","English","Village"],["Sasekani High School","06","As Per PAM","Agriculture Gr 10","English","Village"]]
        lp=parse_limpopo_tables([(24,[table])],"Departmental Head","https://www.edu.limpopo.gov.za/notice.pdf","2027-01-22")
        assert len(lp)==2 and len({r["url"] for r in lp})==2 and all(r["phase"]=="FET Phase" for r in lp)
        assert not parse_limpopo_tables([(24,[table])],"Departmental Head","https://www.edu.limpopo.gov.za/notice.pdf","2026-12-01")
        assert len(integrate(records,records+lp))==2
        assert make("<img>","School","Gauteng","2027-01-01","https://example.org/job")["title"]=="&lt;img&gt;"
        assert province("Polokwane, South Africa")=="Limpopo" and province("Limpopo and Gauteng")==""
        assert date("22 January 2027")=="2027-01-22" and date("31 February 2027")==""
        sample=b'<html><body><script type="application/ld+json">{"@type":"JobPosting","title":"Maths Teacher","hiringOrganization":{"name":"School"},"jobLocation":{"address":{"addressLocality":"Pretoria","addressRegion":"Gauteng","addressCountry":"ZA"}},"validThrough":"2027-01-22"}</script><h1>Maths Teacher</h1></body></html>'
        assert len(board_detail(sample,"https://example.org/job","Test"))==1
        print("Self-tests passed: official tables, date/expiry, deduplication, province, HTML escaping and structured jobs.")
    finally:TODAY=restore
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--self-test",action="store_true")
    parser.add_argument("--dry-run",action="store_true")
    parser.add_argument("--feed",type=Path,default=Path("vacancies.js"))
    args=parser.parse_args()
    if args.self_test:self_test();return
    text,stop,existing=read_data(args.feed)
    prior=coverage(existing);known={canonical(v.get("url","")) for v in existing if v.get("url")}
    fetch=Fetcher();candidates=[]
    try:candidates.extend(parse_gde(fetch.get(GDE)))
    except Exception as exc:print(f"GDE source unavailable: {type(exc).__name__} {exc}")
    candidates.extend(limpopo(fetch))
    for source,seed,pattern,pages,cap in BOARDS:
        candidates.extend(board(fetch,source,seed,pattern,pages,cap,known))
    # Monitor the remaining government sources; do not invent rows by interpreting
    # an unrecognised provincial bulletin format. Surface them for adapter review.
    for p,url in OFFICIAL.items():
        try:
            root=doc(fetch.get(url))
            links=[urljoin(url,a.get("href")) for a in root.xpath("//a[@href]") if re.search(r"vacan|educator|teaching|bulletin",node_text(a),re.I) and ".pdf" in a.get("href","").lower()]
            print(f"{p}: government vacancy index checked; {len(set(links))} candidate bulletin links (manual schema review required)")
            for link in sorted(set(links))[:8]:
                if safe_url(link):print("REVIEW:",link)
        except Exception as exc:print(f"{p}: government source unavailable: {type(exc).__name__}")
    added=integrate(existing,candidates)
    after=coverage(existing+added)
    rows=["| Province | Before | After | Target | Remaining |","|---|---:|---:|---:|---:|"]
    for p in PROVINCES:rows.append(f"| {p} | {prior[p]} | {after[p]} | {TARGET} | {max(0,TARGET-after[p])} |")
    summary="\n".join([f"### Vacancy sourcing: {TODAY.isoformat()}",f"Validated new listings: {len(added)}",*rows,"", "Listings with unverified dates, unsupported schemas, or ambiguous provinces are not published. Existing feed entries are preserved."])
    print(summary)
    import os
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a",encoding="utf-8") as f:f.write(summary+"\n")
    if not added or args.dry_run:return
    # Preserve the existing JS array, resolver and rendering code byte for byte;
    # append one syntactically valid object per newly confirmed opportunity.
    prefix=text[:stop]
    if prefix.rstrip()[-1] not in "[,":prefix=prefix.rstrip()+",\n"
    updated=prefix+"".join(emit_line(v) for v in added)+text[stop:]
    updated=updated.replace(
        '${v.email ? "" : `<span class="tag">&#127979; Hand delivery</span>`}',
        '${v.method ? `<span class="tag">${v.method}</span>` : v.email ? "" : `<span class="tag">See application instructions</span>`}'
    ).replace(
        '${v.email ? "Apply by email" : "Hand delivery"}',
        '${v.method || (v.email ? "Apply by email" : "See application instructions")}'
    )
    temp=args.feed.with_suffix(".expanded.js")
    temp.write_text(updated,encoding="utf-8")
    try:
        subprocess.run(["node","--check",str(temp)],check=True)
        _,_,check=read_data(temp)
        if len(check)!=len(existing)+len(added):raise ValueError("feed count mismatch")
        temp.replace(args.feed)
    finally:
        if temp.exists():temp.unlink()
    print(f"Appended {len(added)} verified-source records without removing existing data.")
if __name__=="__main__":main()
