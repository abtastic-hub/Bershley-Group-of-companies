"""Second-stage vacancy expansion for Bershley Group.

Extends the existing validated importer without editing legacy vacancy data.
The indexed official-notice snapshot contains factual fields only, from pages
of the Limpopo Department of Education's 2 December 2026 public bulletins.
It is not a complete PDF extraction; the 22 January 2027 deadline is from
the department's open-vacancies register. Snapshot records expire normally.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import re
from collections import defaultdict
from difflib import SequenceMatcher
from urllib.parse import urljoin, urlsplit
from pathlib import Path

import expand_vacancies as core

REGISTER = core.LIMPOPO
SNAPSHOT_CAPTURE = "2026-12-29"
NOTICE = {url.split("/")[-1].split("_",1)[0]: (role,url,deadline)
          for role,url,deadline in core.LIMPOPO_SEEDS}
MD_SOURCES = [
    ("Gauteng", "https://eduatlas.org/hiring/za/gauteng.md"),
    ("", "https://eduatlas.org/hiring/za.md"),
]
MYSCHOOL_INDEX = "https://myschool.directory/teaching-jobs/provinces"
EXTRA_BOARDS = [
    ("ISASA Teaching", "https://www.isasa.org/vacancies/vacancy-categories/teaching", r"/vacancies/listing/[^/]+/?$", 8, 65),
    ("Pinnacle Colleges", "https://pinnaclecollege.simplify.hr/", r"/(?:job|vacancy)/[^/]+", 2, 20),
    ("ADvTECH Careers", "https://advtech.simplify.hr/", r"/(?:job|vacancy)/[^/]+", 2, 25),
    ("Inspired Education", "https://jobs.inspirededu.com/search/", r"/job/[^/]+/\d+/?$", 4, 35),
    ("MyJobMag Education", "https://www.myjobmag.co.za/jobs-by-field/education", r"/job/[^/]+/?$", 4, 25),
]
# Do not treat referral ads, talent pools, placements, university positions,
# assistants, generic recruitment, or unsigned/misidentified employers as teachers.
EXCLUDED = re.compile(r"\b(referral|commission|talent pool|expression of interest|interns?|internship|apprentice|trainee|assistant to|teacher assistant|teaching assistant|classroom assistant|class assistant|education assistant|educational assistant|aftercare|lecturers?|tutor|administrator|administrative|coordinator|co ordinator|coach|facilities|receptionist|nurse|therapist|psychologist|marketing|finance|head of sport|driver|sales|support office|student advisor|programme lead|programme manager|teaching practice assessor|teaching experience supervisor)\b", re.I)
SCHOOL_EXCLUDED = re.compile(r"\b(university|varsity college|higher education|rosebank college|stadio|training institute|college of applied psychology|whatsapp image|isasa logo|ninty9|independent contractor)\b",re.I)
ROLE = re.compile(r"\b(teachers?|educators?|principals?|departmental head|head of department|head of (?:junior |senior |preparatory |primary |high |secondary )?school|head of junior preparatory school|headteacher|hod|grade r)\b",re.I)
MD_LINE = re.compile(r"^\s*-\s*\[(.+?)\]\((https://eduatlas\.org/jobs/[^)\s]+)\)\s+[—–]\s+(.+?)\s*·\s*Closes\s+(.+?)\s*$")
def valid_role(title, school):
    return bool(ROLE.search(title) and not EXCLUDED.search(title) and school
                and not SCHOOL_EXCLUDED.search(school) and len(school) > 2)

def snapshot_records():
    rows=[]
    for doc_id, page, school, post, circuit, subject, address in SNAPSHOT:
        role, url, deadline = NOTICE[doc_id]
        if not core.active(deadline): continue
        # The original PDF fragment is a real page, not a fabricated post URL.
        ref=f"{school} / {post} / {circuit}"
        title=role + (f" — {subject}" if subject else f" — Post {post}")
        item=core.make(title,school,"Limpopo",deadline,url+f"#page={page}",
                       subject,"Promotional educator post",f"{address}, {circuit}, Limpopo",ref,
                       f"Official Limpopo school vacancy, bulletin of 2 December 2026, page {page}; post number {post}. "
                       f"Indexed public notice checked {SNAPSHOT_CAPTURE}. Closing date confirmed by the departmental register.",
                       "Follow official notice","Limpopo Education")
        if item:
            item["sourceTag"]="bershley-official-indexed-notice-v2"
            rows.append(item)
    return rows

def parse_eduatlas_md(data, scope=""):
    """Parse the publisher's explicitly advertised one-line-per-post public feed."""
    text=data.decode("utf-8","replace")
    if not re.search(r"(?m)^# School jobs in ",text):return []
    out=[]
    for line in text.splitlines():
        m=MD_LINE.match(line)
        if not m:continue
        title,url,school_loc,deadline=map(core.clean,m.groups())
        if " · " in school_loc: # do not absorb pay or other unrelated metadata
            school_loc=school_loc.split(" · ",1)[0]
        school, sep, town=school_loc.rpartition(",")
        if not sep:school,town=school_loc,""
        school=core.clean(school);town=core.clean(town)
        if not valid_role(title,school) or core.norm(school) in {"pinnacle colleges","maragon","reddam house","tyger valley"}:continue
        # Only use province supplied by a provincial feed or explicit known town.
        # A national index with unknown city is not enough to assign a province.
        p=core.province(town) or core.province(school)
        title_p=core.province(title)
        if scope and ((p and p!=scope) or (title_p and title_p!=scope)):continue
        if p and title_p and p!=title_p:continue
        p=p or scope
        if not p:continue
        rec=core.make(title,school,p,deadline,url,addr=", ".join(x for x in (town,p) if x),
                      overview="Published in EduAtlas's current per-vacancy feed. Consult the individual advert for application details.",
                      source="EduAtlas public vacancy feed")
        if rec:out.append(rec)
    return out

def parse_myschool_cards(data, url, scope):
    root=core.doc(data);out=[]
    for h in root.xpath("//h2[a[@href]]|//h3[a[@href]]"):
        a=h.xpath("./a[@href]")[0]; href=urljoin(url,a.get("href"))
        if urlsplit(href).hostname!="myschool.directory" or not re.fullmatch(r"/teaching-jobs/[^/]+/?",urlsplit(href).path):continue
        title=core.node_text(h)
        if not ROLE.search(title) or EXCLUDED.search(title):continue
        # Locate the nearest enclosing card, with exactly one job heading.
        card=h.getparent()
        for _ in range(5):
            if card is None:break
            tx=core.node_text(card)
            headings=card.xpath(".//h2[a[@href]]|.//h3[a[@href]]")
            if len(headings)>1:break
            if re.search(r"\bApplications open\b",tx,re.I) and re.search(r"\bCloses\s+\d",tx,re.I):
                break
            card=card.getparent()
        if card is None:continue
        tx=core.node_text(card)
        if len(card.xpath(".//h2[a[@href]]|.//h3[a[@href]]"))!=1:continue
        if not re.search(r"\bApplications open\b",tx,re.I) or re.search(r"referral-based|applications closed",tx,re.I):continue
        close=re.search(r"\bCloses\s+(\d{1,2}\s+[A-Za-z]{3,9}\s+20\d{2}|20\d{2}-\d{2}-\d{2})",tx,re.I)
        if not close:continue
        # Text immediately following the specific job title is the named employer;
        # independently require the printed province on the card.
        after=tx.split(title,1)[-1]
        parts=[core.clean(t) for t in card.itertext() if core.clean(t)]
        try:i=parts.index(title)
        except ValueError:continue
        if i+1>=len(parts):continue
        school=parts[i+1]
        if not valid_role(title,school) or core.province(after)!=scope:continue
        rec=core.make(title,school,scope,close[1],href,addr=scope,overview="MySchool lists applications as open with an advertised deadline; verify the individual vacancy notice before applying.",source="MySchool provincial listings")
        if rec:out.append(rec)
    return out

def myschool(fetch):
    try:
        index=core.doc(fetch.get(MYSCHOOL_INDEX))
    except Exception as e:
        print("MySchool provincial index unavailable:",type(e).__name__);return []
    seeds={}
    for a in index.xpath("//a[@href]"):
        u=urljoin(MYSCHOOL_INDEX,a.get("href"))
        path=urlsplit(u).path
        p=next((p for p in core.PROVINCES if path==f"/teaching-jobs/provinces/{p.lower().replace(' ','-')}"),"")
        if p and urlsplit(u).hostname=="myschool.directory":seeds[p]=u
    out=[]
    for p in core.PROVINCES:
        if p not in seeds:continue
        queue=[seeds[p]];seen=set();total=0
        while queue and len(seen)<(10 if p in ("Limpopo","Gauteng") else 4):
            u=queue.pop(0)
            if u in seen:continue
            seen.add(u)
            try:
                data=fetch.get(u);root=core.doc(data);rows=parse_myschool_cards(data,u,p)
            except Exception as e:
                print(f"MySchool {p} unavailable: {type(e).__name__}");break
            out.extend(rows);total+=len(rows)
            # Avoid crawling pages consisting solely of referral/adverts.
            if not rows and re.search(r"Referral-based Applications open",core.node_text(root),re.I):break
            for a in root.xpath("//a[@href]"):
                target=urljoin(u,a.get("href"))
                if (urlsplit(target).hostname=="myschool.directory" and urlsplit(target).path==urlsplit(seeds[p]).path
                    and "page=" in urlsplit(target).query and target not in seen and target not in queue):
                    queue.append(target)
        print(f"MySchool {p}: {total} dated teaching records")
    return out

def official_identity(r):
    title=core.norm(r.get("title",""))
    ref=html.unescape(r.get("postRef",""))
    if not (r.get("sourceName")=="Limpopo Education" or "edu.limpopo.gov.za/documents/" in r.get("url","")):return None
    fields=[core.norm(x) for x in ref.split(" / ")]
    role=core.role(title)
    if not role or len(fields)<2 or not fields[1].isdigit():return None
    return (core.norm(r.get("school","")),role,int(fields[1]),r.get("closing",""))

def role_signature(r):
    s=core.norm(r.get("subject") or r.get("title"))
    return re.sub(r"\b(teacher|teachers|educator|educators|teaching|vacancy|post|position|full time|permanent|2027|2026)\b"," ",s).split()

def unique_integrate(existing,candidates):
    """Deduplicate by official post reference, and avoid cross-board duplicates."""
    exact={core.canonical(v.get("url","")) for v in existing if v.get("url")}
    keys={core.school_key(v) for v in existing if v.get("school")}
    official={official_identity(v) for v in existing}- {None}
    school_index=defaultdict(list)
    for r in existing:school_index[(core.norm(r.get("school")),r.get("closing",""))].append(r)
    added=[]
    for r in candidates:
        if not r or not core.active(core.date(r.get("closing",""))) or not valid_role(html.unescape(r.get("title","")),html.unescape(r.get("school",""))):continue
        # MyJobMag's Curro company feed mislabels Curro Hillcrest's Dramatic
        # Arts vacancy as Limpopo. The same dated, exact-title employer advert
        # is already indexed from Curro's official recruitment portal.
        if r.get("sourceName")=="MyJobMag Education" and core.norm(r.get("school"))=="curro holdings ltd":
            title_key=core.norm(html.unescape(r.get("title","")))
            if any(core.norm(html.unescape(v.get("school","")))=="curro hillcrest"
                   and core.norm(html.unescape(v.get("title","")))==title_key
                   and v.get("closing")==r.get("closing") for v in existing):
                continue
        identity=official_identity(r);u=core.canonical(r["url"]);k=core.school_key(r)
        # Multiple real posts share one bulletin page. The post reference, not
        # the link, distinguishes official rows; other links stay unique.
        if (identity and identity in official) or (not identity and u in exact) or k in keys:continue
        school_date=(core.norm(r.get("school")),r.get("closing",""))
        if not identity:
            sig=role_signature(r)
            duplicate=False
            for v in school_index[school_date]:
                other=role_signature(v)
                if not sig or not other:continue
                if sig==other or SequenceMatcher(None," ".join(sig)," ".join(other)).ratio()>=.90:
                    duplicate=True;break
            if duplicate:continue
        exact.add(u);keys.add(k)
        if identity:official.add(identity)
        school_index[school_date].append(r);added.append(r)
    return added

_old_limpopo=core.limpopo
_old_board=core.board
_old_test=core.self_test

def expanded_limpopo(fetch):
    cached=snapshot_records()
    print(f"Limpopo official indexed-note fallback: {len(cached)} individually identified current posts")
    # Live official sources first; offline facts from the verified index remain
    # available until normal deadline expiry, and merge by school/role/post no.
    live=_old_limpopo(fetch)
    out=live+cached
    # Individually listed dated Gauteng feed records observed on 29 December.
    # Excluded ambiguous campus aliases and known duplicate public GDE rows.
    if core.TODAY <= dt.date(2027,1,5):
        cached_gp=parse_eduatlas_md(GAUTENG_SNAPSHOT.encode("utf-8"),"Gauteng")
        print(f"Gauteng dated public-feed snapshot: {len(cached_gp)} individually identified records")
        out.extend(cached_gp)
        lp=core.make("Junior Prep Teacher","Mitchell House","Limpopo","2027-01-01",
                     "https://eduatlas.org/jobs/0jw43x7n2k5-junior-prep-teacher",
                     addr="Polokwane, Limpopo",overview="Publicly advertised vacancy checked 29 December 2026; consult source for the application route.",
                     source="EduAtlas public vacancy feed")
        if lp:out.append(lp)
    for scope,url in MD_SOURCES:
        try:
            rows=parse_eduatlas_md(fetch.get(url),scope)
            print(f"EduAtlas {scope or 'national'} public feed: {len(rows)} dated teaching records")
            out.extend(rows)
        except Exception as e: print(f"EduAtlas {scope or 'national'} feed unavailable: {type(e).__name__}")
    out.extend(myschool(fetch))
    # NAPTOSA provides an additional publication channel for Gauteng circulars,
    # but archive results are not automatically treated as current positions.
    try:
        d=core.doc(fetch.get("https://www.naptosagp.co.za/gde/"))
        links=[urljoin("https://www.naptosagp.co.za/gde/",a.get("href")) for a in d.xpath("//a[@href]") if re.search(r"vacancy circular|promotion posts",core.node_text(a),re.I)]
        print(f"Gauteng NAPTOSA notice archive monitored: {len(set(links))} candidate links; verify deadlines before import")
    except Exception as e: print("Gauteng NAPTOSA source unavailable:",type(e).__name__)
    return out

def expanded_board(fetch,source,seed,pattern,pages,cap,known):
    # Follow explicitly linked ISASA pagination and other dated board pages.
    if source=="ISASA Teaching":
        queue=[seed];seen=set();links={}
        while queue and len(seen)<pages:
            url=queue.pop(0)
            if url in seen:continue
            seen.add(url)
            try:root=core.doc(fetch.get(url))
            except Exception as e:print("ISASA teaching discovery:",type(e).__name__);continue
            for a in root.xpath("//a[@href]"):
                u=urljoin(url,a.get("href"));parsed=urlsplit(u)
                if parsed.hostname!="www.isasa.org":continue
                title=core.node_text(a)
                if re.search(pattern,parsed.path) and valid_role(title,"School") and core.canonical(u) not in known:links[u]=title
                if re.search(r"(?:^|&)p=\d+(?:&|$)",parsed.query) and u not in seen and u not in queue:queue.append(u)
        records=[]
        for u in list(links)[:cap]:
            try:records.extend(core.board_detail(fetch.get(u),u,"ISASA"))
            except Exception as e:print("ISASA detail skipped:",type(e).__name__)
        print(f"ISASA teaching category: {len(seen)} pages, {len(records)} dated teaching records")
        return records
    return _old_board(fetch,source,seed,pattern,pages,cap,known)

def tests():
    _old_test()
    old=core.TODAY;core.TODAY=dt.date(2026,12,29)
    try:
        rows=snapshot_records()
        assert len(rows)==len(SNAPSHOT)==219
        assert all(r["area"]=="⌖ Limpopo" and r["closing"]=="2027-01-22" for r in rows)
        assert len(unique_integrate([],rows))==219
        assert len(unique_integrate(rows,rows))==0
        data=("# School jobs in Gauteng, South Africa: 4 live vacancies\n"
              "- [Mathematics Teacher](https://eduatlas.org/jobs/a) — School A, Johannesburg · Closes 4 January 2027\n"
              "- [Referral-Based Job](https://eduatlas.org/jobs/b) — ninty9, Johannesburg · Closes 4 January 2027\n"
              "- [Teacher Intern](https://eduatlas.org/jobs/c) — School B, Johannesburg · Closes 4 January 2027\n"
              "- [Teacher](https://eduatlas.org/jobs/d) — School C, Johannesburg · Closes 4 January 2026\n").encode()
        assert len(parse_eduatlas_md(data,"Gauteng"))==1
        card=b'<html><article><span>Teacher Applications open</span><h2><a href="/teaching-jobs/maths-a">Mathematics Teacher</a></h2><p>School A</p><p>Johannesburg, Gauteng</p><p>Closes 04 Jan 2027</p></article><article><span>Referral-based Applications open</span><h2><a href="/teaching-jobs/ref-a">Referral-Based Job</a></h2><p>ninty9</p><p>Limpopo</p><p>Closes 04 Jan 2027</p></article></html>'
        assert len(parse_myschool_cards(card,MYSCHOOL_INDEX+"/gauteng","Gauteng"))==1
        core.TODAY=dt.date(2027,1,23);assert not snapshot_records()
    finally:core.TODAY=old
    print("Priority-source tests passed: 219 individually referenced posts, expiry, referral and intern rejection, deduplication, public feeds.")

def main():
    # Retain the core importer, publication workflow, and validation path.
    # The low-yield inaccessible detail crawls are replaced with public feeds.
    core.limpopo=expanded_limpopo
    core.board=expanded_board
    core.integrate=unique_integrate
    core.self_test=tests
    core.BOARDS=[b for b in core.BOARDS if b[0] not in {"EduAtlas","MySchool Directory"}]+EXTRA_BOARDS
    core.main()

# Factual fields: notice id, page, school, post no., circuit, subjects, address.
# These are individual rows from indexed search excerpts of the official
# PDFs, NOT generated jobs or an assumed total; only complete facts included.
GAUTENG_SNAPSHOT = '# School jobs in Gauteng, South Africa: validated dated candidates\n- [Locum High School History Teacher](https://eduatlas.org/jobs/1nnxzvwgeke-locum-high-school-history-teacher) — Michael Mount Waldorf, Johannesburg · Closes 31 March 2027\n- [Primary School Mathematics Educator - Grade 4-7](https://eduatlas.org/jobs/2f851yf82y6-primary-school-mathematics-educator-grade-4-7) — Vuleka School, Johannesburg · Closes 31 January 2027\n- [2027 FET Mathematics and Physical Sciences Teacher (Grade 12 – IEB), Secondary School (Ruimsig)](https://eduatlas.org/jobs/1qjc90ml5bx-2027-fet-mathematics-and-physical-sciences-teacher-grade-12) — Nova Pioneer, Johannesburg · Closes 31 December 2026\n- [Head of Junior Preparatory School](https://eduatlas.org/jobs/1q4pz81f0d9-head-of-junior-preparatory-school) — the Ridge School, Johannesburg · Closes 31 December 2026\n- [Senior School isiZulu Teacher](https://eduatlas.org/jobs/1kd9hp1sjx8-senior-school-isizulu-teacher) — St Marys Dsg Pretoria · Closes 3 January 2027\n- [Music Academy_Drum Kit Teacher](https://eduatlas.org/jobs/1hlzjo3dd1z-music-academy-drum-kit-teacher) — Cornwall Hill, Pretoria · Closes 31 December 2026\n- [Executive Head of School](https://eduatlas.org/jobs/1eu5p3ip76b-executive-head-of-school) — Pinnacle College Copperleaf - High School, Johannesburg · Closes 31 January 2027\n- [Information Technology Educator (Grades 10–12)](https://eduatlas.org/jobs/054cx1lufzy-information-technology-educator-grades-10-12) — Johannesburg Polytech · Closes 3 January 2027\n- [Junior School Afrikaans and Social Sciences Teacher](https://eduatlas.org/jobs/0bspab6y3gd-junior-school-afrikaans-and-social-sciences-teacher) — St Marys Dsg Pretoria, Johannesburg · Closes 3 January 2027\n- [Junior School Art Teacher (Subject Head)](https://eduatlas.org/jobs/0skxl8y06um-junior-school-art-teacher-subject-head) — St Marys Dsg Pretoria, Johannesburg · Closes 3 January 2027\n- [Head of High School](https://eduatlas.org/jobs/1qoc12avry9-head-of-high-school) — Curro Protea Glen, Johannesburg · Closes 31 December 2026\n- [Mathematical Literacy Teacher (FET Phase)](https://eduatlas.org/jobs/1x27i49r8gj-mathematical-literacy-teacher-fet-phase) — Curro DigiED Victory Park, Johannesburg · Closes 1 January 2027\n- [College: Senior Mathematics Teacher](https://eduatlas.org/jobs/1yt8caz7sfh-college-senior-mathematics-teacher) — St Davids Marist Inanda, Johannesburg · Closes 6 January 2027\n- [Teacher: Foundation Phase Grade 3 (Maternity position)](https://eduatlas.org/jobs/1ugt88i9wvv-teacher-foundation-phase-grade-3-maternity-position) — Maragon Olympus Preparatory School, Pretoria · Closes 8 January 2027\n- [TEACHER: High School Mathematics Support Specialist](https://eduatlas.org/jobs/11g3r7ofizw-teacher-high-school-mathematics-support-specialist) — de la Salle, Johannesburg · Closes 6 January 2027\n- [Teacher: EGD Gr 8 -12, 1 March 2027](https://eduatlas.org/jobs/22ai2hwb36a-teacher-egd-gr-8-12-1-march-2027) — Tyger Valley College, Pretoria · Closes 4 January 2027\n- [Teacher: Intersen Phase - English](https://eduatlas.org/jobs/0qfrants7lr-teacher-intersen-phase-english) — Pinnacle College Kyalami - Preparatory, Johannesburg · Closes 4 January 2027\n- [Head Of School](https://eduatlas.org/jobs/2dlqm2i4fsd-head-of-school) — Pinnacle College Kyalami - Preparatory, Johannesburg · Closes 1 February 2027\n- [Physical Sciences Teacher (College)](https://eduatlas.org/jobs/0i7pedmewr5-physical-sciences-teacher-college) — Reddam House Waterfall, Johannesburg · Closes 29 January 2027\n'

SNAPSHOT = [
    ['1796971734', 12, 'Dambalwashe Primary School', '15', 'Dzindi', '', 'Shayandima'],
    ['1796971734', 12, 'Dzindi Primary School', '15', 'Dzindi', '', 'Itsani'],
    ['1796971734', 12, 'Shayandima Secondary School', '15', 'Dzindi', '', 'Shayandima'],
    ['1796971734', 12, 'Tshikhudini Primary School', '15', 'Luvuvhu', '', 'Tshikhudini'],
    ['1796971734', 12, 'Maniini Primary School', '15', 'Luvuvhu', '', 'Maiini'],
    ['1796971734', 12, 'Mukhwanthheli Secondary School', '15', 'Luvuvhu', '', 'Dididi'],
    ['1796971734', 12, 'Malamulele Secondary School', '30', 'Malamulele Central', '', 'Malamulele Township'],
    ['1796971734', 12, 'Magangeni Primary School', '30', 'Malamulele Central', '', 'Malamulele Township'],
    ['1796971734', 12, 'Langutani Primary School', '15', 'Malamulele Central', '', 'Shithlelani'],
    ['1796971734', 12, 'Shilungwa Primary School', '15', 'Malamulele North East', '', 'Josefa'],
    ['1796971734', 12, 'Rhangani Primary School', '15', 'Malamulele North East', '', 'Mhinga'],
    ['1796971734', 12, 'Dlamani High School', '15', 'Malamulele South', '', 'Nyavani'],
    ['1796971734', 12, 'Lwaphungu Secondary School', '30', 'Niani East', '', 'Tshiungani'],
    ['1796971734', 12, 'Dzimauli Secondary School', '30', 'Niani West', '', 'Folovhodwe'],
    ['1796971734', 12, 'Mugoidwa Secondary School', '15', 'Vhuronga 1', '', 'Tshivhulana'],
    ['1796971734', 14, 'Hlalelani Primary School', '15', 'Elim', '', 'Waterval'],
    ['1796971734', 14, 'Masindi Primary School', '15', 'Elim', '', 'Mailaskop'],
    ['1796971734', 14, 'Tshimonela Primary School', '15', 'Elim', '', 'Mpheni Block C'],
    ['1796971734', 14, 'Khomanani Secondary School', '15', 'Hlanganani Central', '', 'Mojosi Village'],
    ['1796971734', 14, 'Tshilogoni Secondary School', '30', 'Nzhelele Central', '', 'Dopeni Village'],
    ['1796971734', 14, 'Khakhu Secondary School', '15', 'Nzhelele East', '', 'Khakhu Makuleni Village'],
    ['1796971734', 14, 'Nngweni Secondary School', '15', 'Nzhelele West', '', 'Dzanani Location'],
    ['1796971734', 14, 'Eltivillas Full Service Primary School', '15', 'Soutpansberg East', '', 'Corner 2ⁿᵈ Avenue & 4ᵗʰ ST, Eltivillas, Louis Trichardt'],
    ['1796971734', 14, 'St-Scholastica Primary School', '15', 'Sekgosese North', '', 'Mulima'],
    ['1796971734', 14, 'Mopane Secondary School', '15', 'Soutpasberg North', '', 'Mopane Farm'],
    ['1796971734', 14, 'Khogonyane Primary School', '15', 'Soutpansberg West', '', 'Tshikwarani Village'],
    ['1796971734', 14, 'Madaheni Combined School', '15', 'Soutpansberg West', '', 'Makhitha Village'],
    ['1796971734', 16, 'Hatshama Primary School', '30', 'Klein Letaba', '', 'Makosha Village'],
    ['1796971734', 16, 'Nkateko High School', '30', 'Lulekani', '', '473 A Joseph Shemane St, Township'],
    ['1796971734', 16, 'Shiphamele Primary School', '15', 'Lulekani', '', 'Matiko - Xikaya Village'],
    ['1796971734', 16, 'Shiphamele Primary School', '30', 'Lulekani', '', 'Matiko - Xikaya Village'],
    ['1796971734', 16, 'Phulaniyibohola Primary School', '15', 'Lulekani', '', 'Benfarm Village'],
    ['1796971734', 16, 'Gidela Secondary School', '15', 'Mamaila', '', 'Blinkwater Village'],
    ['1796971734', 16, 'Realedisha Secondary School', '15', 'Mamaila', '', 'Shawela Village'],
    ['1796971734', 16, 'Honoka Combined School', '15', 'Man’ombe', '', 'Rivala Village'],
    ['1796971734', 16, 'Hlaneki Primary School', '15', 'Man’ombe', '', 'Hlaneki Village'],
    ['1796971734', 16, 'Risinga Secondary School', '30', 'Man’ombe', '', '89 Giyani Section D2, Township'],
    ['1796971734', 16, 'Tshembhani Primary School', '15', 'Nsami', '', 'N’w adzekudzeku Village'],
    ['1796971734', 16, 'Dumazi High School', '30', 'Nsami', '', 'Xivulani Village'],
    ['1796971734', 16, 'Lephai Secondary School', '15', 'Sekgosese East 1', '', 'Thakgalane Village'],
    ['1796971734', 16, 'Mangoako Secondary School', '15', 'Sekgosese East 1', '', 'Itieleng Village'],
    ['1796971734', 16, 'Setsekana Primary School', '15', 'Sekgosese East 2', '', 'Ga - Mamaila (Kolobetona Village)'],
    ['1796971734', 16, 'Mahochomba Primary School', '15', 'Sekgosese East 2', '', 'Rotterdam Village'],
    ['1796971734', 16, 'Mathabidifate Secondary School', '15', 'Sekgosese East 2', '', 'Ga - Mamaila (Kolobetona Village)'],
    ['1796971734', 16, 'Nhluvuko High School', '15', 'Shamavunga', '', 'Shimange Village'],
    ['1796971734', 18, 'Makgaung Primary School', '15', 'Lepelle 4', '', 'Makgaung Village, Makgaung , Ga - Sekororo'],
    ['1796971734', 18, 'Ooghoek Primary School', '15', 'Mawa', '', 'Ga - Wally'],
    ['1796971734', 18, 'Mashooro Secondary School', '15', 'Mawa', '', 'Mokgwathi Block 10, Mokgwathi Village'],
    ['1796971734', 18, 'Moleketla Primary School', '15', 'Motupa', '', 'Moleketla Village, Bolobedu South'],
    ['1796971734', 18, 'Semarela Primary School', '15', 'Motupa', '', 'Semarela Village. Bolobedu South'],
    ['1796971734', 18, 'Charles Mathonsi High School', '15', 'Nkowankowa', '', 'Letsitele Valley Road, Mogoloboto Village.'],
    ['1796971734', 18, 'Motseketla Primary School', '15', 'Rakwadu 2', '', 'Motseketla Village, Ga- Sekgopo'],
    ['1796971734', 18, 'Kgolakaleleme Secondary School', '15', 'Rakwadu 2', '', 'Sekgopo Village, Lebolela Section'],
    ['1796971734', 18, 'Lebitso Secondary School', '15', 'Shiluvane', '', 'Pharare Village, Ga - Maake'],
    ['1796971734', 18, 'Ntwanano Primary School', '15', 'Shiluvane', '', 'Burgersdorp Village'],
    ['1796971734', 18, 'Dumela High School', '15', 'Shiluvane', '', 'Juliesburg Vilaage, Juliesburg'],
    ['1796971734', 18, 'Mafutsane Secondary School', '15', 'Thabina', '', 'Ga - Rakoma Village'],
    ['1796971734', 18, 'Ramalema Primary School', '15', 'Thabina', '', '1484 Corner Sedikodoko & Mokonyane, Lenyenye'],
    ['1796971734', 18, 'Ben Foster High School', '30', 'Tzaneen', '', 'No. 01 Boundry Street, Tzaneen'],
    ['1796971734', 18, 'Gwambeni High School', '30', 'Xihoko', '', 'Xihoko Village'],
    ['1796971734', 20, 'Rasebilu Primary School', '15', 'Bahananwa South', '', 'Kromhoek, Ga - Makgato'],
    ['1796971734', 20, 'Maimela Primary School', '15', 'Bahananwa North', '', 'Slaapoek Village, Raditshaba'],
    ['1796971734', 20, 'Kgakoa Secondary School', '30', 'Bahlaloga', '', 'Ramongwana No.2, Makgodu, Moletjie'],
    ['1796971734', 20, 'Phuti Makibelo Primary School', '15', 'Bahlaloga', '', 'Ga - Makibelo, Moletjie'],
    ['1796971734', 20, 'Peter Hermans Primary School', '15', 'Bochum East', '', 'Fatima Village, Mohodi'],
    ['1796971734', 20, 'Sekuruwe Combined School', '15', 'Bochum East', '', 'Sekuruwe Village'],
    ['1796971734', 20, 'Marumofase Secondary School', '15', 'Maleboho East', '', 'Block A, Indermark'],
    ['1796971734', 20, 'Kabela Secondary School', '15', 'Moletjie', '', 'Lonsdale Village, Moletjie'],
    ['1796971734', 20, 'Kabela Secondary School', '30', 'Moletjie', '', 'Lonsdale Village, Moletjie'],
    ['1796971734', 20, 'MahoaI Secondary School', '30', 'Mogoshi', '', 'MahoaI Village, Ga - Matlala'],
    ['1796971734', 20, 'Boduma Primary School', '15', 'Sekgosese Central', '', 'Madiehe Section, Ramokgopa'],
    ['1796971734', 20, 'Mashaha Secondary School', '15', 'Sekgosese Central', '', 'Ramokgopa'],
    ['1796971734', 20, 'Mamotshana Primary School', '15', 'Sekgosese West', '', 'Sekonye Village, Botlokwa'],
    ['1796971734', 20, 'MautswI Primary School', '15', 'Sekgosese West', '', 'Matseke Village, Botlokwa'],
    ['1796971734', 22, 'Gerson Ntjie Secondary School', '30', 'Kgakotlou', '', 'Ramogale Village,<br>Ga - Magoa'],
    ['1796971734', 22, 'Subiaco Primary School', '15', 'Lebopo', '', 'Subianco Mission, Baromeng<br>Ga - Mothapo'],
    ['1796971734', 22, 'Kgakala Secondary School', '15', 'Magatle', '', 'Ga - Ntamaties'],
    ['1796971734', 22, 'Moropa Secondary School', '15', 'Magatle', '', 'Ga - Madisha'],
    ['1796971734', 22, 'Mahlogedi Secondary School', '15', 'Mogodumo', '', 'Ga – Phiri, Ga - Maja'],
    ['1796971734', 24, 'Motshitshi Primary School', '15', 'Mokopane', '', 'Masehlaneng Village, Moshate'],
    ['1796971734', 24, 'Madikoti – Putsoa Primary School', '15', 'Mokopane', '', 'Ga – Mabusela Village, Sandsloot'],
    ['1796971734', 24, 'Kgobuki Primary School', '15', 'Baltimore', '', 'Ga- Taueatswala Village, Rebone'],
    ['1796971734', 24, 'Ebenezer High School', '15', 'Mahwelereng', '', '1238 Unit C, Hospital View, Mahwelereng'],
    ['1796971734', 24, 'Kgatabela Primary School', '15', 'Mahwelereng', '', 'Ga - Madiba Village'],
    ['1796971734', 24, 'Somavungha Secondary School', '15', 'Mahwelereng', '', 'Matjeke Section, Tshamahansi Village Mokopane'],
    ['1796971734', 24, 'Waterberg High School', '15', 'Potgietersrus', '', '137 Dudu Madisha Drive Mokopane'],
    ['1796971734', 24, 'Weenen Combined School', '15', 'Potgietersrus', '', 'Polokwane Road, Next to Midway Bricks, Mokopane'],
    ['1796971734', 24, 'Kgoka Primary School', '15', 'Bakenberg North', '', 'Mathlaba Section, Bakenberg'],
    ['1796971734', 26, 'Mabalane Seleka Technical School', '15', 'Ellisras', '', 'Walter Sisulu Drive, Onverwacht, Lephalale'],
    ['1796971734', 26, 'B.B Matlaila Primary School', '30', 'Naboomspruit', '', '989 29ᵗʰ St, Extension 2, Mookgophong'],
    ['1796971734', 26, 'Hoerskool Nylstroom', '15', 'Nylstroom', '', 'Corner Boom & Chris Hani St, Phagameng, Modimolle'],
    ['1796971734', 26, 'Maokeng Primary School', '15', 'Nylstroom', '', '4162 Masenya St, Phagameng, Modimolle'],
    ['1796971734', 26, 'Bela - Bela Secondary School', '15', 'Warmbaths', '', '751 Mokone St, Bela - Bela'],
    ['1796971734', 26, 'Maope Secondary School', '15', 'Warmbaths', '', '5466 Mothokoa St, Bela – Bela'],
    ['1796971734', 26, 'Mmampatile Primary School', '15', 'Warmbaths', '', '1037 Kgosana St, Bela – Bela'],
    ['1796971734', 28, 'Mabodibeng Secondary School', '15', 'Glen Cowie', '', 'Ga - Moloi Village'],
    ['1796971734', 28, 'Matshumane Secondary School', '15', 'Glen Cowie', '', 'Mathousand Section, Glen Cowie'],
    ['1796971734', 28, 'Photo Primary School', '15', 'Glen Cowie', '', '475 Section E Caprivi, Glen Cowie'],
    ['1796971734', 28, 'Mohlarekomа Secondary School', '15', 'Groblersdal', '', '343 Taljaard St, Roosenekaal'],
    ['1796971734', 28, 'Mabhandе Primary School', '15', 'Hlogotlou', '', 'Sehlakwane Village'],
    ['1796971734', 28, 'Ngulu Secondary School', '15', 'Manthole', '', '165 Sepheku Village'],
    ['1796971734', 28, 'Abraham Serote Secondary School', '30', 'Motetema', '', 'Z1D 139 Bapeding, Tafelkop'],
    ['1796971734', 28, 'Motjedi Secondary School', '15', 'Motetema', '', 'Dikgalaopeng Village'],
    ['1796971734', 28, 'Slovo Park Primary School', '15', 'Moutse Central', '', 'Slovo Village, Dennilton'],
    ['1796971734', 28, 'Sibisi Full-service School', '15', 'Moutse East', '', 'Ngolovane Village'],
    ['1796971734', 28, 'Bantwane Primary School', '15', 'Moutse East', '', 'Bantwane Village'],
    ['1796971734', 28, 'Mahlakoditse Secondary School', '15', 'Moutse West', '', 'Matlala Ramoshebo, Tooiskraal'],
    ['1796971734', 28, 'Tlhakanang Secondary School', '15', 'Moutse West', '', '224 Mamaneng Village'],
    ['1796971734', 28, 'Makgatsike Primary School', '15', 'Ngwaritsi', '', 'Ga - Marishane'],
    ['1796971734', 28, 'Marishane Primary School', '15', 'Ngwaritsi', '', 'Ga - Marishane'],
    ['1796971734', 30, 'Ikhwezi Lokusa Primary School', '15', 'Bogwasha', '', '316 Witgat Boom St Paul Catholic Mission, Sebidikane Burgersfort'],
    ['1796971734', 30, 'Lehlabile Secondary School', '30', 'Bogwasha', '', 'Alverton Village'],
    ['1796971734', 30, 'Rootse Primary School', '15', 'Driekop', '', 'Ga - Podile'],
    ['1796971734', 30, 'Gowe Primary School', '15', 'Driekop', '', 'Gowe Village next to Dilokong Hospital'],
    ['1796971734', 30, 'Maputle Secondary School', '15', 'Leolo', '', 'Ga - Maroga Village'],
    ['1796971734', 30, 'Monamoledi Secondary School', '15', 'Malegale', '', 'New Stands, Manganeng Village'],
    ['1796971734', 30, 'Poo Secondary School', '15', 'Moroke', '', 'Selokodibeng'],
    ['1796971734', 30, 'Gobetse Secondary School', '30', 'Ngwaabe', '', 'Ga - Malekane'],
    ['1796971734', 30, 'Laerskool Steelpoort Primary School', '30', 'Ngwaabe', '', 'Farm Goudmyn, old Polokwane Road, Steelpoort'],
    ['1796971734', 30, 'Malekane Primary School', '15', 'Ngwaabe', '', 'Ga - Malekane'],
    ['1796971734', 30, 'Mashupje Secondary School', '15', 'Ngwaabe', '', 'Phasha Phokoane, Steelpoort'],
    ['1796971734', 30, 'Putlotau Secondary School', '15', 'Schoonoord', '', 'Kotsiri Village, Ga - Mashegoana'],
    ['1796971734', 30, 'Sekabate Primary School', '15', 'Tubatse', '', 'Ga - Madiseng Village'],
    ['1796971734', 30, 'Madinoge Primary School', '15', 'Tubatse', '', 'Ga – Ramaobe, Bathashoek'],
    ['1796971734', 30, 'Mmiditsi Secondary School', '30', 'Tubatse', '', 'Bothashoek, Mahubahube Village'],
    ['1796971734', 30, 'Tswelopele Primary School', '15', 'Tubatse', '', 'Bothashoek Village, Dithabaneng Section'],
    ['1796971734', 30, 'Kweledi Secondary School', '15', 'Tubatse', '', '173 Tubatse Township, Praktiseer'],
    ['1797019748', 16, 'Ratshiedana Primary School', '06', 'DZINDI', 'Foundation Phase', 'Duthuni'],
    ['1797019748', 16, 'Mahematshena Primary School', '14', 'DZINDI', 'Mathematics & Natural Sciences Gr 4 – 7', 'Dzwerani'],
    ['1797019748', 16, 'Mahematshena Primary School', '21', 'DZINDI', 'English Gr 4 – 7', 'Dzwerani'],
    ['1797019748', 16, 'Ndaedzo Secondary School', '14', 'DZINDI', 'Tshivenda & English Gr 8 - 12', 'Dzwerani'],
    ['1797019748', 16, 'Ndaedzo Secondary School', '21', 'DZINDI', 'Geography Gr 10 - 12', 'Dzwerani'],
    ['1797019748', 16, 'Shayandima Secondary School', '14', 'DZINDI', 'Geography & History Gr 10 - 12', 'Shayandima'],
    ['1797019748', 16, 'Khwevha High School', '06', 'DZINDI', 'Business Studies & Economics Gr 10 - 12', 'Khwevha'],
    ['1797019748', 16, 'Muthamaro Secondary School', '06', 'DZINDI', 'Life Sciences Gr 10 - 12', 'Manamani'],
    ['1797019748', 21, 'Tshiemuemu Secondary School', '06', 'DZONDO', 'Tshivenda Gr 8 – 12 & History Gr 10 - 12', 'Tshakhuma Luvhalani'],
    ['1797019748', 21, 'Tshiemuemu Secondary School', '14', 'DZONDO', 'Geography Gr 10 – 12 & English Gr 8 - 12', 'Tshakhuma Luvhalani'],
    ['1797019748', 21, 'Raluthaga Primary School', '06', 'DZONDO', 'Mathematics & Natural Sciences Gr 5 - 7', 'Tshakhuma Dzanangwa'],
    ['1797019748', 24, 'Sasekani High School', '14', 'GROOT LETABA', 'Xitsonga Gr 8 – 12', 'Mphakane Village'],
    ['1797019748', 24, 'Sasekani High School', '06', 'GROOT LETABA', 'Agriculture Gr 10 – 12', 'Mphakane Village'],
    ['1797019748', 24, 'Nghonyama High School', '56', 'GROOT LETABA', 'English Gr 8 - 12 & Geography Gr 10 - 12', 'Mageva Village'],
    ['1797019748', 24, 'Hinkhensile Secondary', '14', 'GROOT LETABA', 'Geography & English Gr 8 - 12', 'Xitlakati Village'],
    ['1797019748', 24, 'Makovongo High School', '06', 'KLEIN LETABA', 'English FAL Gr 10 - 12', 'Makosha Village'],
    ['1797019748', 24, 'Solani Primary School', '06', 'KLEIN LETABA', 'Foundation Phase', 'Gawula Village'],
    ['1797019748', 24, 'Muyexe Primary School', '21', 'KLEIN LETABA', 'English FAL Gr 7 & Social Sciences Gr 4 - 7', 'Muyexe Village'],
    ['1797019748', 24, 'Muninginisi Primary School', '06', 'KLEIN LETABA', 'English 5 & Xitsonga HL Gr 4', 'Muninginisi Village'],
    ['1797019748', 28, 'Matlhari High School', '06', 'KHUJWANA', 'Geography & Life Orientation Gr 10 - 12', 'Shikwambana Village, Mohlaba'],
    ['1797019748', 28, 'Matimu High School', '06', 'KHUJWANA', 'English & Economics Gr 10 - 12', 'Khujwana Village'],
    ['1797019748', 28, 'Matlhari High School', '14', 'KHUJWANA', 'Mathematics & Physical Sciences Gr 10 - 12', 'Shikwambana Village, Mohlaba'],
    ['1797019748', 28, 'Matimu High School', '14', 'KHUJWANA', 'Maths Gr 8 - 12', 'Khujwana Village, Mohlaba'],
    ['1797019748', 28, 'Mpumulana Secondary School', '06', 'KHUJWANA', 'Mathematics Gr 11 -12 & Physical Sciences Gr 10 - 12', 'Mohlaba Headkraal, Mohlaba Village'],
    ['1797019748', 28, 'Drakensig Laerskool', '06', 'LEPELLE 4', 'Mathematics & Afrikaans Gr 4 - 7', 'No. 04 Wilewale, Drakensig'],
    ['1797019748', 28, 'Masekane Primary School', '06', 'LEPELLE 4', 'Mathematics Gr 4 - 7, Natural Sciences & Technology Gr 4 - 6', 'Enable Village, Ga - Sekororo'],
    ['1797019748', 28, 'Butshwana Primary School', '14', 'LEPELLE 4', 'Foundation Phase', 'Butshwana Village, Ga - Sekororo'],
    ['1797019748', 28, 'Makgaung Primary School', '06', 'LEPELLE 4', 'Foundation Phase', 'Makgaung Village'],
    ['1797019748', 28, 'Rita Primary School', '14', 'MAFARANA', 'Sepedi & Natural Sciences Gr 4 - 7', 'Rita Village, Khopo'],
    ['1797019748', 28, 'Mbetana Primary School', '06', 'MAFARANA', 'Economi Management Sciences & English Gr 4 - 7', 'Sedan Village, Sedan'],
    ['1797019748', 33, 'Rasekgale Primary School', '06', 'BAHANANWA NORTH', 'Social Science & Sepedi HL Gr 4-6', 'Eldorado Village, Raditshaba'],
    ['1797019748', 33, 'Mabea Secondary School', '14', 'BAHANANWA NORTH', 'Sepedi HL Gr 8 - 12 & Geography Gr 10 - 12', 'Burgerrecht Village'],
    ['1797019748', 33, 'Masete Primary School', '06', 'BAHANANWA SOUTH', 'Mathematics Gr 4 - 7', 'Taaiboschgroet'],
    ['1797019748', 33, 'Ramaahlo Primary School', '06', 'BAHANANWA SOUTH', 'English & Sepedi Gr 4 - 7', 'Groetpan Village, Ga - Kibi'],
    ['1797019748', 33, 'Kaputla Nkoana Primary School', '06', 'BAHALALOGA', 'Social Sciences, Natural Sciences, Technology & English Gr 4 - 7', 'Mashobohleng, Moletjie'],
    ['1797019748', 33, 'Mariphu Primary School', '06', 'BAHALALOGA', 'Foundation Phase', 'Ramongwana No.2, Makgodu, Moletjie'],
    ['1797019748', 33, 'Wingfield Primary School', '06', 'BAKONE – VLAKFONTEIN', 'Mathematics & English FAL Gr 4 - 7', 'Mmamehlaba, Ga - Matlala'],
    ['1797019748', 33, 'Nkgopoleng Bakone Secondary School', '06', 'BAKONE – VLAKFONTEIN', 'Accounting & Business Studies Or Economics Gr 10 - 12', 'Chloe, Thabaneng, Ga - Matlala'],
    ['1797019748', 33, 'Nkgopoleng Bakone Secondary School', '14', 'BAKONE – VLAKFONTEIN', 'Agricultural Sciences Gr 10 -12 & Sepedi Gr 8 - 12', 'Chloe, Thabaneng, Ga - Matlala'],
    ['1797019748', 33, 'Kgolouthwana Secondary School', '06', 'BOCHUM EAST', 'English & History Gr 10 - 12', 'Dilaeneng Village Bochum'],
    ['1797019748', 39, 'Mamphoku Secondary School', '14', 'DIMAMO', 'Sepedi & Geography Gr 8-12', 'Ga- Makgoba, Ga - Dikgale'],
    ['1797019748', 39, 'Phalakgoro Mothoa Secondary', '14', 'LEPELLE', 'Sepedi & English Gr 8 - 12', 'Khureng Village'],
    ['1797019748', 39, 'Ditlhakaneng Primary', '06', 'LEPELLE', 'English & Social Sciences Gr 4 - 7', 'Maleupane'],
    ['1797019748', 43, 'Kgolodi Secondary School', '06', 'BALTIMORE', 'Mathematics Physical Science Gr10 - 12', 'Tipeng Village, Steilloop'],
    ['1797019748', 43, 'Kgobuki Primary School', '21', 'BALTIMORE', 'Natural Science Mathematics EMS Gr 4-7', 'Ga – Taueatswala Village Rebone 0617'],
    ['1797019748', 43, 'Sephudi Secondary School', '06', 'BALTIMORE', 'Life Sciences Gr 10 – 12 & Mathematics Gr 8 - 12', 'Ga – Taueatswala Village, Rebone'],
    ['1797019748', 43, 'Dennis Matlhaba Secondary School', '14', 'BAKENBERG NORTH', 'Mathematics Physical Sciences Gr 10 – 12', 'Matlhaba Section, Bakenberg'],
    ['1797019748', 43, 'Kolobe Ramasona Secondary School', '06', 'BAKENBERG NORTH', 'Life Sciences & Physical Sciences Gr 10 - 12', 'Bokwidi Village, Bakenberg'],
    ['1797019748', 43, 'Abiot Kolobe Primary School', '14', 'BAKENBERG SOUTH', 'Foundation Phase Gr R -3', 'Lyden Village'],
    ['1797019748', 43, 'Mookamedi Secondary School', '06', 'BAKENBERG SOUTH', 'Sepedi & Life Orientation Gr 8 - 12', 'Jakkalskuil, Mokamole Village'],
    ['1797019748', 43, 'Ramollwane Secondary School', '06', 'BAKENBERG SOUTH', 'Business Studies Gr 10 – 12, Accounting Gr 10 & Economic Management Sciences Gr 8 - 9', 'Mamatlakala Village'],
    ['1797019748', 43, 'Mabopa - a - bo - Mpuwa Primary School', '06', 'MATLALANE', 'English, Natural Sciences, Technology & Mathematics Gr 6 - 7', 'Duren Village, Ga – Matlala'],
    ['1797019748', 43, 'Nakedi Kobe Primary School', '06', 'MATLALANE', 'Foundation Phase', 'Setuplane Village, Ga – Matlala'],
    ['1797019748', 43, 'Kgabagare Primary School', '06', 'MAPELA', 'English Gr 5 – 7,', 'Matopa Village'],
    ['1797019748', 47, 'Lephalale Primary School', '06', 'ELLISRAS', 'Foundation Phase', 'No. 1160 Corner Ngoako Ramathlodi and Bushbuck Crescent, Onverwacht, Lephalale'],
    ['1797019748', 47, 'Hoerskool Ellisras', '14', 'ELLISRAS', 'Accounting & Business Studies Gr 10 – 12 & Economic Management Sciences Gr 8 - 9', 'OR Tambo Road, Lephalale'],
    ['1797019748', 47, 'Tielelo Secondary School', '06', 'ELLISRAS', 'Mathematics & Physical Sciences Gr 8 - 12', '27 Motswiri, Marapong Location, Lephalale'],
    ['1797019748', 47, 'Tielelo Secondary School', '21', 'ELLISRAS', 'Sepedi & English FAL Gr 8 - 12', '27 Motswiri, Marapong Location, Lephalale'],
    ['1797019748', 47, 'Laerskool Ellisras', '06', 'ELLISRAS', 'Mathematics Gr 6 - 7', 'OR Tambo Road, Lephalale'],
    ['1797019748', 47, 'Phegelelo High School', '14', 'ELLISRAS', 'English FAL & Sepedi Gr 8-12', '1 Mohwiliri St, Marapong'],
    ['1797019748', 47, 'Dikubu Primary School', '28', 'NABOOMSPRUIT', 'Social Sciences & Life Skills Gr 4-7', '404 Kgabo St, Mookgophong'],
    ['1797019748', 47, 'Dikubu Primary School', '35', 'NABOOMSPRUIT', 'Foundation Phase', '404 Kgabo St, Mookgophong'],
    ['1797019748', 47, 'Laerskool Eugene N Marais', '06', 'NABOOMSPRUIT', 'Mathematics & Life Orientation Gr 4 - 7', '5th St, Mookgophong'],
    ['1797019748', 47, 'Roedtan Combined School', '06', 'NABOOMSPRUIT', 'Social Sciences & Life Orientation Gr 4 - 7', '01, Monama St, Roedtan'],
    ['1797019748', 47, 'Solomon Mahlangu Secondary School', '35', 'NYLSTROOM', 'Business Studies & Economic Management Sciences Gr 10 - 12', '4519 Montonong St, Phagameng'],
    ['1797019748', 47, 'Motlhas edi Primary School', '21', 'PALALA NORTH', 'Foundation Phase', 'Motlhas edi Village, Lephalale'],
    ['1797019748', 50, 'Kaghalanamorulano Secondary School', '06', 'EENSAAM', 'English FAL Gr 10 - 12', 'Ngwaristi Village'],
    ['1797019748', 50, 'Ponti Secondary School', '14', 'GLEN COWIE', 'Agricultural Sciences & Geography Gr 10 - 12', 'Newstands Morgensons, Glen Cowie'],
    ['1797019748', 50, 'Sebjaneng Primary School', '06', 'GLEN COWIE', 'Foundation Phase', 'Mathousand Section Glen Cowie'],
    ['1797019748', 50, 'Legaletwa Secondary School', '06', 'GLEN COWIE', 'Mathematics & Physical Sciences Gr 10 - 12', 'Ga - Moloi Village'],
    ['1797019748', 50, 'Mabodibeng Secondary School', '14', 'GLEN COWIE', 'Accounting & Economics Gr 10 - 12', 'Ga - Moloi Village'],
    ['1797019748', 50, 'Rakidiwane Secondary School', '14', 'GROBLERSDAL', 'English & Sepedi Gr 8 - 12', '1518 Boschkrans Boerdery, Groblersdal'],
    ['1797019748', 50, 'Laerskool Roosenekal', '06', 'GROBLERSDAL', 'Foundation Phase', 'School St No.1, Roossenekaal'],
    ['1797019748', 50, 'Laerskool Roosenekal', '14', 'GROBLERSDAL', 'Eng HL & Afrikaans FAL Gr 4 - 7', 'School St No.1, Roossenekaal'],
    ['1797019748', 50, 'Moosrivier Primary School', '06', 'GROBLERSDAL', 'English, Mathematics, Natural Sciences Gr 4 - 7', 'Schoeman Boerdery, Groblersdal'],
    ['1797019748', 50, 'Bopanag Primary School', '14', 'HLOGOTLOU', 'Foundation Phase', 'Mpudulle Village'],
    ['1797019748', 50, 'Makhuma Primary School', '06', 'HLOGOTLOU', 'Isindebele & Mathematics Gr 4 - 7', 'Sehlakwane Village'],
    ['1797019748', 50, 'Onane Primary School', '06', 'HLOGOTLOU', 'English & Sepedi Gr 6 - 7', 'Monsterlus Unit B'],
    ['1797019748', 50, 'Hlabi Secondary School', '14', 'MANTHOLE', 'Geography & History Gr 10 - 12', 'Mogaung Village'],
    ['1797019748', 54, 'Mogale wa Bagale Technical School', '35', 'BOGWASHA', 'Engineering Graphics & Design & Civil Technology Gr 10 - 12', '1560 Sediba St, Elephant Hill 1, Burgersfort'],
    ['1797019748', 54, 'Mahlashi Primary School', '06', 'BOGWASHA', 'English & Life Orientation Gr 7', 'Mahlashi Village'],
    ['1797019748', 54, 'Mafemane Primary School', '21', 'BOGWASHA', 'Mathematics & English Gr 4 - 7', 'Manoke Village'],
    ['1797019748', 54, 'Dikotope Secondary School', '06', 'BOGWASHA', 'Life Sciences Gr 10 - 12', 'Ga - Motodi Village'],
    ['1797019748', 54, 'Lehlabile Secondary School', '42', 'BOGWASHA', 'Sepedi HL Gr 8 - 12', 'Alverton Village'],
    ['1797019748', 54, 'Manoke High School', '28', 'BOGWASHA', 'Accounting Gr 8 - 12 & Economics Gr 10 - 12', 'Manoke Village'],
    ['1797019748', 54, 'Laerskool/Burgersfort', '06', 'BOGWASHA', 'Foundation Phase', 'Kort St 1, Burgersfort'],
    ['1797019748', 54, 'Maboragane Secondary School', '06', 'DILOKONG', 'Geography Gr 10 - 12, English & Sepedi Gr 8 - 12', 'Modimolle'],
    ['1797019748', 54, 'Mamokgalake Primary School', '14', 'DILOKONG', 'Mathematics Gr 4 - 5; Life Skills Gr 5 & Natural Sciences & Technology Gr 6', 'Ga – Selepe'],
    ['1797019748', 54, 'Monametse Primary School', '06', 'DILOKONG', 'Mathematics & English Gr 4 - 6', 'Monametse Village'],
    ['1797019748', 54, 'Tshabelang Dinoko Secondary School', '06', 'DRAKENSBERG', 'Accounting & Economics Gr 10 - 12', 'Leboeng'],
    ['1797019748', 54, 'Moraba Primary School', '06', 'DRAKENSBERG', 'Sepedi & English Gr 4 - 7', 'Ga - Moraba'],
    ['1797019748', 54, 'Sekibidi Primary School', '06', 'DRAKENSBERG', 'Foundation Phase', 'Tswenyane'],
]

if __name__ == '__main__':
    main()
