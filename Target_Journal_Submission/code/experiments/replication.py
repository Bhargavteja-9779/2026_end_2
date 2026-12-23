"""Replication study (protocol: "Second extension"). A small study of whole groups with distinct spectra claims a winner; do the groups that were not
drawn agree? No null is constructed and nothing is drawn twice. Writes ../results/replication.csv and replication.json"""
import itertools, json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from src import comparison as c
from extension import load, TINY
from simulate import rng_for
S = (11, 22, 33); CLS = {"urine": ["urine_diabetes"], "sers": ["sers532_stroke", "sers633_stroke"], "tissue": ["tissue_cancer"]}
REG = {"afsis": ["afsis_tc", "afsis_clay", "afsis_ph"], "icraf": ["icraf_clay", "icraf_ph", "icraf_cec"], "mir": [f"mir_{t}" for t in ("oc", "clay", "ph", "cec", "nitrogen")], "vis": ["vis_tc"], "milk": [f"milk_{t}" for t in ("fat", "protein", "lactose", "urea")]}
def one(a):
    src, task, B = a; cl = src in CLS; K = 20 if cl else 5; m = {"tissue": 4, "icraf": 5}.get(src, 10 if cl else 20); need = {"tissue": 4, "icraf": 5}.get(src, 8 if cl else 20)
    E, gi, size, start, names = load(ROOT / "data/predictions", task, need); L = (np.abs(E) > .5).astype(float) if cl else E ** 2; gm = np.array([np.bincount(gi, e) / size for e in L]); n = len(size); r = rng_for(task, None, K, m, "replication"); hosp = None
    if src == "tissue":
        z = np.load(ROOT / f"data/predictions/{task}.npz"); g = z["group"]; u, first, k = np.unique(g, return_index=True, return_counts=True); hosp = z["hospital"][first][k >= need]
    ix = np.empty((B, K, m), int); rest = np.ones((B, n), bool)                         # ix: rows used; rest: groups the claim is checked on
    for b in range(B):
        d = r.choice(n if hosp is None else np.flatnonzero(hosp == r.choice(np.unique(hosp))), K, replace=False); rest[b, d] = False
        if hosp is not None: rest[b] = hosp != hosp[d[0]]
        for q, k in enumerate(d): t = r.permutation(size[k])[:m]; ix[b, q] = start[k] + (t if len(t) == m else np.r_[t, np.full(m - len(t), t[0])])    # filled entries are masked below
    full = np.array([[size[np.searchsorted(start, ix[b, q, 0], "right") - 1] >= m for q in range(K)] for b in range(B)]); W = L[:, ix]; w = rest / rest.sum(1, keepdims=True); R = gm @ w.T; out = []
    if not full.all():                                                                 # some patients have eight or nine scans: use the scans they have
        mask = np.array([[np.r_[True, ix[b, q, 1:] != ix[b, q, 0]] for q in range(K)] for b in range(B)]); W = np.where(mask, W, np.nan)
    for i, j in itertools.combinations(range(len(names)), 2):
        A, D = W[i], W[j]; d = np.nanmean(A - D, 2); s = np.sign(np.nanmean(A - D, (1, 2))); sg = np.sign(d.mean(1)); o = np.sign(R[i] - R[j])
        if cl: T = dict(usual=(c.mcnemar(np.nan_to_num(A), np.nan_to_num(D)), s), group=(c.mean_t(d), sg))
        else: MA, MB = A.mean(2), D.mean(2); T = dict(usual=(c.sample_t(A - D), s), group=(c.mean_t(d), sg), two_scale=(c.two_scale(MA, MB), sg))
        for t, (p, v) in T.items(): x = p < .05; out.append(dict(source=src, task=task, A=names[i], B=names[j], test=t, claims=x.mean(), contradicted=(x & (v * o < 0)).mean()))
    return out
if __name__ == "__main__":
    J = [(s, f"{t}_{k}", 500) for s, ts in {**CLS, **REG}.items() for t in ts for k in S]
    with ProcessPoolExecutor(4) as e: d = pd.DataFrame(sum(e.map(one, J), []))
    d.to_csv(ROOT.parent / "results/replication.csv", index=False); d["pair"] = d.A + d.B; d["target"] = d.task.str.rsplit("_", n=1).str[0]; u = d.groupby(["source", "target", "pair", "test"])[["claims", "contradicted"]].mean().reset_index(); rng = np.random.default_rng(0); r = {}
    for (s, t), g in u.groupby(["source", "test"]):
        v = g[["claims", "contradicted"]].to_numpy(); b = v[rng.integers(len(v), size=(2000, len(v)))].mean(1); r.setdefault(s, {})[t] = dict(claims=float(v[:, 0].mean()), contradicted=[float(v[:, 1].mean()), *map(float, np.percentile(b[:, 1], [2.5, 97.5]))], share=float(v[:, 1].sum() / v[:, 0].sum()))
    F = ("urine", "sers", "tissue", "afsis", "icraf", "mir"); r["F3"] = dict(met=bool(all(r[s]["usual"]["contradicted"][0] > r[s]["group"]["contradicted"][0] for s in F)), sources=list(F)); (ROOT.parent / "results/replication.json").write_text(json.dumps(r, indent=1))
    for s in r: print(s, {t: (round(100 * v["claims"], 1), round(100 * v["contradicted"][0], 2), round(100 * v["share"])) for t, v in r[s].items()} if s != "F3" else r[s])
