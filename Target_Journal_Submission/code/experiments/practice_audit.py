"""Practice audit. python experiments/practice_audit.py fetch CACHE_DIR     draws papers and stores the passages to be read
Rules, fixed before reading. For each paper, from the main text only:
 eligible  original study; predictive models are fitted to Raman, SERS, NIR, MIR or FTIR spectra and tested on held-out or cross-validated data
 compare   performance of at least two learning algorithms (not only settings or pre-treatments of one) is reported on the same data
 test      a significance test or an interval is applied to the DIFFERENCE between models (e.g. McNemar, DeLong, paired t, Wilcoxon). Tests
           used for other purposes, and an interval or SD for one model alone, do not count
 repeats   more than one spectrum (scan, spot, pixel, cell) per specimen enters the models as separate rows: yes / no / unclear
 grouped   if repeats = yes: the text states that all spectra of a specimen stay on one side of the split: yes / not stated
Coded once by an AI system from the stored passages, going back to the full text when a passage is not enough. No paper is named as faulty."""
import json, pathlib, re, sys, time, urllib.parse, urllib.request
import random
API = "https://www.ebi.ac.uk/europepmc/webservices/rest/"; N, SEED = 60, 20261223
J = ["Talanta", "Analytica chimica acta", "Analytical chemistry", "The Analyst", "Analytical and bioanalytical chemistry", "Analytical methods : advancing methods and applications", "ACS sensors", "Biosensors & bioelectronics", "Food chemistry", "Food chemistry: X", "Spectrochimica acta. Part A, Molecular and biomolecular spectroscopy"]
T = '(TITLE_ABS:"Raman" OR TITLE_ABS:"SERS" OR TITLE_ABS:"near-infrared" OR TITLE_ABS:"NIR" OR TITLE_ABS:"mid-infrared" OR TITLE_ABS:"FTIR" OR TITLE_ABS:"infrared spectroscopy") AND (TITLE_ABS:"machine learning" OR TITLE_ABS:"deep learning" OR TITLE_ABS:"partial least squares" OR TITLE_ABS:"chemometric" OR TITLE_ABS:"chemometrics" OR TITLE_ABS:"neural network") AND PUB_YEAR:[2024 TO 2026] AND OPEN_ACCESS:y AND IN_EPMC:y NOT PUB_TYPE:"review"'
KEY = dict(test=r"McNemar|DeLong|Wilcoxon|paired t|t-test|ANOVA|Friedman|Nemenyi|significan\w+ (?:better|higher|lower|differen|improv|outperform)|p ?[<=] ?0\.\d+|confidence interval", split=r"cross[- ]validat|leave-one|train\w* (?:set|and test)|test set|held[- ]out|split|hold-?out|validation set", repeats=r"spectra (?:were|was|per|from|for|of each)|per (?:sample|patient|specimen|cell|spot)|replicate|each sample|each patient|\d+ spectra|pixels")
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "practice-audit"}), timeout=40).read().decode("utf8", "replace")
        except Exception: time.sleep(1 + 2 * k)
    return ""
def fetch(cache):
    from concurrent.futures import ThreadPoolExecutor
    cache = pathlib.Path(cache); cache.mkdir(parents=True, exist_ok=True); frame = []
    for j in J:
        r = json.loads(get(API + "search?" + urllib.parse.urlencode(dict(query=f'JOURNAL:"{j}" AND {T}', format="json", pageSize=200)))); frame += [dict(pmcid=x["pmcid"], doi=x.get("doi"), journal=j, year=x["pubYear"], title=x["title"]) for x in r["resultList"]["result"] if x.get("pmcid")]
    frame = sorted({f["pmcid"]: f for f in frame}.values(), key=lambda f: f["pmcid"]); pickd = sorted(random.Random(SEED).sample(frame, min(N, len(frame))), key=lambda f: f["pmcid"])
    def one(f):
        x = get(API + f["pmcid"] + "/fullTextXML"); (cache / (f["pmcid"] + ".xml")).write_text(x); b = re.search(r"<body.*?</body>", x, re.S); t = re.sub(r"<(?:table-wrap|disp-formula|ref-list).*?</(?:table-wrap|disp-formula|ref-list)>", " ", b.group(0) if b else "", flags=re.S); t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t)); S = re.split(r"(?<=[.!?]) (?=[A-Z])", t); f["words"] = len(t.split()); f["passages"] = {k: [s[:330] for s in S if re.search(v, s, re.I)][:14] for k, v in KEY.items()}; (cache / (f["pmcid"] + ".txt")).write_text(t); return f
    with ThreadPoolExecutor(4) as p: out = list(p.map(one, pickd))
    (cache / "sample.json").write_text(json.dumps(dict(frame=len(frame), by_journal={j: sum(f["journal"] == j for f in frame) for j in J}, papers=out), indent=1)); print(len(frame), len(out), sum(o["words"] > 500 for o in out), {j: sum(f["journal"] == j for f in out) for j in J})
if __name__ == "__main__": fetch(sys.argv[2])
