"""Post-hoc controls (not in the protocol; prompted by the main results). For the same reference populations:
 iid       n = K*m samples drawn independently (each from its own random group). Same distribution, no clustering, so any
           excess over 5% comes from the shape of the loss distribution, not from grouping. Null: shifted to the truth.
 iid_swap  the same draws with A/B swapped at random per sample: an exact null for Wilcoxon, F and Pitman-Morgan.
 clean_swap  grouped draws, differences centred on the truth, then sign-flipped per group: symmetric null that, unlike null 2,
           does not add correlation when the two models differ.
 logratio  t-test on ln(MSE_A/MSE_B) of each group: symmetric null (labels swapped per group) and detection rate."""
import argparse, itertools, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from src import comparison as c
from simulate import KS, MS, load, rng_for
def main():
    p = argparse.ArgumentParser(); p.add_argument("--task", required=True); p.add_argument("--group"); p.add_argument("--B", type=int, default=2000); p.add_argument("--pred", default=str(ROOT / "data/predictions")); p.add_argument("--out", default=str(ROOT / "data/sim")); a = p.parse_args()
    E, gi, size, start, names = load(a.pred, a.task, a.group); E2 = E ** 2; gm = np.array([np.bincount(gi, e) / size for e in E2]); rows = []; tiny = 1e-12
    r0 = rng_for(a.task, a.group, 0, 0, "logtruth"); LT = {}
    for m in MS:   # expected per-group log MSE with m samples, needed as the truth for the log ratio
        acc = np.zeros((len(names), len(size)))
        for _ in range(20): ix = start[None, :, None] + (r0.random((50, len(size), m)) * size[None, :, None]).astype(int); acc += np.log(E2[:, ix].mean(3) + tiny).mean(1)
        LT[m] = (acc / 20).mean(1)
    for K in KS:
        for m in MS:
            r = rng_for(a.task, a.group, K, m, "controls"); n = K * m; ii = c.draw(start, size, a.B, n, 1, r).reshape(a.B, K, m); ig = c.draw(start, size, a.B, K, m, r); Ri, Lg = E[:, ii], E2[:, ig]; Li = Ri ** 2; Gg = np.log(Lg.mean(3) + tiny); sg = r.choice([-1., 1.], size=(a.B, K)); ss = r.random((a.B, K, m)) < .5
            for i, j in itertools.combinations(range(len(names)), 2):
                t = (gm[i] - gm[j]).mean(); D = Li[i] - Li[j] - t; C = (Lg[i] - Lg[j] - t) * sg[:, :, None]; A, B_ = np.where(ss, Ri[j], Ri[i]), np.where(ss, Ri[i], Ri[j]); q = Gg[i] - Gg[j]; tq = LT[m][i] - LT[m][j]; G = Lg[i] - Lg[j]
                res = {("iid", "sample_t"): c.sample_t(D), ("iid", "sample_signflip"): c.sample_signflip(D, r), ("iid_swap", "sample_t"): c.sample_t(A ** 2 - B_ ** 2), ("iid_swap", "sample_wilcoxon"): c.sample_wilcoxon(A ** 2 - B_ ** 2), ("iid_swap", "f_test"): c.f_test(A ** 2, B_ ** 2), ("iid_swap", "pitman"): c.pitman(A, B_),
                       ("clean_swap", "sample_t"): c.sample_t(C), ("clean_swap", "sample_signflip"): c.sample_signflip(C, r), ("clean_swap", "group_t"): c.group_t(C), ("clean_swap", "group_signflip"): c.group_signflip(C, r), ("logratio_swap", "group_logratio"): c.group_t((q * sg)[:, :, None]), ("logratio_actual", "group_logratio"): c.group_t(q[:, :, None]), ("logratio_shift", "group_logratio"): c.group_t((q - tq)[:, :, None]),
                       ("shift", "group_t"): c.group_t(G - t), ("actual", "group_t"): c.group_t(G), ("shift", "sample_t"): c.sample_t(G - t), ("actual", "sample_t"): c.sample_t(G)}; est = {"logratio_actual": q.mean(1), "actual": G.mean((1, 2))}
                for (sc, tst), v in res.items():
                    x = v < .05; rows.append(dict(A=names[i], B=names[j], K=K, m=m, test=tst, scenario=sc, rate=x.mean(), wrong_sign=(x & (np.sign(est[sc]) != np.sign(t))).mean() if sc in est else np.nan, truths_disagree=float(np.sign(tq) != np.sign(t))))
    pd.DataFrame(rows).to_csv(pathlib.Path(a.out) / f"controls_{a.task}{'@' + a.group if a.group else ''}.csv.gz", index=False)
if __name__ == "__main__": main()
