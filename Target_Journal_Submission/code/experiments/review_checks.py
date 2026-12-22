"""Experiments prompted by the internal review rounds (exploratory). K = 3, 5, 10, 20; m = 20.
 equal_mse   errors of model B rescaled so that both models have exactly the same mean squared error over groups. No label
             swapping is needed, so every test can be judged. Shows how often the log-ratio test reacts when only the
             typical ratio, not the mean, differs.
 distinct    groups drawn without replacement (null: centred on the truth)
 uneven_cr   group sizes 3..40, pooled mean difference with cluster-robust (CR1) standard error and K-1 df, and with a random-
             intercept mixed model fitted by the method of moments
 wrong_level samples drawn by cow but analysed as if the date were the group, and the reverse (milk only)
 ranking     share of model pairs whose true order is the same in all three training seeds"""
import argparse, itertools, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from src import comparison as c
from simulate import load, rng_for
TINY = 1e-12
def gt(G): K = G.shape[1]; return c._t_p(G.mean(1), G.var(1, ddof=1) / K, K - 1)
def main():
    p = argparse.ArgumentParser(); p.add_argument("--task", required=True); p.add_argument("--group"); p.add_argument("--B", type=int, default=2000); p.add_argument("--pred", default=str(ROOT / "data/predictions")); p.add_argument("--out", default=str(ROOT / "data/sim")); a = p.parse_args()
    E, gi, size, start, names = load(a.pred, a.task, a.group); G_ = len(size); r = rng_for(a.task, a.group, 0, 2, "review"); L_ = E ** 2; gm = np.array([np.bincount(gi, e) / size for e in L_]); mse = gm.mean(1); rows = []; m = 20; lt = np.zeros(len(names)); lu = np.zeros(len(names)); g0 = np.tile(np.arange(G_), (50, 1))
    for _ in range(20):
        ix = start[g0][..., None] + (r.random(g0.shape + (m,)) * size[g0][..., None]).astype(int); lt += np.log(L_[:, ix].mean(-1) + TINY).mean((1, 2)) / 20
    raw = np.load(pathlib.Path(a.pred) / f"{a.task}.npz"); other = None
    if "cow" in raw:                                     # the other grouping variable, in the order used by load()
        main_, alt = (raw["cow"], raw["group"]) if a.group == "cow" else (raw["group"], raw["cow"]); err = (raw["pred"] - raw["y"][:, None]).T; u, n = np.unique(main_, return_counts=True); keep = np.isin(main_, u[n >= (10 if a.group == "cow" else 1)]); o = np.argsort(main_[keep], kind="stable"); cand = err[:, keep][:, o]
        if cand.shape == E.shape and np.allclose(cand, E): other = np.unique(alt[keep][o], return_inverse=True)[1]
        else: print("order mismatch: wrong_level skipped", a.task, a.group)
    for K in (3, 5, 10, 20):
        g = r.integers(G_, size=(a.B, K)); ig = start[g][..., None] + (r.random(g.shape + (m,)) * size[g][..., None]).astype(int); X = L_[:, ig]; R_ = E[:, ig]
        if K <= G_: gd = np.argsort(r.random((a.B, G_)), 1)[:, :K]; Xd = L_[:, start[gd][..., None] + (r.random(gd.shape + (m,)) * size[gd][..., None]).astype(int)]
        n = r.integers(3, 41, g.shape); w = np.arange(40) < n[..., None]; Xu = L_[:, start[g][..., None] + (r.random(g.shape + (40,)) * size[g][..., None]).astype(int)] * w; N = n.sum(1)
        for i, j in itertools.combinations(range(len(names)), 2):
            f = mse[i] / mse[j]; t = mse[i] - mse[j]; D = X[i] - f * X[j]; q = np.log((X[i].mean(2) + TINY) / (f * X[j].mean(2) + TINY)); s = np.sqrt(f)
            res = {("equal_mse", "sample_t"): c.sample_t(D), ("equal_mse", "sample_wilcoxon"): c.sample_wilcoxon(D), ("equal_mse", "f_test"): c.f_test(X[i], f * X[j]), ("equal_mse", "pitman"): c.pitman(R_[i], s * R_[j]), ("equal_mse", "abs_t"): c.sample_t(np.abs(R_[i]) - s * np.abs(R_[j])), ("equal_mse", "group_t"): c.group_t(D), ("equal_mse", "group_logratio"): gt(q)}
            if K <= G_: res |= {("distinct", "sample_t"): c.sample_t(Xd[i] - Xd[j] - t), ("distinct", "group_t"): c.group_t(Xd[i] - Xd[j] - t), ("distinct", "group_logratio"): gt(np.log((Xd[i].mean(2) + TINY) / (Xd[j].mean(2) + TINY)) - lt[i] + lt[j])}
            d = (Xu[i] - Xu[j] - t * w); gs = d.sum(2); mu = gs.sum(1) / N; res[("uneven_cr", "cluster_robust")] = c._t_p(mu, K / (K - 1) * ((gs - n * mu[:, None]) ** 2).sum(1) / N ** 2, K - 1)
            gb = gs / n; msw = ((d - gb[..., None] * w) ** 2).sum((1, 2)) / (N - K); msb = (n * (gb - mu[:, None]) ** 2).sum(1) / (K - 1); vb = np.maximum((msb - msw) / ((N - (n ** 2).sum(1) / N) / (K - 1)), 0); wt = 1 / (vb[:, None] + msw[:, None] / n); mm = (wt * gb).sum(1) / wt.sum(1); res[("uneven_cr", "mixed_model")] = c._t_p(mm, 1 / wt.sum(1), K - 1); res[("uneven_cr", "group_t")] = gt(gb)
            if other is not None:
                lab = other[ig].reshape(a.B, -1); nb = lab.max() + 1; off = lab + nb * np.arange(a.B)[:, None]; cnt = np.bincount(off.ravel(), minlength=a.B * nb).reshape(a.B, nb); A_, B_ = [np.bincount(off.ravel(), X[k].reshape(a.B, -1).ravel(), a.B * nb).reshape(a.B, nb) for k in (i, j)]; h = cnt > 0; kk = h.sum(1)
                with np.errstate(all="ignore"): z = np.where(h, np.log((A_ / cnt + TINY) / (B_ / cnt + TINY)), 0)
                # sign swapped by true group is impossible on the wrong level, so centre on the mean over many studies
                zb = z.sum(1) / kk; z0 = zb - zb.mean(); v = (np.where(h, z - zb[:, None], 0) ** 2).sum(1) / np.maximum(kk - 1, 1); res[("wrong_level", "group_logratio")] = np.where(kk > 1, c._t_p(z0, v / kk, np.maximum(kk - 1, 1)), 1)
                ql = np.log((X[i].mean(2) + TINY) / (X[j].mean(2) + TINY)); ql = ql - lt[i] + lt[j]; res[("right_level", "group_logratio")] = gt(ql)
            rows += [dict(cond=cd, test=ts, K=K, pair=f"{names[i]}|{names[j]}", rate=float((v < .05).mean())) for (cd, ts), v in res.items()]
    pd.DataFrame(rows).to_csv(pathlib.Path(a.out) / f"review_{a.task}{'@' + a.group if a.group else ''}.csv.gz", index=False)
if __name__ == "__main__": main()
