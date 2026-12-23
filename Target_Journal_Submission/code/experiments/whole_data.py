"""No simulation: every pair of models on the complete test data of each collection. How many differences does each test call significant, over all spectra and
over groups? -> ../results/whole_data.json, whole_data.csv"""
import itertools, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from scipy import stats
from extension import load
from replication import CLS, REG, S
o = []
for src, ts in {**CLS, **REG}.items():
    for t, s in itertools.product(ts, S):
        E, gi, size, start, names = load(ROOT / "data/predictions", f"{t}_{s}", 1); cl = src in CLS; L = (np.abs(E) > .5).astype(float) if cl else E ** 2; gm = np.array([np.bincount(gi, e) / size for e in L])
        for i, j in itertools.combinations(range(len(names)), 2):
            d = L[i] - L[j]; u = stats.binomtest(int((d > 0).sum()), int((d != 0).sum())).pvalue if cl and (d != 0).any() else 1. if cl else stats.ttest_1samp(d, 0).pvalue; x = gm[i] - gm[j]; g = stats.ttest_1samp(x, 0).pvalue if x.std() > 0 else 1.
            o.append(dict(source=src, task=f"{t}_{s}", A=names[i], B=names[j], groups=len(size), spectra=len(gi), p_usual=u, p_group=g))
d = pd.DataFrame(o); d.to_csv(ROOT.parent / "results/whole_data.csv", index=False); d["u"], d["g"] = d.p_usual < .05, d.p_group < .05
r = {s: dict(pairs=len(x), usual=float(x.u.mean()), group=float(x.g.mean()), lost=float((x.u & ~x.g).sum() / max(x.u.sum(), 1)), groups=int(x.groups.max()), spectra=int(x.spectra.max())) for s, x in d.groupby("source")}
(ROOT.parent / "results/whole_data.json").write_text(json.dumps(r, indent=1)); [print(k, v) for k, v in r.items()]
