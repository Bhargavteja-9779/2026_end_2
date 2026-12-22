"""Virtual comparison studies against a known truth.
python experiments/simulate.py moments|studies --task mir_oc_11 [--group cow] [--B 2000] ; see run_all.py for the full sequence."""
import argparse, itertools, json, pathlib, sys, zlib
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from src import comparison as c
KS, MS = (2, 3, 4, 5, 8, 10, 15, 20, 30), (5, 10, 20)

def load(pred, task, group=None):
    z = np.load(pathlib.Path(pred) / f"{task}.npz"); g = z[group or "group"]; u, gi, n = np.unique(g, return_inverse=True, return_counts=True)
    keep = (n >= 10)[gi]; o = np.where(keep)[0]; o = o[np.argsort(gi[o], kind="stable")]; _, gi, size = np.unique(gi[o], return_inverse=True, return_counts=True)
    E = (z["pred"][o].astype(float) - z["y"][o][:, None]).T; return E, gi, size, np.r_[0, np.cumsum(size)[:-1]], list(z["models"])

def rng_for(task, group, K, m, what): return np.random.default_rng(zlib.crc32(f"{task}|{group}|{K}|{m}|{what}".encode()))

def moments(a):
    E, gi, size, start, names = load(a.pred, a.task, a.group); E2 = E ** 2; rows, comp = [], []
    gm = np.array([np.bincount(gi, e) / size for e in E2])
    for i, j in itertools.combinations(range(len(names)), 2):
        d = E2[i] - E2[j]; r, sb, sw = c.icc(d, gi); G = gm[i] - gm[j]; t = G.mean()
        comp.append(dict(A=names[i], B=names[j], delta=t, delta_sample_weighted=d.mean(), mse_A=gm[i].mean(), mse_B=gm[j].mean(), icc=r, var_between=sb, var_within=sw, reversal=float((np.sign(G) != np.sign(t)).mean()), groups=len(size), n=len(d)))
    for K in KS:
        for m in MS:
            ix = c.draw(start, size, a.B, K, m, rng_for(a.task, a.group, K, m, "moments")); L = E2[:, ix]
            for i, j in itertools.combinations(range(len(names)), 2):
                m1, m2 = c.log_ratio_moments(L[i] - L[j]); rows.append(dict(A=names[i], B=names[j], K=K, m=m, m1=m1, m2=m2))
    return pd.DataFrame(rows), pd.DataFrame(comp)

def studies(a):
    E, gi, size, start, names = load(a.pred, a.task, a.group); E2 = E ** 2; pri = json.loads(pathlib.Path(a.priors).read_text())[a.task + (f"@{a.group}" if a.group else "")]
    gm = np.array([np.bincount(gi, e) / size for e in E2]); out = []
    for K in KS:
        for m in MS:
            r = rng_for(a.task, a.group, K, m, "studies"); ix = c.draw(start, size, a.B, K, m, r); R = E[:, ix]; L = R ** 2; sw = r.random((a.B, K)) < .5; p = {k: v[f"{K}_{m}"] for k, v in pri.items()}
            for i, j in itertools.combinations(range(len(names)), 2):
                LA, LB = L[i], L[j]; D = LA - LB; t = (gm[i] - gm[j]).mean(); wrong = np.sign(D.mean((1, 2))) != np.sign(t)
                def mean_tests(D):
                    q = dict(sample_t=c.sample_t(D), sample_signflip=c.sample_signflip(D, r), sample_bootstrap=c.sample_bootstrap(D, r), group_t=c.group_t(D), group_signflip=c.group_signflip(D, r), group_bootstrap=c.group_bootstrap(D, r))
                    for k, v in p.items(): q[f"moderated_{k}"] = c.moderated_t(D, v); q[f"fixedratio_{k}"] = c.moderated_t(D, dict(v, d0=2e3))
                    return q
                s = sw[:, :, None]; SA, SB = np.where(s, LB, LA), np.where(s, LA, LB); RA, RB = np.where(s, R[j], R[i]), np.where(s, R[i], R[j])
                for null, q in (("shift", mean_tests(D - t)), ("swap", dict(mean_tests(SA - SB), sample_wilcoxon=c.sample_wilcoxon(SA - SB), f_test=c.f_test(SA, SB), pitman=c.pitman(RA, RB))), ("actual", dict(mean_tests(D), sample_wilcoxon=c.sample_wilcoxon(D), f_test=c.f_test(LA, LB), pitman=c.pitman(R[i], R[j])))):
                    for k, v in q.items():
                        x = v < .05; row = dict(A=names[i], B=names[j], K=K, m=m, test=k, scenario=null, rate=x.mean())
                        if null == "actual": row["wrong_sign"] = (x & wrong).mean()
                        out.append(row)
    return pd.DataFrame(out)

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("stage", choices=["moments", "studies"]); p.add_argument("--task", required=True); p.add_argument("--group"); p.add_argument("--B", type=int, default=2000)
    p.add_argument("--pred", default=str(ROOT / "data/predictions")); p.add_argument("--out", default=str(ROOT / "data/sim")); p.add_argument("--priors", default=str(ROOT / "data/sim/priors.json")); p.add_argument("--profile", action="store_true"); a = p.parse_args()
    if a.profile: KS, MS = (3, 30), (5, 20)
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True); tag = a.task + (f"@{a.group}" if a.group else "")
    if a.stage == "moments": m, k = moments(a); m.to_csv(out / f"moments_{tag}.csv", index=False); k.to_csv(out / f"components_{tag}.csv", index=False)
    else: studies(a).to_csv(out / f"studies_{tag}.csv.gz", index=False)
