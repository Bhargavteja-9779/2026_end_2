"""Exploratory: which properties of a soil group go along with the difference in error between two models? For every unseen group: mean concentration and its
distance from the calibration mean, and two usual spectral outlier measures against the calibration spectra (score distance and residual of a principal
component model). Explained variance is cross-validated over groups. Writes ../results/matrix_effects.json and .csv"""
import itertools, json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from scipy import stats
from sklearn.decomposition import PCA
from src import models as M
S = (11, 22, 33); T = {"mir": ("oc", "clay", "ph", "cec", "nitrogen"), "afsis": ("tc", "clay", "ph"), "icraf": ("clay", "ph", "cec")}; F = ["concentration", "distance_from_mean", "score_distance", "spectral_residual"]; TREE, LIN = ("RF", "LightGBM"), ("PLS-raw", "PLS-d1", "Ridge")
def folds(data, y, g, seed, mingroup=20, ntrain=6000):
    """The same division as in train.py."""
    r = np.random.default_rng(seed)
    if data != "mir": fo = r.permutation(np.arange(len(np.unique(g))) % 5)[np.unique(g, return_inverse=True)[1]]; return [(np.where(fo != k)[0], np.where(fo == k)[0]) for k in range(5)]
    u, n = np.unique(g, return_counts=True); u = r.permutation(u); tr = np.isin(g, u[: len(u) // 2]); te = np.where(~tr & np.isin(g, np.unique(g)[n >= mingroup]))[0]; tr = np.where(tr)[0]; return [(np.sort(r.choice(tr, ntrain, replace=False)), te)]
def cvr2(X, q, k=10):
    f = np.random.default_rng(0).permutation(np.arange(len(q)) % k); p = np.empty(len(q)); Z = np.c_[np.ones(len(q)), X]
    for a in range(k): p[f == a] = Z[f == a] @ np.linalg.lstsq(Z[f != a], q[f != a], rcond=None)[0]
    return 1 - ((q - p) ** 2).sum() / ((q - q.mean()) ** 2).sum()
def one(a):
    data, target, seed = a; z = np.load(ROOT / f"data/processed/{data}.npz"); y = z[f"y_{target}"]; ok = np.isfinite(y); X, y, g = z["X"][ok], y[ok], z["group"][ok]; Q = []; te = []
    for tr, b in folds(data, y, g, seed):
        A, B_ = M.d1snv(X[tr]), M.d1snv(X[b]); pc = PCA(20, random_state=0, svd_solver="randomized").fit(A[:3000] if len(A) > 6000 else A); s, sa = pc.transform(B_), pc.transform(A); m, sd = y[tr].mean(), y[tr].std(); te.append(b)
        Q.append(np.c_[(y[b] - m) / sd, np.abs(y[b] - m) / sd, np.log(((s - sa.mean(0)) ** 2 / sa.var(0)).sum(1)), np.log(((B_ - pc.inverse_transform(s)) ** 2).sum(1))])
    te, Q = np.concatenate(te), np.concatenate(Q); p = np.load(ROOT / f"data/predictions/{data}_{target}_{seed}.npz"); assert (p["group"] == g[te]).all() and np.allclose(p["y"], y[te]); u, i, n = np.unique(g[te], return_inverse=True, return_counts=True); keep = n >= 5
    mean = lambda v: np.bincount(i, v)[keep] / n[keep]; E = np.array([mean((p["pred"][:, j] - p["y"]) ** 2) for j in range(8)]); Z = np.c_[tuple(mean(Q[:, j]) for j in range(4))]; Z = (Z - Z.mean(0)) / Z.std(0); names = list(p["models"]); o = []
    for a, b in itertools.combinations(range(8), 2):
        if names[a] in TREE and names[b] in LIN: a, b = b, a
        q = .5 * np.log(E[a] / E[b]); o.append(dict(data=data, target=target, seed=seed, A=names[a], B=names[b], groups=len(q), cv_r2=cvr2(Z, q), kind="linear against trees" if names[a] in LIN and names[b] in TREE else "other", **{f"r_{f}": stats.spearmanr(Z[:, k], q)[0] for k, f in enumerate(F)}))
    return o
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as e: d = pd.DataFrame(sum(e.map(one, [(k, t, s) for k, v in T.items() for t in v for s in S]), []))
    d.to_csv(ROOT.parent / "results/matrix_effects.csv", index=False); r = {}
    for k, x in d.groupby("data"): L = x[x.kind != "other"]; r[k] = dict(groups=int(x.groups.max()), cv_r2_median=float(x.cv_r2.median()), cv_r2_quartiles=np.percentile(x.cv_r2, [25, 75]).tolist(), linear_against_trees=dict(cv_r2_median=float(L.cv_r2.median()), **{f: float(L[f"r_{f}"].median()) for f in F}, **{f"{f}_negative": float((L[f"r_{f}"] < 0).mean()) for f in F}))
    (ROOT.parent / "results/matrix_effects.json").write_text(json.dumps(r, indent=1)); print(json.dumps(r, indent=1))
