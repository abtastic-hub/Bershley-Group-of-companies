#!/usr/bin/env python3
"""Keep the published vacancy counts and metadata in step with vacancies.js.

Run after changing vacancies.js and publish the generated pages in the same
commit. No network requests or extra Python dependencies are needed.
"""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import json
import re
import subprocess
from pathlib import Path
from zoneinfo import ZoneInfo

PROVINCES = (
    "Eastern Cape", "Free State", "Gauteng", "KwaZulu-Natal", "Limpopo",
    "Mpumalanga", "North West", "Northern Cape", "Western Cape",
)
# Africa/Johannesburg is used by the browser, publisher and homepage.
ACTIVE_HELPER = r'''// ====== VACANCY COUNT AND EXPIRY RULE (shared with province pages) ======
window.bershleyVacancyDay = function(){
  const p = new Intl.DateTimeFormat("en-CA", {timeZone:"Africa/Johannesburg", year:"numeric", month:"2-digit", day:"2-digit"}).formatToParts(new Date());
  const get = type => p.find(x => x.type === type).value;
  return get("year") + "-" + get("month") + "-" + get("day");
};
window.bershleyVacancyIsActive = function(v, day){
  if (!v.closing) return true; // Retain the site's existing undated-listing policy.
  const s = String(v.closing);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) return false;
  const t = new Date(s + "T00:00:00Z");
  return !isNaN(t.valueOf()) && t.toISOString().slice(0,10) === s && s >= (day || window.bershleyVacancyDay());
};

'''
SITE_COUNTER = r'''// Live teaching-vacancy counter from the same published feed (with daily expiry).
(function () {
  const el = document.getElementById("liveStat");
  if (!el) return;
  const p = new Intl.DateTimeFormat("en-CA", {timeZone:"Africa/Johannesburg",year:"numeric",month:"2-digit",day:"2-digit"}).formatToParts(new Date());
  const get = type => p.find(x => x.type === type).value;
  const today = get("year") + "-" + get("month") + "-" + get("day");
  fetch("vacancy-counts.json", {cache:"no-store"}).then(r => {
    if (!r.ok) throw new Error("Count feed unavailable");
    return r.json();
  }).then(data => {
    if (!Number.isInteger(data.undated) || !data.closingDates) return;
    const n = Object.entries(data.closingDates).reduce((sum,[day,count]) =>
      day >= today && Number.isInteger(count) ? sum + count : sum, data.undated);
    el.textContent = n.toLocaleString("en-ZA");
  }).catch(() => {}); // Keep the published HTML fallback if the request fails.
})();
'''
PROVINCE_COUNTER = r'''  // Live provincial count and search/share metadata; use exactly the rendered list.
  const n = active.length, post = n === 1 ? "post" : "posts";
  const total = document.getElementById("provinceTotal");
  const label = document.getElementById("provincePostLabel");
  if (total) total.textContent = n.toLocaleString("en-ZA");
  if (label) label.textContent = "live " + post;
  document.title = `Teaching Vacancies in ${PROVINCE} (${n} ${post}) — South Africa | Bershley Group`;
  const setMeta = (selector, content) => {
    const node = document.querySelector(selector);
    if (node) node.setAttribute("content", content);
  };
  setMeta('meta[property="og:title"]', `Teaching Vacancies in ${PROVINCE} (${n} ${post}) | Bershley Group`);
  const noun = n === 1 ? "teacher vacancy" : "teacher vacancies";
  setMeta('meta[name="description"]', `${n} ${noun} in ${PROVINCE}, South Africa, updated every 6 hours. View full post details and application instructions.`);
  setMeta('meta[property="og:description"]', `${n} ${noun} in ${PROVINCE}, updated every 6 hours. Full post details on-site.`);
'''
def replace_once(text, old, new, label):
    if text.count(old) != 1:
        raise ValueError(f"Unexpected {label} format (expected one matching anchor)")
    return text.replace(old, new, 1)

def sub_once(text, pattern, replacement, label):
    text, count = re.subn(pattern, replacement, text, count=0)
    if count != 1:
        raise ValueError(f"Unexpected {label} format ({count} matching anchors)")
    return text

def patch_feed(text):
    if "// ====== VACANCY COUNT AND EXPIRY RULE" not in text:
        marker = "// ====== RENDERING (only runs on the vacancies page) ======"
        text = replace_once(text, marker, ACTIVE_HELPER + marker, "national renderer")
        text = replace_once(
            text,
            '  const today = new Date(); today.setHours(0,0,0,0);\n'
            '  const activeVacancies = vacancies.filter(v => !v.closing || new Date(v.closing + "T23:59:59") >= today);',
            '  const today = window.bershleyVacancyDay();\n'
            '  const activeVacancies = vacancies.filter(v => window.bershleyVacancyIsActive(v, today));',
            "national expiration rule",
        )
    return text

def patch_province(text):
    if "// Live provincial count and search/share metadata" not in text:
        text = replace_once(text,
            '  const today = new Date(); today.setHours(0,0,0,0);',
            '  const today = window.bershleyVacancyDay();', "provincial day")
        text = replace_once(text,
            '  const active = vacancies.filter(v => inProvince(v) && (!v.closing || new Date(v.closing + "T23:59:59") >= today));',
            '  const active = vacancies.filter(v => inProvince(v) && window.bershleyVacancyIsActive(v, today));',
            "provincial expiration rule")
        text = sub_once(text,
            r'  // Keep the headline count honest as posts expire/arrive\n  var h1 = [^\n]+\n  if \(h1 && active.length\) [^\n]+\n',
            lambda _: PROVINCE_COUNTER, "old provincial count")
    return text

def patch_site(text):
    if "// Live teaching-vacancy counter from the same published feed" not in text:
        text = sub_once(text,
            r'(?ms)^// Live vacancy counter on the welcome page;[^\n]*\n\(function \(\) \{.*?^\}\)\(\);\n?',
            lambda _: SITE_COUNTER, "old homepage counter")
    return text

def snapshot(feed, today):
    # Evaluate only the data array, existing province resolver and known expiry
    # helper inside an isolated Node vm (not the page renderer or any UI code).
    match = re.search(r'\bconst\s+vacancies\s*=\s*\[', feed)
    if not match:
        raise ValueError("Vacancy array start not found")
    stop = re.search(r'(?m)^[ \t]*\];[ \t]*$', feed[match.end():])
    if not stop:
        raise ValueError("Vacancy array end not found")
    data = feed[match.start():match.end()+stop.end()]
    resolver = re.search(r'(?ms)^window\.provinceOf\s*=\s*function\(v\)\{.*?^\};', feed)
    if not resolver:
        raise ValueError("Province resolver not found")
    src = (
        "const window = {};\n" + data + "\n" + resolver.group(0) + "\n" + ACTIVE_HELPER
        + """
const day = """ + json.dumps(today) + """;
const provinces = Object.fromEntries(""" + json.dumps(PROVINCES) + """.map(p=>[p,0]));
const active = vacancies.filter(v => window.bershleyVacancyIsActive(v, day));
let undated=0, unassigned=0;
const closingDates={};
for (const v of active) {
  if (!v.closing) undated++;
  else closingDates[v.closing]=(closingDates[v.closing]||0)+1;
  const p=window.provinceOf(v);
  if (Object.hasOwn(provinces,p)) provinces[p]++;
  else unassigned++;
}
JSON.stringify({asOf:day,total:active.length,undated,unassigned,closingDates,provinces});
"""
    )
    wrapper = "const vm=require('node:vm');let s='';process.stdin.setEncoding('utf8');process.stdin.on('data',x=>s+=x);process.stdin.on('end',()=>process.stdout.write(vm.runInNewContext(s,Object.create(null),{timeout:10000})));"
    stats = json.loads(subprocess.run(["node","-e",wrapper],input=src,text=True,check=True,capture_output=True).stdout)
    assert stats["total"] == stats["undated"] + sum(stats["closingDates"].values())
    assert stats["total"] == stats["unassigned"] + sum(stats["provinces"].values())
    return stats

def set_meta(text, attr, key, value):
    return sub_once(text, rf'(<meta\s+{attr}="{re.escape(key)}"\s+content=")[^"]*(")',
                    lambda m: m[1]+value+m[2], key)

def count_element(text, element_id, n):
    return sub_once(text, rf'(<b\b[^>]*\bid="{element_id}"[^>]*>)[^<]*(</b>)',
        lambda m: m[1]+f"{n:,}"+m[2], element_id)

def patch_province_html(text, p, n):
    post = "post" if n == 1 else "posts"
    noun = "teacher vacancy" if n == 1 else "teacher vacancies"
    title = f"Teaching Vacancies in {p} ({n} {post})"
    text = sub_once(text, r'<title>[^<]*</title>', lambda _: f"<title>{title} — South Africa | Bershley Group</title>", f"{p} title")
    text = set_meta(text,"name","description",f"{n} {noun} in {p}, South Africa, updated every 6 hours. View full post details and application instructions.")
    text = set_meta(text,"property","og:title",f"{title} | Bershley Group")
    text = set_meta(text,"property","og:description",f"{n} {noun} in {p}, updated every 6 hours. Full post details on-site.")
    old = '<p class="lead">The latest teaching posts we know about. Open any post for the full details, requirements and application instructions.</p>'
    lead = f'<p class="lead"><b id="provinceTotal" style="color:var(--accent)">{n:,}</b> <span id="provincePostLabel">live {post}</span> in {p}, updated every 6 hours. Open any post for the full details, requirements and application instructions.</p>'
    if 'id="provinceTotal"' in text:
        text = count_element(text,"provinceTotal",n)
        text = sub_once(text,r'(<span id="provincePostLabel">)[^<]*(</span>)',lambda m:m[1]+"live "+post+m[2],f"{p} count label")
    else:
        text = replace_once(text,old,lead,f"{p} count paragraph")
    return text

def versions(text, hashes):
    # Update query-string versions on publication so cached scripts never hide
    # a newly deployed feed. Do not alter EA data or unrelated resources.
    for filename, digest in hashes.items():
        text = re.sub(r'(src=")'+re.escape(filename)+r'(?:\?[^"]*)?(")',
                      lambda m:m[1]+filename+"?v="+digest+m[2],text)
    return text

def sync(root, today, check=False):
    paths = ["vacancies.js","province.js","site.js","index.html","vacancies.html"]+[f"vacancies-{p.lower().replace(' ','-')}.html" for p in PROVINCES]
    original = {name:(root/name).read_text(encoding="utf-8") for name in paths}
    updated = original.copy()
    updated["vacancies.js"] = patch_feed(original["vacancies.js"])
    updated["province.js"] = patch_province(original["province.js"])
    updated["site.js"] = patch_site(original["site.js"])
    stats = snapshot(updated["vacancies.js"], today)
    updated["index.html"] = count_element(original["index.html"],"liveStat",stats["total"]).replace("Current posts across South Africa","Current teaching posts across South Africa")
    updated["vacancies.html"] = count_element(original["vacancies.html"],"vacTotal",stats["total"])
    for province,n in stats["provinces"].items():
        name=f"vacancies-{province.lower().replace(' ','-')}.html"
        updated[name]=patch_province_html(original[name],province,n)
    # Page HTML and feed are published together with digest-based cache busting.
    hashes={name:hashlib.sha256(updated[name].encode()).hexdigest()[:12] for name in ("vacancies.js","site.js","province.js")}
    for name in paths:
        if name.endswith(".html"):
            updated[name]=versions(updated[name],hashes)
    output_name="vacancy-counts.json"
    if (root/output_name).is_file():
        original[output_name]=(root/output_name).read_text(encoding="utf-8")
    updated[output_name]=json.dumps(stats,ensure_ascii=False,indent=2,sort_keys=True)+"\n"
    changed=[name for name,value in updated.items() if original.get(name)!=value]
    if check and changed:
        raise SystemExit(f"Counts out of sync: {', '.join(changed)}")
    if not check:
        # Validate all generated scripts before writing any of the files.
        for name in ("vacancies.js","site.js","province.js"):
            if name in changed:
                subprocess.run(["node","--check"],input=updated[name],text=True,check=True,capture_output=True)
        for name in changed:
            path=root/name
            tmp=path.with_suffix(path.suffix+".count-sync.tmp")
            tmp.write_text(updated[name],encoding="utf-8")
            tmp.replace(path)
    print(f"Live teaching vacancy count: {stats['total']}; undated: {stats['undated']}; unassigned: {stats['unassigned']}")
    for p,n in stats["provinces"].items():
        print(f"{p}: {n}")
    print(f"Changed {len(changed)} files: {', '.join(changed)}")
    return stats

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--root",type=Path,default=Path("."))
    ap.add_argument("--as-of",default=dt.datetime.now(ZoneInfo("Africa/Johannesburg")).date().isoformat())
    ap.add_argument("--check",action="store_true")
    args=ap.parse_args()
    dt.date.fromisoformat(args.as_of)
    sync(args.root,args.as_of,args.check)

if __name__=="__main__":
    main()
