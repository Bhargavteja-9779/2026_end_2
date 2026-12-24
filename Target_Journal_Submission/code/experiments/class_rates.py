"""Fifth extension (protocol): false claims about sensitivity and specificity. The groups of one class are the population.
Writes ../results/class_rates.json and class_rates.csv"""
import itertools, json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from scipy import stats
from src import comparison as c
from auc import DATA, NAME, SEEDS
from extension_analysis import needed
from planning_corrected import weights
from simulate import rng_for
K = 20; B = 1000
def one(a):
    data, seed, cls = a; task, m = DATA[data]; z = np.load(ROOT / f"data/predictions/{task}_{seed}.npz"); y = z["y"].astype(int); g = np.unique(z["group"], return_inverse=True)[1]
    size = np.bincount(g); pos = np.bincount(g, y); use = np.flatnonzero((size >= m) & (pos == (size if cls else 0))); names = list(z["models"])
    n, top = len(use), size[use].max(); table = np.full((n, top), -1)
    for i, k in enumerate(use): table[i, :size[k]] = np.flatnonzero(g == k)
    W = (z["pred"].T != z["y"]).astype(float); r = rng_for(task, cls, K, m, "class rates"); rows = []
    def draw(b, k, w=None):
        """b studies of k groups (with replacement), m distinct spectra in each."""
        q = r.choice(n, (b, k), p=w); u = r.random((b, k, top)); u[table[q] < 0] = 2; return np.take_along_axis(table[q], np.argpartition(u, m - 1, axis=2)[..., :m], 2)
    full = np.isin(g, use); means = np.array([[w[t[t >= 0]].mean() for t in table] for w in W]); base = draw(B, K); whole = y == cls; gw = np.unique(g[whole], return_inverse=True)[1]; sw = np.bincount(gw)
    for i, j in itertools.combinations(range(len(names)), 2):
        d = W[i] - W[j]; x = means[i] - means[j]; rho = c.icc(d[full], g[full])[0]; D = 1 + (m - 1) * rho; v = d[base]; w = c.tilt(x); e = d[whole]; ge = np.bincount(gw, e) / sw
        row = dict(source=data, seed=seed, measure="sensitivity" if cls else "specificity", A=names[i], B=names[j], m=m, groups=n, rate_A=1 - means[i].mean(), rate_B=1 - means[j].mean(), rho=rho, deff=D, expected=2 * stats.norm.sf(1.96 / np.sqrt(D)), observed=float((c.sample_t(v - x.mean()) < .05).mean()), patient_centred=float((c.mean_t(v.mean(2) - x.mean()) < .05).mean()),
                   all_spectra=stats.binomtest(int((e > 0).sum()), max(int((e != 0).sum()), 1)).pvalue, all_groups=float(stats.ttest_1samp(ge, 0).pvalue) if ge.any() else 1.)
        if w is not None: s = draw(B, K, w); P, Q = W[i][s], W[j][s]; row |= dict(mcnemar=float((c.mcnemar(P, Q) < .05).mean()), patient_t=float((c.mean_t((P - Q).mean(2)) < .05).mean()))
        s = 1 if x.mean() >= 0 else -1; x = s * x; within = np.array([d[t[t >= 0]].var() for t in table]); w = weights(x, .1)
        if w is not None:
            sd = float(np.sqrt((w * (x - .1) ** 2).sum() + (w * within).sum() / m)); N = needed(.1, sd); q = s * d[draw(1000, N, w)].mean(2); h = r.choice(n, (1000, N), p=w); q2 = s * d[np.take_along_axis(table[h], (r.random((1000, N, m)) * size[use][h][..., None]).astype(int), 2)].mean(2)
            row |= dict(plan=N, detected=float(((c.mean_t(q) < .05) & (q.mean(1) > 0)).mean()), detected_repeated=float(((c.mean_t(q2) < .05) & (q2.mean(1) > 0)).mean()))   # second: spectra drawn with replacement, added after B4 had been missed
        rows.append(row)
    return rows
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as e: d = pd.DataFrame(sum(e.map(one, [(k, s, v) for k in ("oes", "sers532", "sers633", "urine", "tissue") for s in SEEDS for v in (0, 1)]), []))
    d["collection"] = d.source.replace(NAME); d["pair"] = d.A + d.B + d.source; g = np.random.default_rng(0); o = {}
    def ci(x, k): v = x.groupby("pair")[k].mean().dropna().to_numpy(); q = v[g.integers(len(v), size=(2000, len(v)))].mean(1); return [float(v.mean()), *map(float, np.percentile(q, [2.5, 97.5]))]
    for (s, t), x in d.groupby(["collection", "measure"]):
        u, v = x.all_spectra < .05, x.all_groups < .05; o.setdefault(s, {})[t] = dict(m=int(x.m.iloc[0]), groups=int(x.groups.min()), pairs=len(x), without_balance=int(x.mcnemar.isna().sum()), without_plan=int(x.plan.isna().sum()), rate=[float(min(x.rate_A.min(), x.rate_B.min())), float(max(x.rate_A.max(), x.rate_B.max()))], rho_median=float(x.rho.median()), deff_median=float(x.deff.median()),
            **{k: ci(x, k) for k in ("mcnemar", "patient_t", "observed", "expected", "patient_centred")}, deviation=float((x.expected - x.observed).abs().mean()), plan=[int(round(q)) for q in np.percentile(x.plan.dropna(), [25, 50, 75])], detected=float(x.detected.mean()), detected_repeated=float(x.detected_repeated.mean()), mcnemar_by_seed=[float(v) for v in x.groupby("seed").mcnemar.mean()], complete=dict(spectra=float(u.mean()), groups=float(v.mean()), lost=float((u & ~v).sum() / max(u.sum(), 1))))
    C = ("urine", "sers", "tissue", "oes"); M = ("sensitivity", "specificity"); b1 = {f"{k} {q}": o[k][q]["mcnemar"] for k in ("urine", "oes") for q in M}; b2 = float(np.mean([o[k][q]["deviation"] for k in C for q in M])); b3 = {f"{k} {q}": o[k][q]["patient_t"] for k in C for q in M}; b4 = {k: float(np.mean([o[k][q]["detected"] for q in M])) for k in C}
    o["criteria"] = dict(B1=dict(value=b1, met=min(v[0] for v in b1.values()) > .15), B2=dict(value=b2, met=b2 <= .05), B3=dict(value=b3, met=max(v[0] for v in b3.values()) <= .075), B4=dict(value=b4, met=all(.75 <= v <= .9 for v in b4.values())))
    F = ROOT.parent / "results"; d.drop(columns="pair").to_csv(F / "class_rates.csv", index=False); (F / "class_rates.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o, indent=1))
