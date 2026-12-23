"""Checks the patient numbers in Table 4 at the detection rate they promise. For every pair of classifiers a population is formed in which
one is more accurate by exactly 10 or 15 points (patients drawn with unequal probabilities, no prediction changed). The planned number of
patients, calculated from the original spread, is then drawn 1000 times and the per-patient t-test applied. ../results/planning_classes.json"""
import itertools, json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from scipy import stats
from scipy.optimize import brentq
from extension_analysis import needed
SP = pd.read_csv(ROOT.parent / "results/between_group_spread.csv").set_index(["data", "target", "seed", "pair"]).sd
def one(a):
    d, t, s = a; z = np.load(ROOT / f"data/predictions/{d}_{t}_{s}.npz"); M = [str(x) for x in z["models"]]; W = z["pred"] != z["y"][:, None]; G = [np.flatnonzero(z["group"] == g) for g in np.unique(z["group"])]; R = np.array([W[g].mean(0) for g in G]); L = np.array([len(g) for g in G]); I = np.full((len(G), L.max()), 0); [I.__setitem__((k, slice(0, len(g))), g) for k, g in enumerate(G)]; r = np.random.default_rng(int(s) + len(d) * 1000); o = []
    for i, j in itertools.combinations(range(8), 2):
        x = R[:, i] - R[:, j]; x = x if x.mean() >= 0 else -x; sg = 1 if (R[:, i] - R[:, j]).mean() >= 0 else -1
        for e in (.10, .15):
            if x.max() <= e: continue
            f = lambda l: (lambda w: (w * x).sum() / w.sum() - e)(np.exp(l * (x - x.max()) if l > 0 else l * (x - x.min())))
            if f(-300) * f(300) > 0: continue
            l = brentq(f, -300, 300); w = np.exp(l * x - max(l * x)); w /= w.sum(); eff = 1 / (w ** 2).sum() / len(G); K = needed(e, SP[(d, t, int(s), f"{M[i]}|{M[j]}")]); k = r.choice(len(G), (1000, K), p=w); q = I[k[..., None], (r.random((1000, K, 10)) * L[k][..., None]).astype(int)]; D = sg * (W[q, i].mean(2) - W[q, j].mean(2)); p = stats.ttest_1samp(D, 0, axis=1); o.append(dict(data=d, seed=s, pair=f"{M[i]}|{M[j]}", gain=e, K=K, effective=eff, detected=float(((p.pvalue < .05) & (D.mean(1) > 0)).mean()), wrong=float(((p.pvalue < .05) & (D.mean(1) < 0)).mean())))
    return o
if __name__ == "__main__":
    T = [(d, t, s) for d, t in (("urine", "diabetes"), ("sers532", "stroke"), ("sers633", "stroke")) for s in (11, 22, 33)]
    with ProcessPoolExecutor(4) as e: D = pd.DataFrame(sum(e.map(one, T), []))
    D["source"] = D.data.str[:4]; r = {f"{s}|{g:.2f}": dict(pairs=len(x), detected=float(x.detected.mean()), low=float(x.detected.quantile(.1)), high=float(x.detected.quantile(.9)), wrong=float(x.wrong.mean()), median_effective_share=float(x.effective.median())) for (s, g), x in D.groupby(["source", "gain"])}; D.to_csv(ROOT.parent / "results/planning_classes.csv", index=False); (ROOT.parent / "results/planning_classes.json").write_text(json.dumps(r, indent=1)); print(json.dumps(r, indent=1))
