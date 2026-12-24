"""Compare every DOI in the reference list with Crossref, or DataCite for data sets (title words, year, volume, first page).
python check_references.py part1_dir"""
import json, re, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, sys.argv[1]); from part1 import REFS


def get(url):
    for t in range(6):
        try: return json.load(urllib.request.urlopen(url, timeout=20))
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except Exception: pass
        time.sleep(2 + t)
    return "no reply"


def check(item):
    k, r = item; m = re.search(r"doi\.org/(\S+)$", r); words = lambda s: set(re.findall(r"[a-z]{4,}", s.lower())); share = lambda t: len(words(t) & words(r)) / max(len(words(t)), 1)
    if not m: return "no DOI", k, r[-60:]
    w = get("https://api.crossref.org/works/" + m.group(1))
    if w is None:  # not registered with Crossref: data set
        d = get("https://api.datacite.org/dois/" + m.group(1))
        if not d or d == "no reply": return "NO REPLY", k, ""
        a = d["data"]["attributes"]; t = a["titles"][0]["title"]; ok = share(t) > .8 and str(a["publicationYear"]) in r
        return ("ok data", k, "") if ok else ("CHECK", k, (t, a["publicationYear"]))
    if w == "no reply": return "NO REPLY", k, ""
    w = w["message"]; yrs = {str(w[x]["date-parts"][0][0]) for x in ("issued", "published-print", "published-online") if x in w and w[x]["date-parts"][0][0]}
    pg = (w.get("page") or w.get("article-number") or "").split("-")[0]; fam = [a.get("family", "") for a in w.get("author", [])]
    ok = share(w["title"][0]) > .8 and any(y in r for y in yrs) and (not w.get("volume") or w["volume"] in r) and (not pg or pg in r) and all(f.split()[-1].lower() in r.lower() for f in fam[:1] if f)
    return ("ok", k, "") if ok else ("CHECK", k, (w["title"][0], yrs, w.get("volume"), pg, fam))


with ThreadPoolExecutor(4) as ex: out = list(ex.map(check, REFS.items()))
for s, k, x in out: print(f"{s:9s}", k, x)
print("to check:", sum(s in ("CHECK", "NO REPLY") for s, _, _ in out))
