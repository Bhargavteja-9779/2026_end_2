"""Independent recomputation of the AUC results: no import from the project; explicit comparison of every pair of spectra, another random stream, and a control in which
spectra are dealt to patients at random within each class. Writes ../results/auc_check.json"""
import itertools, json, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import stats
from sklearn.metrics import roc_auc_score
ROOT = pathlib.Path(__file__).resolve().parents[1]; B = 150; FILES = dict(urine=("urine_diabetes", 8), sers=("sers532_stroke", 10), tissue=("tissue_cancer", 4), oes=("oes_neoplasia", 50))
def one(a):
    name, seed = a; f, m = FILES[name]; z = np.load(ROOT / f"data/predictions/{f}_{seed}.npz"); y, S = z["y"], z["score"].astype(float); r = np.random.default_rng(4242 + seed); res = {}
    for label, g in (("real", z["group"].astype(str)), ("scrambled", None)):
        if g is None: g = z["group"].astype(str).copy(); [g.__setitem__(np.flatnonzero(y == c), r.permutation(g[y == c])) for c in (0, 1)]
        by = {c: [i for i in (np.flatnonzero((g == u) & (y == c)) for u in np.unique(g[y == c])) if len(i) >= m and not ((g == g[i[0]]) & (y != c)).any()] for c in (0, 1)}
        ip, iq = np.concatenate(by[1]), np.concatenate(by[0]); wp, wq = np.concatenate([np.full(len(i), 1 / len(i)) for i in by[1]]), np.concatenate([np.full(len(i), 1 / len(i)) for i in by[0]])
        true = [roc_auc_score(np.r_[np.ones(len(ip)), np.zeros(len(iq))], np.r_[s[ip], s[iq]], sample_weight=np.r_[wp, wq]) for s in S.T]; hit = np.zeros(2); n = 0
        for _ in range(B):
            p = np.concatenate([r.permutation(by[1][k])[:m] for k in r.integers(len(by[1]), size=10)]); q = np.concatenate([r.permutation(by[0][k])[:m] for k in r.integers(len(by[0]), size=10)]); W = [np.sign(s[p][:, None] - s[q]) / 2 + .5 for s in S.T]
            for i, j in itertools.combinations(range(S.shape[1]), 2):
                d = W[i] - W[j]; e = d.mean() - (true[i] - true[j]); v, u = d.mean(1), d.mean(0); se = np.sqrt(np.var(v, ddof=1) / len(v) + np.var(u, ddof=1) / len(u)); hit[0] += se > 0 and abs(e / se) > 1.959964
                V, U = v.reshape(10, m).mean(1), u.reshape(10, m).mean(1); hit[1] += welch(V, U, e) < .05; n += 1
        res[label] = (hit / n).tolist()
    return name, res
def welch(V, U, e): a, b = np.var(V, ddof=1) / 10, np.var(U, ddof=1) / 10; return 1. if a + b == 0 else 2 * stats.t.sf(abs(e) / np.sqrt(a + b), (a + b) ** 2 / (a ** 2 / 9 + b ** 2 / 9))
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(one, [(n, s) for n in FILES for s in (11, 22, 33)]))
    o = {n: {k: dict(zip(("delong", "clustered"), np.mean([r[k] for m, r in R if m == n], 0).tolist())) for k in ("real", "scrambled")} for n in FILES}; (ROOT.parent / "results/auc_check.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o))
