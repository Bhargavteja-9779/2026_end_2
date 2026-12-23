"""Independent recomputation of the third extension with pandas/scipy only (no import from src), another random stream and another way of balancing
(the better model's surplus is removed by weighting patients of either sign), and a control: the same test after the patient labels are scrambled.
Writes ../results/dense_maps_check.json"""
import itertools, json, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from scipy import stats
ROOT = pathlib.Path(__file__).resolve().parents[1]; B = 400
def one(seed):
    z = np.load(ROOT / f"data/predictions/oes_neoplasia_{seed}.npz"); L = pd.DataFrame((z["pred"].T != z["y"]).T.astype(int), columns=z["models"]); L["p"], L["c"] = z["group"], z["centre"]; r = np.random.default_rng(777 + seed); out = []; g0 = L.p.to_numpy()
    for A, C in itertools.combinations(list(z["models"]), 2):
        d = (L[A] - L[C]).to_numpy(); row = {}
        for name, g in (("real", g0), ("scrambled", r.permutation(g0))):
            u = np.unique(g); idx = {k: np.flatnonzero(g == k) for k in u}; q = np.array([d[idx[k]].mean() for k in u]); pos, neg = q[q > 0].sum(), -q[q < 0].sum(); w = np.where(q > 0, neg, np.where(q < 0, pos, (pos + neg) / 2)); w = w / w.sum(); assert abs((w * q).sum()) < 1e-12
            hm = hp = 0
            for _ in range(B):
                s = r.choice(u, 20, p=w); v = [d[r.permutation(idx[k])[:50]] for k in s]; a = sum(int((x > 0).sum()) for x in v); b = sum(int((x < 0).sum()) for x in v); hm += stats.binomtest(a, a + b).pvalue < .05 if a + b else 0; hp += stats.ttest_1samp([x.mean() for x in v], 0).pvalue < .05
            row |= {f"mcnemar_{name}": hm / B, f"patient_{name}": hp / B}
        cell = L.assign(d=d).groupby(["p", "c"]).d.mean().unstack(); cell = cell - cell.to_numpy().mean(); hits = 0   # shifted, not tilted
        for _ in range(B): s = r.choice(len(cell), 20); hits += stats.ttest_1samp(cell.to_numpy()[s].ravel(), 0).pvalue < .05
        row["centres_as_patients_shifted"] = hits / B; out.append(row)
    return out
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as e: d = pd.DataFrame(sum(e.map(one, (11, 22, 33)), []))
    r = {k: float(d[k].mean()) for k in d}; (ROOT.parent / "results/dense_maps_check.json").write_text(json.dumps(r, indent=1)); print(json.dumps(r, indent=1))
