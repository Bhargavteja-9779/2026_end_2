"""AfSIS (20 per site) and ICRAF-ISRIC (5 per profile) with five different groups and different samples. Writes ../results/distinct_soil.json"""
import itertools, json, pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import stats
P = pathlib.Path(__file__).resolve().parents[1] / "data/predictions"
def one(a):
    t, m, need = a; z = np.load(P / f"{t}.npz"); r = np.random.default_rng(int.from_bytes(t.encode(), "little") % 2**32); E = (z["pred"].astype(float) - z["y"][:, None]) ** 2; G = [np.where(z["group"] == g)[0] for g in np.unique(z["group"])]; G = [g for g in G if len(g) >= need]; M = np.array([E[g].mean(0) for g in G]); pr = np.array(list(itertools.combinations(range(8), 2))); I, J = pr.T; tr = (M[:, I] - M[:, J]).mean(0); k = M[:, I].mean(0) / M[:, J].mean(0); a_ = b_ = 0; n = 1000
    for _ in range(n):
        ix = np.array([r.choice(G[g], m, replace=False) for g in r.choice(len(G), 5, replace=False)]); X = E[ix]; D = (X[:, :, I] - X[:, :, J]).reshape(-1, 28); a_ = a_ + (stats.ttest_1samp(D, tr).pvalue < .05); A, B = X.mean(1)[:, I], X.mean(1)[:, J] * k; u, v = stats.ttest_1samp(A - B, 0), stats.ttest_1samp(np.log(A / B), 0); b_ = b_ + ((np.maximum(u.pvalue, v.pvalue) < .05) & (u.statistic * v.statistic > 0))
    return t.split("_")[0], float((a_ / n).mean()), float((b_ / n).mean())
if __name__ == "__main__":
    T = [(f"afsis_{t}_{s}", 20, 20) for t in ("tc", "clay", "ph") for s in (11, 22, 33)] + [(f"icraf_{t}_{s}", 5, 5) for t in ("clay", "ph", "cec") for s in (11, 22, 33)]
    with ProcessPoolExecutor(4) as e: R = list(e.map(one, T))
    o = {d: dict(paired_t=float(np.mean([r[1] for r in R if r[0] == d])), two_scale=float(np.mean([r[2] for r in R if r[0] == d]))) for d in ("afsis", "icraf")}; (P.parents[2] / "results/distinct_soil.json").write_text(json.dumps(o, indent=1)); print(o)
