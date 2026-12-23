"""Virtual studies for the extension (protocol: "Extension study"). python experiments/extension.py reg|cls --task afsis_tc_11
Scenarios with no true difference in the stated sense:
 shift        each test centred on its own true value                     (regression; mean tests in classification)
 equal_mse    errors of B rescaled so that both models have the same MSE   (regression)
 equal_ratio  errors of B rescaled so that the typical ratio is one        (regression)
 balanced     groups drawn with unequal probability so that both models have the same mean error; predictions untouched
 iid_*        the same with every sample from its own random group: no grouping
 actual       the real difference: detection, and claims in the wrong direction"""
import argparse, itertools, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from src import comparison as c
from simulate import rng_for
TINY = 1e-12

def load(pred, task, need, group=None):
    z = np.load(pathlib.Path(pred) / f"{task}.npz"); g = z[group or "group"]; _, gi, n = np.unique(g, return_inverse=True, return_counts=True); o = np.where((n >= need)[gi])[0]; o = o[np.argsort(gi[o], kind="stable")]
    _, gi, size = np.unique(gi[o], return_inverse=True, return_counts=True); return z["pred"][o].astype(float).T - z["y"][o], gi, size, np.r_[0, np.cumsum(size)[:-1]], list(z["models"])

def pick(start, size, B, K, m, r, p=None):
    g = r.integers(len(size), size=(B, K)) if p is None else r.choice(len(size), size=(B, K), p=p); return start[g][:, :, None] + (r.random((B, K, m)) * size[g][:, :, None]).astype(int)

def reg(a):
    KS, MS, need = ((3, 5, 10, 20), (5,), 5) if a.task.startswith("icraf") else ((3, 5, 10, 20), (5, 20), 10); E, gi, size, start, names = load(a.pred, a.task, need, a.group); L_ = E ** 2; gm = np.array([np.bincount(gi, e) / size for e in L_]); mu = gm.mean(1); rows, comp = [], []; r0 = rng_for(a.task, a.group, 0, 0, "ext-truth"); LT = {}
    for m in MS: LT[m] = np.mean([np.log(L_[:, start[None, :, None] + (r0.random((50, len(size), m)) * size[None, :, None]).astype(int)].mean(3) + TINY).mean(1) for _ in range(20)], 0).mean(1)
    pairs = list(itertools.combinations(range(len(names)), 2))
    for i, j in pairs: ic, sb, sw = c.icc(L_[i] - L_[j], gi); comp.append(dict(A=names[i], B=names[j], mse_A=mu[i], mse_B=mu[j], icc=ic, groups=len(size), n=len(gi)))
    for K in KS:
        for m in MS:
            r = rng_for(a.task, a.group, K, m, "extension"); L = L_[:, pick(start, size, a.B, K, m, r)]; I = L_[:, pick(start, size, a.B, K * m, 1, r).reshape(a.B, K, m)]; X = L.mean(3)
            for i, j in pairs:
                t = mu[i] - mu[j]; tq = LT[m][i] - LT[m][j]; w = c.tilt(gm[i] - gm[j])
                def allt(LA, LB): MA, MB = LA.mean(2), LB.mean(2); return dict(sample_t=c.sample_t(LA - LB), group_t=c.mean_t(MA - MB), ratio_t=c.mean_t(np.log((MA + TINY) / (MB + TINY))), two_scale=c.two_scale(MA, MB)), np.sign(MA.mean(1) - MB.mean(1))
                res = {("shift", "sample_t"): c.sample_t(L[i] - L[j] - t), ("shift", "group_t"): c.mean_t(X[i] - X[j] - t), ("shift", "ratio_t"): c.mean_t(np.log((X[i] + TINY) / (X[j] + TINY)) - tq), ("iid_shift", "sample_t"): c.sample_t(I[i] - I[j] - t)}
                for sc, k in (("equal_mse", mu[i] / mu[j]), ("equal_ratio", np.exp(tq))): res.update({(sc, n): v for n, v in allt(L[i], L[j] * k)[0].items()})
                if w is not None: Lb = L_[np.ix_([i, j], range(len(gi)))][:, pick(start, size, a.B, K, m, r, w)]; res.update({("balanced", n): v for n, v in allt(Lb[0], Lb[1])[0].items()})
                act, sg = allt(L[i], L[j]); res.update({("actual", n): v for n, v in act.items()})
                rows += [dict(A=names[i], B=names[j], K=K, m=m, scenario=s, test=n, rate=(v < .05).mean(), wrong_sign=((v < .05) & (sg != np.sign(t))).mean() if s == "actual" else np.nan) for (s, n), v in res.items()]
    return pd.DataFrame(rows), pd.DataFrame(comp)

def cls(a):
    MS, need = ((4,), 4) if a.task.startswith("tissue") else ((5, 10, 20), 8); E, gi, size, start, names = load(a.pred, a.task, need, a.group); W_ = (np.abs(E) > .5).astype(float); gm = np.array([np.bincount(gi, e) / size for e in W_]); mu = gm.mean(1); rows, comp = [], []; pairs = list(itertools.combinations(range(len(names)), 2))
    for i, j in pairs: w = c.tilt(gm[i] - gm[j]); comp.append(dict(A=names[i], B=names[j], err_A=mu[i], err_B=mu[j], icc=c.icc(W_[i] - W_[j], gi)[0], groups=len(size), n=len(gi), effective_groups=np.nan if w is None else 1 / (w ** 2).sum()))
    def allt(A, B): d = (A - B).mean(2); return dict(mcnemar=c.mcnemar(A, B), sample_t=c.sample_t(A - B), mcnemar_clustered=c.mcnemar_clustered(A, B), group_t=c.mean_t(d), mcnemar_vote=c.mcnemar_vote(A, B))
    for K in (5, 10, 20, 30, 50):
        for m in MS:
            r = rng_for(a.task, a.group, K, m, "extension"); W = W_[:, pick(start, size, a.B, K, m, r)]
            for i, j in pairs:
                t = mu[i] - mu[j]; w = c.tilt(gm[i] - gm[j]); res = {("shift", "sample_t"): c.sample_t(W[i] - W[j] - t), ("shift", "group_t"): c.mean_t((W[i] - W[j]).mean(2) - t)}
                if w is not None:
                    Wb = W_[[i, j]][:, pick(start, size, a.B, K, m, r, w)]; res.update({("balanced", n): v for n, v in allt(*Wb).items()})
                    Wi = W_[[i, j]][:, pick(start, size, a.B, K * m, 1, r, w).reshape(a.B, K, m)]; res.update({("iid_balanced", "mcnemar"): c.mcnemar(*Wi), ("iid_balanced", "sample_t"): c.sample_t(Wi[0] - Wi[1])})
                sg = np.sign((W[i] - W[j]).mean((1, 2))); res.update({("actual", n): v for n, v in allt(W[i], W[j]).items()})
                rows += [dict(A=names[i], B=names[j], K=K, m=m, scenario=s, test=n, rate=(v < .05).mean(), wrong_sign=((v < .05) & (sg != np.sign(t))).mean() if s == "actual" else np.nan) for (s, n), v in res.items()]
    return pd.DataFrame(rows), pd.DataFrame(comp)
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("kind", choices=["reg", "cls"]); p.add_argument("--task", required=True); p.add_argument("--group"); p.add_argument("--B", type=int, default=2000); p.add_argument("--pred", default=str(ROOT / "data/predictions")); p.add_argument("--out", default=str(ROOT / "data/sim")); a = p.parse_args()
    pathlib.Path(a.out).mkdir(parents=True, exist_ok=True); tag = a.task + (f"@{a.group}" if a.group else ""); d, k = (reg if a.kind == "reg" else cls)(a); d.to_csv(pathlib.Path(a.out) / f"extension_{tag}.csv.gz", index=False); k.to_csv(pathlib.Path(a.out) / f"extcomp_{tag}.csv", index=False)
