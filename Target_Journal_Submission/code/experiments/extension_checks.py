"""Checks of the extension, written without the simulation code of the project (only numpy, scipy, pandas).
distinct: 20 different patients and every one of their scans once (urine) or 10 different spectra (SERS)
recomputed: same settings as the main analysis, other random numbers. Results: ../results/extension_checks.json"""
import itertools, json, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import stats
from scipy.optimize import brentq
P = pathlib.Path(__file__).resolve().parents[1] / "data/predictions"; O = P.parents[2] / "results"; r = np.random.default_rng(987654321); N = 400
def weights(d):
    f = lambda l: np.sum(np.exp(l * d) * d); l = brentq(f, -400, 400); w = np.exp(l * d); return w / w.sum()
def one(b, c): return stats.binomtest(int(b), int(b + c)).pvalue if b + c else 1.
def classes(a):
    src, tasks, m, need = a; r = np.random.default_rng([987654321, len(src)]); acc = {k: [] for k in ("mcnemar_distinct", "patient_t_distinct", "mcnemar_recomputed", "patient_t_recomputed")}
    for t, s in itertools.product(tasks, (11, 22, 33)):
        z = np.load(P / f"{t}_{s}.npz"); W = z["pred"] != z["y"][:, None]; G = [np.where(z["group"] == g)[0] for g in np.unique(z["group"])]; G = [g for g in G if len(g) >= need]
        for i, j in itertools.combinations(range(8), 2):
            d = np.array([W[g, i].mean() - W[g, j].mean() for g in G]); w = weights(d)
            for kind in ("distinct", "recomputed"):
                a = q = 0
                for _ in range(N // len(tasks) // 2):
                    if kind == "distinct": ps = r.choice(len(G), 20, replace=False, p=w); rows = [r.choice(G[k], min(m, len(G[k])), replace=False) for k in ps]
                    else: ps = r.choice(len(G), 20, p=w); rows = [r.choice(G[k], m) for k in ps]
                    x = np.concatenate(rows); b, c = (W[x, i] & ~W[x, j]).sum(), (W[x, j] & ~W[x, i]).sum(); a += one(b, c) < .05
                    e = np.array([W[k, i].mean() - W[k, j].mean() for k in rows]); q += (stats.ttest_1samp(e, 0).pvalue < .05) if e.std() > 0 else 0
                acc[f"mcnemar_{kind}"].append(a / (N // len(tasks) // 2)); acc[f"patient_t_{kind}"].append(q / (N // len(tasks) // 2))
    return src, {k: float(np.mean(v)) for k, v in acc.items()}
def soil(_):
    r = np.random.default_rng(987654321)
    s = []
    for t, sd in itertools.product(("tc", "clay", "ph"), (11, 22, 33)):
        z = np.load(P / f"afsis_{t}_{sd}.npz"); E = (z["pred"].astype(float) - z["y"][:, None]) ** 2; G = [np.where(z["group"] == g)[0] for g in np.unique(z["group"])]; G = [g for g in G if len(g) >= 10]; M = np.array([E[g].mean(0) for g in G])
        for i, j in itertools.combinations(range(8), 2):
            d = E[:, i] - E[:, j]; tr = (M[:, i] - M[:, j]).mean(); k = M[:, i].mean() / M[:, j].mean(); a = q = 0; n = 100
            for _ in range(n):
                rows = [r.choice(G[g], 20) for g in r.integers(len(G), size=5)]; a += stats.ttest_1samp(d[np.concatenate(rows)], tr).pvalue < .05; A = np.array([E[v, i].mean() for v in rows]); B = np.array([E[v, j].mean() * k for v in rows]); u, v = stats.ttest_1samp(A - B, 0), stats.ttest_1samp(np.log(A / B), 0); q += (max(u.pvalue, v.pvalue) < .05) and u.statistic * v.statistic > 0
            s.append((a / n, q / n))
    return "afsis", dict(zip(("paired_t_recomputed", "two_scale_recomputed"), np.mean(s, 0).tolist()))
def job(a): return soil(0) if a is None else classes(a)
if __name__ == "__main__":
    J = [("urine", ["urine_diabetes"], 10, 8), ("sers", ["sers532_stroke", "sers633_stroke"], 10, 8), ("tissue", ["tissue_cancer"], 4, 4), None]
    with ProcessPoolExecutor(4) as e: out = dict(e.map(job, J))
    (O / "extension_checks.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
