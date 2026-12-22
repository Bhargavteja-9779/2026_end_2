"""Calibration models. Every model is tuned by grouped cross-validation on training groups only."""
import numpy as np
from scipy.signal import savgol_filter
from sklearn.cross_decomposition import PLSRegression
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR
try: import torch
except ImportError: torch = None

def snv(X): return (X - X.mean(1, keepdims=True)) / (X.std(1, keepdims=True) + 1e-12)
def d1snv(X): return snv(savgol_filter(X, 11, 2, deriv=1, axis=1))
PREP = dict(raw=lambda X: X, snv=snv, d1=d1snv)

class PLS:
    grid = [dict(a=a) for a in (2, 4, 6, 8, 10, 12, 15, 18, 22, 26, 30, 35, 40, 50, 60)]
    def __init__(s, prep="d1", a=10, seed=0): s.prep, s.a = PREP[prep], a
    def fit(s, X, y):
        Z = s.prep(X).astype(float); s.mu, s.ym = Z.mean(0), y.mean(); s.m = PLSRegression(min(s.a, len(y) - 1), scale=False).fit(Z - s.mu, y - s.ym); return s
    def path(s, X, comps):
        T = (s.prep(X) - s.mu) @ s.m.x_rotations_; q = s.m.y_loadings_.ravel(); return {a: s.ym + T[:, :a] @ q[:a] for a in comps}
    def predict(s, X): return s.path(X, [s.a])[s.a]

class Skl:
    """d1 spectra, standardised, optionally compressed to principal components, then an sklearn-style regressor."""
    def __init__(s, make, npc=None, seed=0): s.make, s.npc, s.seed = make, npc, seed
    def fit(s, X, y):
        Z = d1snv(X); s.sc = StandardScaler().fit(Z); Z = s.sc.transform(Z)
        s.pc = PCA(min(s.npc, len(y) - 1), whiten=True, random_state=s.seed, svd_solver="randomized").fit(Z) if s.npc else None
        s.m0, s.s0 = y.mean(), y.std(); s.m = s.make().fit(s.pc.transform(Z) if s.pc else Z, (y - s.m0) / s.s0); return s
    def predict(s, X):
        Z = s.sc.transform(d1snv(X)); return s.m0 + s.s0 * s.m.predict(s.pc.transform(Z) if s.pc else Z)

class CNN:
    def __init__(s, lr=1e-3, wd=1e-3, epochs=60, seed=0): s.lr, s.wd, s.epochs, s.seed = lr, wd, epochs, seed
    def fit(s, X, y):
        torch.manual_seed(s.seed); nn = torch.nn; Z = snv(X); s.mu, s.sd = Z.mean(0), Z.std(0) + 1e-8; s.m0, s.s0 = y.mean(), y.std()
        s.net = nn.Sequential(nn.Conv1d(1, 16, 15, 2, 7), nn.ReLU(), nn.Conv1d(16, 32, 9, 2, 4), nn.ReLU(), nn.Conv1d(32, 32, 5, 2, 2), nn.ReLU(),
                              nn.AdaptiveAvgPool1d(16), nn.Flatten(), nn.Dropout(.2), nn.Linear(512, 64), nn.ReLU(), nn.Linear(64, 1))
        A = torch.tensor((Z - s.mu) / s.sd, dtype=torch.float32)[:, None]; t = torch.tensor((y - s.m0) / s.s0, dtype=torch.float32)[:, None]
        n, bs = len(A), 64; o = torch.optim.AdamW(s.net.parameters(), s.lr, weight_decay=s.wd)
        sch = torch.optim.lr_scheduler.OneCycleLR(o, s.lr * 3, total_steps=s.epochs * -(-n // bs)); g = torch.Generator().manual_seed(s.seed); s.net.train()
        for _ in range(s.epochs):
            for b in torch.randperm(n, generator=g).split(bs):
                o.zero_grad(); torch.nn.functional.mse_loss(s.net(A[b]), t[b]).backward(); o.step(); sch.step()
        s.net.eval(); return s
    def predict(s, X):
        A = torch.tensor((snv(X) - s.mu) / s.sd, dtype=torch.float32)[:, None]
        with torch.no_grad(): return s.m0 + s.s0 * torch.cat([s.net(b) for b in A.split(4096)]).numpy().ravel().astype(float)

def _lgbm(seed, **k):
    from lightgbm import LGBMRegressor
    return LGBMRegressor(n_estimators=400, learning_rate=.05, subsample=.8, subsample_freq=1, colsample_bytree=.8, random_state=seed, n_jobs=1, verbose=-1, **k)

def specs(seed, quick=False):
    """name -> (factory(params), grid). Four to sixteen settings each; PLS and ridge use their regularisation path."""
    ep = 4 if quick else 60
    s = {"PLS-raw": (lambda **k: PLS("raw", **k), PLS.grid), "PLS-d1": (lambda **k: PLS("d1", **k), PLS.grid),
         "Ridge": (lambda alpha: Skl(lambda: Ridge(alpha)), [dict(alpha=float(a)) for a in np.logspace(-4, 4, 9)]),
         "SVR": (lambda C, g: Skl(lambda: SVR(C=C, gamma=g / 40, epsilon=.05), 40, seed), [dict(C=C, g=g) for C in (1, 4, 16, 64) for g in (.01, .03, .1, .3)]),
         "RF": (lambda mf: Skl(lambda: RandomForestRegressor(200, max_features=mf, min_samples_leaf=2, n_jobs=1, random_state=seed), 40, seed), [dict(mf=v) for v in (.33, .5, .8, 1.)]),
         "LightGBM": (lambda **k: Skl(lambda: _lgbm(seed, **k), 40, seed), [dict(num_leaves=l, min_child_samples=c) for l in (3, 5, 7, 15) for c in (10, 30)]),
         "MLP": (lambda alpha, h: Skl(lambda: MLPRegressor(hidden_layer_sizes=(h, h // 2), alpha=alpha, early_stopping=True, max_iter=200, random_state=seed), 40, seed), [dict(alpha=a, h=h) for a in (.1, 1., 10., 100.) for h in (64, 128)])}
    if torch: s["CNN"] = (lambda **k: CNN(epochs=ep, seed=seed, **k), [dict(lr=l, wd=w) for l in (5e-4, 1e-3) for w in (1e-3, 1e-1)])
    return s

def tune(factory, grid, X, y, g, seed, cap=1500, folds=4):
    """Grouped CV on at most `cap` samples (PLS uses all, through its component path)."""
    pls = "a" in grid[0]; idx = np.arange(len(y))
    if not pls and len(y) > cap: idx = np.random.default_rng(seed).choice(len(y), cap, replace=False)
    X, y, g = X[idx], y[idx], g[idx]; sse = np.zeros(len(grid))
    for a, b in GroupKFold(min(folds, len(np.unique(g)))).split(X, y, g):
        if pls:
            c = [k["a"] for k in grid]; P = factory(a=max(c)).fit(X[a], y[a]).path(X[b], c); sse += [((P[k] - y[b]) ** 2).sum() for k in c]
        else: sse += [((factory(**k).fit(X[a], y[a]).predict(X[b]) - y[b]) ** 2).sum() for k in grid]
    return grid[int(np.argmin(sse))], float(np.sqrt(sse.min() / len(y)))
