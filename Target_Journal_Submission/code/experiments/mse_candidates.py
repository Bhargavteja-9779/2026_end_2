"""Choice of the two-scale rule: seven candidates on tasks of the first study (seeds 11 and 22), before the extension data were used.
python experiments/mse_candidates.py --sim data/sim --results ../results"""
import argparse, itertools, pathlib, sys, zlib
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from scipy import stats
from simulate import load
from src import comparison as c
def johnson(d):
    K=d.shape[1]; m=d.mean(1); s2=d.var(1,ddof=1); mu3=((d-m[:,None])**3).sum(1)*K/((K-1)*max(K-2,1)); t=(m+mu3/(6*s2*K)+mu3*m**2/(3*s2**2+1e-300))/np.sqrt(s2/K); return 2*stats.t.sf(abs(t),K-1)
def tests(a,b):
    K=a.shape[1]; d=a-b; A,B=a.mean(1),b.mean(1); th=np.log(A/B); q=np.log(a/b)
    lo=np.log((A[:,None]*K-a)/(B[:,None]*K-b)); pj=c._t_p(th,(K-1)/K*((lo-lo.mean(1,keepdims=True))**2).sum(1),K-1)
    l=a/A[:,None]-b/B[:,None]; r=dict(group=c._t_p(d.mean(1),d.var(1,ddof=1)/K,K-1),jack=pj,delta=c._t_p(th,l.var(1,ddof=1)/K,K-1),ratio=c._t_p(q.mean(1),q.var(1,ddof=1)/K,K-1),johnson=johnson(d))
    r["both"]=np.where(np.sign(d.mean(1))==np.sign(q.mean(1)),np.maximum(r["group"],r["ratio"]),1.); r["both_jack"]=np.where(np.sign(th)==np.sign(q.mean(1)),np.maximum(pj,r["ratio"]),1.); return r
def one(pred, task):
    E, gi, size, start, names = load(pred, task); E2 = E ** 2; gm = np.array([np.bincount(gi, e) / size for e in E2]).mean(1); rows = []
    for K in (3, 5, 10, 20):
        rng = np.random.default_rng(zlib.crc32(f"{task}{K}dev".encode())); L = E2[:, c.draw(start, size, 2000, K, 20, rng)].mean(3)
        for i, j in itertools.combinations(range(len(names)), 2):
            for sc, k in (("equal_mse", gm[i] / gm[j]), ("actual", 1.)): rows += [(task, K, t, sc, (p < .05).mean()) for t, p in tests(L[i], L[j] * k).items()]
    return pd.DataFrame(rows, columns="task K test scenario rate".split())
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--pred", default=str(ROOT / "data/predictions")); p.add_argument("--results", type=pathlib.Path, default=ROOT.parent / "results"); a = p.parse_args()
    from concurrent.futures import ProcessPoolExecutor
    ts = [f"{t}_{s}" for s in (11, 22) for t in ("mir_oc", "mir_clay", "mir_ph", "vis_tc", "milk_fat", "milk_protein")]
    with ProcessPoolExecutor(3) as ex: d = pd.concat(ex.map(one, [a.pred] * len(ts), ts))
    d.groupby(["scenario", "K", "test"], as_index=False).rate.mean().to_csv(a.results / "mse_candidates.csv", index=False); print(d.groupby(["scenario", "K", "test"]).rate.mean().unstack().round(3))
