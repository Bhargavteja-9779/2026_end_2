"""Does the 60-component ceiling hold PLS back? Test RMSEP of PLS along its component path, seed 11 (exploratory)."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd
from src import models as M
C = [30, 40, 50, 60, 80, 100, 120]; rows = []
for data, target in (("mir", "oc"), ("mir", "clay"), ("mir", "ph"), ("vis", "tc")):
    z = np.load(ROOT / f"data/processed/{data}.npz"); y = z[f"y_{target}"]; ok = np.isfinite(y); X, y, g = z["X"][ok], y[ok], z["group"][ok]; p = np.load(ROOT / f"data/predictions/{data}_{target}_11.npz")
    rng = np.random.default_rng(11); u, n = np.unique(g, return_counts=True); u = rng.permutation(u); tr = np.isin(g, u[: len(u) // 2]); te = np.where(~tr & np.isin(g, np.unique(g)[n >= 20]))[0]; tr = np.where(tr)[0]; tr = np.sort(rng.choice(tr, min(6000, len(tr)), replace=False)); assert (p["y"] == y[te]).all()
    for prep in ("raw", "d1"):
        P = M.PLS(prep, max(C)).fit(X[tr], y[tr]).path(X[te], C); rows += [dict(data=data, target=target, prep=prep, components=a, rmsep=float(np.sqrt(((P[a] - y[te]) ** 2).mean()))) for a in C]
d = pd.DataFrame(rows); d["relative_to_60"] = d.rmsep / d.groupby(["data", "target", "prep"]).rmsep.transform(lambda s: s.iloc[C.index(60)]); d.to_csv(ROOT.parent / "results/tables/pls_components.csv", index=False)
print(d.pivot_table(index=["data", "target", "prep"], columns="components", values="relative_to_60").round(3).to_string())
