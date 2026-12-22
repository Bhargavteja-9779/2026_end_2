"""Sensitivity checks (exploratory). Null: centred on the truth of each quantity. Conditions:
 m1, m2, m3   very small groups;  uneven  group sizes drawn from 3..40;  norepl  samples within a group without replacement (m=10)
 abs          absolute instead of squared error (ratio of mean absolute errors);  alpha01  threshold 0.01
 family       PLS-d1 against the 7 other models: probability of at least one false claim, unadjusted and Holm-adjusted"""
import argparse, itertools, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from scipy import stats
from src import comparison as c
from simulate import load, rng_for
TINY = 1e-12
def gt(G): K = G.shape[1]; return c._t_p(G.mean(1), G.var(1, ddof=1) / K, K - 1)
def holm(p): o = np.sort(p, 1); k = p.shape[1]; return (o[:, 0] * k) < .05          # any rejection happens iff the smallest passes
def main():
    p = argparse.ArgumentParser(); p.add_argument("--task", required=True); p.add_argument("--group"); p.add_argument("--B", type=int, default=2000); p.add_argument("--pred", default=str(ROOT / "data/predictions")); p.add_argument("--out", default=str(ROOT / "data/sim")); a = p.parse_args()
    E, gi, size, start, names = load(a.pred, a.task, a.group); G_ = len(size); r = rng_for(a.task, a.group, 0, 1, "sensitivity"); rows = []; pairs = list(itertools.combinations(range(len(names)), 2)); base = names.index("PLS-d1")
    def sizes(cond, shape): return {"m1": 1, "m2": 2, "m3": 3}.get(cond, 10) * np.ones(shape, int) if cond != "uneven" else r.integers(3, 41, shape)
    for cond in ("m1", "m2", "m3", "uneven", "norepl", "abs", "base"):
        L_ = np.abs(E) if cond == "abs" else E ** 2; gm = np.array([np.bincount(gi, e) / size for e in L_]); M = 40 if cond == "uneven" else int(sizes(cond, (1,))[0])
        def pick(g):
            if cond == "norepl": u = np.argsort(r.random(g.shape + (int(size.max()),)) + 1e9 * (np.arange(size.max()) >= size[g][..., None]), -1)[..., :M]
            else: u = (r.random(g.shape + (M,)) * size[g][..., None]).astype(int)
            return start[g][..., None] + u
        gall = np.tile(np.arange(G_), (200 if cond == "norepl" else 1000, 1)); acc = np.zeros(len(names)); 
        for b in np.array_split(gall, 20): w = (np.arange(M) < sizes(cond, b.shape)[..., None]); acc += np.log((L_[:, pick(b)] * w).sum(-1) / w.sum(-1) + TINY).mean((1, 2)) / 20
        for K in (3, 5, 10):
            g = r.integers(G_, size=(a.B, K)); w = np.arange(M) < sizes(cond, g.shape)[..., None]; n = w.sum(-1); V = L_[:, pick(g)] * w; X = V.sum(-1) / n; LX = np.log(X + TINY); N = w.sum((1, 2)); fam = {t: [] for t in ("sample_t", "group_t", "group_logratio")}
            for i, j in pairs:
                t = (gm[i] - gm[j]).mean(); D = (V[i] - V[j] - t) * w; mu = D.sum((1, 2)) / N; var = ((D - mu[:, None, None]) ** 2 * w).sum((1, 2)) / (N - 1); ps = dict(sample_t=c._t_p(mu, var / N, N - 1), group_t=gt(X[i] - X[j] - t), group_logratio=gt(LX[i] - LX[j] - acc[i] + acc[j]))
                for k, v in ps.items(): rows.append(dict(cond=cond, K=K, test=k, pair=f"{names[i]}|{names[j]}", rate=(v < .05).mean(), rate01=(v < .01).mean())); fam[k].append(v) if base in (i, j) else None
                rows.append(dict(cond=cond, K=K, test="group_t_detect", pair=f"{names[i]}|{names[j]}", rate=(gt(X[i] - X[j]) < .05).mean())); rows.append(dict(cond=cond, K=K, test="group_logratio_detect", pair=f"{names[i]}|{names[j]}", rate=(gt(LX[i] - LX[j]) < .05).mean()))
            if cond == "base":
                for k, v in fam.items(): q = np.array(v).T; rows += [dict(cond="family", K=K, test=k, pair="any of 7", rate=(q < .05).any(1).mean()), dict(cond="family_holm", K=K, test=k, pair="any of 7", rate=holm(q).mean())]
    pd.DataFrame(rows).to_csv(pathlib.Path(a.out) / f"sensitivity_{a.task}{'@' + a.group if a.group else ''}.csv.gz", index=False)
if __name__ == "__main__": main()
