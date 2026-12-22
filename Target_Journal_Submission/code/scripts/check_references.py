"""Compare every DOI in the reference list with Crossref (title words, year, volume, first page). python check_references.py part1_dir"""
import json, re, sys, time, urllib.request
sys.path.insert(0, sys.argv[1]); from part1 import REFS
bad = 0
for k, r in REFS.items():
    m = re.search(r"doi\.org/(\S+)$", r)
    if not m: print("no DOI  ", k, r[-60:]); continue
    for t in range(6):
        try: w = json.load(urllib.request.urlopen("https://api.crossref.org/works/" + m.group(1), timeout=20))["message"]; break
        except Exception as e: w = None; time.sleep(2 + t)
    if not w: print("NO REPLY", k); bad += 1; continue
    norm = lambda s: set(re.findall(r"[a-z]{4,}", s.lower())); t = norm(w["title"][0]); hit = len(t & norm(r)) / max(len(t), 1); yrs = {str(w[x]["date-parts"][0][0]) for x in ("issued", "published-print", "published-online") if x in w and w[x]["date-parts"][0][0]}; pg = (w.get("page") or w.get("article-number") or "").split("-")[0]; fam = [a.get("family", "") for a in w.get("author", [])]
    ok = hit > .8 and any(y in r for y in yrs) and (not w.get("volume") or w["volume"] in r) and (not pg or pg in r) and all(f.split()[-1].lower() in r.lower() for f in fam[:1] if f)
    bad += not ok; print("ok      " if ok else "CHECK   ", k, "" if ok else (w["title"][0], yrs, w.get("volume"), pg, fam))
print("to check:", bad)
