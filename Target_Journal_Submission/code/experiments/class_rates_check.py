"""Recomputes the main numbers of the fifth extension without the functions of the project, and repeats them after dealing the spectra of one class
to its patients at random. Writes ../results/class_rates_check.json"""
import json, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import binomtest, ttest_1samp
ROOT = pathlib.Path(__file__).resolve().parents[1]; T = dict(urine=("urine_diabetes", 8), sers532=("sers532_stroke", 10), tissue=("tissue_cancer", 4), oes=("oes_neoplasia", 50)); N = 200
def balance(x):
    """Weights exp(l x) at the minimum of the sum of exp(l x): there the weighted mean of x is zero."""
    if x.min() >= 0 or x.max() <= 0: return None
    s = np.abs(x).max(); l = minimize_scalar(lambda l: np.log(np.exp(l * x / s - max(l * x / s)).sum()) + max(l * x / s), bracket=(-1, 1)).x; w = np.exp(l * x / s - max(l * x / s)); w /= w.sum(); return w if abs(w @ x) < 1e-5 else None
def job(a):
    name, cls, scramble = a; f, m = T[name]; r = np.random.default_rng([len(name), cls, scramble, 5]); z = np.load(ROOT / f"data/predictions/{f}_11.npz"); G, y, wrong = z["group"], z["y"], z["pred"] != z["y"][:, None]; ids = [g for g in np.unique(G) if (y[G == g] == cls).all() and (G == g).sum() >= m]; rows = [np.flatnonzero(G == g) for g in ids]
    if scramble: q = r.permutation(np.concatenate(rows)); rows = np.split(q, np.cumsum([len(x) for x in rows])[:-1])
    hit = [[], []]
    for i in range(8):
        for j in range(i):
            d = wrong[:, i].astype(int) - wrong[:, j].astype(int); w = balance(np.array([d[x].mean() for x in rows]))
            if w is None: continue
            for _ in range(N):
                v = np.array([d[r.permutation(rows[k])[:m]] for k in r.choice(len(rows), 20, p=w)]); b, c = int((v > 0).sum()), int((v < 0).sum()); t = v.mean(1); hit[0].append(b + c > 0 and binomtest(b, b + c).pvalue < .05); hit[1].append(t.std() > 0 and ttest_1samp(t, 0).pvalue < .05)
    return name, "sensitivity" if cls else "specificity", "scrambled" if scramble else "real", float(np.mean(hit[0])), float(np.mean(hit[1]))
if __name__ == "__main__":
    o = {}
    with ProcessPoolExecutor(4) as e:
        for n, q, s, a, b in e.map(job, [(n, c, s) for n in T for c in (0, 1) for s in (0, 1)]): o.setdefault(n, {}).setdefault(q, {})[s] = dict(mcnemar=a, patient_t=b)
    (ROOT.parent / "results/class_rates_check.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o))
