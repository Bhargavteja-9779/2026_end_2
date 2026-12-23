"""Corrected planning for classes (protocol: "Second extension"). The spread between patients is measured in a population in which the gain exists,
formed by re-weighting patients. Planned studies are then carried out. Writes ../results/planning_corrected.json and .csv"""
import itertools, json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from scipy import stats
from scipy.optimize import brentq
from extension import load
from extension_analysis import needed
from simulate import rng_for
def weights(x, e):
    """Patient probabilities, as even as possible, that give a mean difference of exactly e."""
    if not x.min() < e < x.max(): return None
    def f(l): w = np.exp(l * x - (l * x).max()); return (w * x).sum() / w.sum() - e
    if f(-300) * f(300) > 0: return None
    l = brentq(f, -300, 300); w = np.exp(l * x - (l * x).max()); return w / w.sum()
def one(a):
    t, m, need = a; E, gi, size, start, names = load(ROOT / "data/predictions", t, need); W = (np.abs(E) > .5).astype(float); gm = np.array([np.bincount(gi, e) / size for e in W]); wi = np.array([np.bincount(gi, w) / size for w in W]); r = rng_for(t, None, 0, m, "planning"); o = []
    for i, j in itertools.combinations(range(len(names)), 2):
        d = W[i] - W[j]; x = gm[i] - gm[j]; s = 1 if x.mean() >= 0 else -1; x = s * x; within = np.bincount(gi, d ** 2) / size - x ** 2      # variance of one spectrum about its patient's mean
        for e in (.05, .10, .15, .20):
            w = weights(x, e)
            if w is None: continue
            sd = float(np.sqrt((w * (x - e) ** 2).sum() + (w * within).sum() / m)); K = needed(e, sd)
            if K is None: continue
            row = dict(task=t, pair=f"{names[i]}|{names[j]}", gain=e, sd=sd, K=K, effective=float(1 / (w ** 2).sum() / len(w)), detected=np.nan)
            if e in (.10, .15): g = r.choice(len(x), (1000, K), p=w); q = start[g][..., None] + (r.random((1000, K, m)) * size[g][..., None]).astype(int); D = s * d[q].mean(2); row["detected"] = float(((stats.ttest_1samp(D, 0, axis=1).pvalue < .05) & (D.mean(1) > 0)).mean())
            o.append(row)
    return o
if __name__ == "__main__":
    T = [(f"{n}_{s}", m, k) for n, m, k in (("urine_diabetes", 10, 8), ("sers532_stroke", 10, 8), ("sers633_stroke", 10, 8), ("tissue_cancer", 4, 4)) for s in (11, 22, 33)]
    with ProcessPoolExecutor(4) as e: d = pd.DataFrame(sum(e.map(one, T), []))
    d["source"] = d.task.str.extract("^(urine|sers|tissue)"); d.to_csv(ROOT.parent / "results/planning_corrected.csv", index=False); r = {}
    for (s, g), x in d.groupby(["source", "gain"]): r.setdefault(s, {})[f"{g:g}"] = dict(sd=float(x.sd.median()), K=[int(round(v)) for v in np.percentile(x.K, [25, 50, 75])], pairs=len(x), detected=float(x.detected.mean()), effective_share=float(x.effective.median()))
    v = r["tissue"]["0.1"]["detected"]; r["F4"] = dict(value=v, met=bool(.75 <= v <= .85)); (ROOT.parent / "results/planning_corrected.json").write_text(json.dumps(r, indent=1)); print(json.dumps(r))
