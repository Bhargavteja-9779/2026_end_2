"""Does one number, the design effect 1 + (m - 1) * rho, tell when spectra may be counted? Exploratory. For every pair of models: rho from all data; then studies of
K distinct groups with m distinct spectra each; paired t-test over spectra, centred on the true difference. ../results/design_effect.csv and .json"""
import itertools, json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from scipy import stats
from src import comparison as c
from extension import load
from replication import CLS, REG, S
from simulate import rng_for
def one(a):
    src, task = a; cl = src in CLS; out = []; K = 20 if cl else 5
    for m in {"tissue": (2, 4), "urine": (2, 4, 8), "sers": (4, 10, 20), "icraf": (2, 5)}.get(src, (5, 10, 20)):
        E, gi, size, start, names = load(ROOT / "data/predictions", task, m); L = (np.abs(E) > .5).astype(float) if cl else E ** 2; gm = np.array([np.bincount(gi, e) / size for e in L]); r = rng_for(task, None, K, m, "deff"); B = 500; n = len(size)
        if n < 2 * K: continue
        ix = np.empty((B, K, m), int)
        for b in range(B):
            for q, k in enumerate(r.choice(n, K, replace=False)): ix[b, q] = start[k] + r.choice(size[k], m, replace=False)
        W = L[:, ix]
        for i, j in itertools.combinations(range(len(names)), 2):
            rho = c.icc(L[i] - L[j], gi)[0]; out.append(dict(source=src, task=task, A=names[i], B=names[j], K=K, m=m, rho=rho, deff=1 + (m - 1) * max(rho, 0), rate=float((c.sample_t(W[i] - W[j] - (gm[i] - gm[j]).mean()) < .05).mean())))
    return out
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as e: d = pd.DataFrame(sum(e.map(one, [(s, f"{t}_{k}") for s, ts in {**CLS, **REG}.items() for t in ts for k in S]), []))
    d["theory"] = 2 * stats.norm.sf(1.96 / np.sqrt(d.deff)); d.to_csv(ROOT.parent / "results/design_effect.csv", index=False); f = lambda x: dict(n=len(x), spearman=float(stats.spearmanr(x.deff, x.rate)[0]), mean_theory=float(x.theory.mean()), mean_rate=float(x.rate.mean()), mean_abs_difference=float((x.theory - x.rate).abs().mean()))
    r = dict(all=f(d), classes=f(d[d.source.isin(CLS)]), concentrations=f(d[d.source.isin(REG)]), by_source={s: f(x) for s, x in d.groupby("source")}); b = pd.cut(d.deff, [0, 1.1, 1.25, 1.5, 2, 3, 5, 100]); r["bins"] = {str(k): dict(n=len(x), rate=float(x.rate.mean()), p10=float(x.rate.quantile(.1)), p90=float(x.rate.quantile(.9))) for k, x in d.groupby(b, observed=True)}
    (ROOT.parent / "results/design_effect.json").write_text(json.dumps(r, indent=1)); print(json.dumps(r)); print(d.groupby(["source", "m"])[["deff", "theory", "rate"]].mean().round(3))
