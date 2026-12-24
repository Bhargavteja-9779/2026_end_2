"""Exploratory: is the correlation within groups visible in the spectra? At every wavenumber, the share of the variance of the SNV-corrected spectra that lies between
groups (one-way analysis of variance; for classes after subtracting the class means), compared with the correlation of the loss differences.
Writes ../results/spectral_correlation.json and spectral_correlation_bands.csv"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from scipy import stats
from scipy.signal import find_peaks
CL = dict(urine="diabetes", sers532="stroke", sers633="stroke", tissue="cancer", oes="neoplasia"); SRC = ("mir", "vis", "milk", "afsis", "icraf", *CL)
def icc_columns(X, g):
    gi = np.unique(g, return_inverse=True)[1]; n = np.bincount(gi); G, N = len(n), len(gi); o = np.argsort(gi, kind="stable"); m = np.add.reduceat(X[o], np.r_[0, np.cumsum(n)[:-1]]) / n[:, None]
    msb = (n[:, None] * (m - X.mean(0)) ** 2).sum(0) / (G - 1); msw = ((X - m[gi]) ** 2).sum(0) / (N - G); sb = np.maximum((msb - msw) / ((N - (n ** 2).sum() / N) / (G - 1)), 0); return sb, msw
if __name__ == "__main__":
    R = ROOT.parent / "results"; E = pd.read_csv(R / "extension_components.csv"); E["key"] = np.where(E.source == "sers", E.data, E.source) if "data" in E else E.source; I = {**{k: x.icc.to_numpy() for k, x in E.groupby("key")}, "oes": pd.read_csv(R / "dense_maps.csv").rho.to_numpy()}; out, rows = {}, []
    for s in SRC:
        z = np.load(ROOT / f"data/processed/{s}.npz"); X, g, ax = z["X"].astype("float64"), z["group"], z["axis"]; u, c = np.unique(g, return_counts=True); k = np.isin(g, u[c >= 2]); X, g = X[k], g[k]
        if len(X) > 20000: r = np.random.default_rng(20261224); k = np.isin(g, r.permutation(np.unique(g))[: int(len(np.unique(g)) * 20000 / len(X))]); X, g = X[k], g[k]   # whole groups
        X = (X - X.mean(1, keepdims=True)) / X.std(1, keepdims=True); mean = X.mean(0)
        if s in CL:
            y = z[f"y_{CL[s]}"]; y = y[np.isin(z["group"], u[c >= 2])]
            for v in np.unique(y): X[y == v] -= X[y == v].mean(0)
        sb, sw = icc_columns(X, g); rho = sb / (sb + sw); pk = find_peaks(mean, prominence=.15 * np.ptp(mean) if s in CL else .1 * np.ptp(mean))[0]; q = float(sb.sum() / (sb + sw).sum())
        out[s] = dict(spectra=len(X), groups=len(np.unique(g)), median=float(np.median(rho)), quartiles=np.percentile(rho, [25, 75]).tolist(), overall=q, loss=float(np.median(I[s])), pairs=len(I[s]), pairs_above=int((I[s] > q).sum()), bands={f"{ax[i]:.0f}": float(rho[i]) for i in pk}); rows += [dict(source=s, wavenumber=a, icc=b, mean_spectrum=m) for a, b, m in zip(ax, rho, mean)]
    a, b = np.array([[v["overall"], v["loss"]] for v in out.values()]).T; out["comparison"] = dict(n=len(a), spearman=float(stats.spearmanr(a, b)[0]), p=float(stats.spearmanr(a, b)[1]), loss_below_spectral=int((b < a).sum()), pairs=sum(v["pairs"] for v in out.values()), pairs_above=sum(v["pairs_above"] for v in out.values()), ratio=[float((b / a).min()), float((b / a).max())])
    pd.DataFrame(rows).to_csv(R / "spectral_correlation_bands.csv", index=False, float_format="%.5g"); (R / "spectral_correlation.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items(): print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items() if a != "bands"}, {a: round(b, 2) for a, b in list(v.get("bands", {}).items())[:14]})
