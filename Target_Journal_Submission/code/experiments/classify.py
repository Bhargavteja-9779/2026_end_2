"""Train eight classifiers with five-fold cross-validation by patient; tuning uses the training patients only.
Tissue: trained on two hospitals and tested on the third, because the data do not say which cores share a patient.
python experiments/classify.py --data urine|sers532|sers633|tissue|oes|blood|locust --seed 11 [--quick]"""
import argparse, json, pathlib, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.neural_network import MLPClassifier
from sklearn.svm import SVC
from src import models as M
from train import claim
LABEL = dict(urine="diabetes", sers532="stroke", sers633="stroke", tissue="cancer", oes="neoplasia", blood="lyme", locust="isolated")

class Clf(M.Skl):
    """Same preprocessing as the regression models: first derivative, SNV, standardisation, optional 40 principal components."""
    def fit(s, X, y):
        Z = M.d1snv(X); s.sc = M.StandardScaler().fit(Z); Z = s.sc.transform(Z); s.pc = M.PCA(min(s.npc, len(y) - 1), whiten=True, random_state=s.seed, svd_solver="randomized").fit(Z) if s.npc else None
        s.m = s.make().fit(s.pc.transform(Z) if s.pc else Z, y.astype(int)); return s
    def z(s, X): Z = s.sc.transform(M.d1snv(X)); return s.pc.transform(Z) if s.pc else Z
    def predict(s, X): return s.m.predict(s.z(X)).astype(float)
    def score(s, X): return s.m.decision_function(s.z(X)) if hasattr(s.m, "decision_function") else s.m.predict_proba(s.z(X))[:, 1]

class PLSDA(M.PLS):
    grid = [dict(a=a) for a in (2, 3, 4, 6, 8, 10, 12, 15, 20, 25, 30)]
    def score(s, X): return super().predict(X)
    def predict(s, X): return (super().predict(X) > .5).astype(float)

class CNNc(M.CNN):
    """The regression network trained on 0/1 labels (squared error of the class score); threshold 0.5."""
    def score(s, X): return super().predict(X)
    def predict(s, X): return (super().predict(X) > .5).astype(float)

def specs(seed, quick=False):
    def lgb(**k):
        from lightgbm import LGBMClassifier
        return LGBMClassifier(n_estimators=200, learning_rate=.05, subsample=.8, subsample_freq=1, colsample_bytree=.8, random_state=seed, n_jobs=1, verbose=-1, **k)
    s = {"PLSDA-snv": (lambda **k: PLSDA("snv", **k), PLSDA.grid), "PLSDA-d1": (lambda **k: PLSDA("d1", **k), PLSDA.grid),
         "Logistic": (lambda C: Clf(lambda: LogisticRegression(C=C, max_iter=500)), [dict(C=c) for c in (1e-5, 1e-4, 1e-3, 1e-2, 1e-1)]),
         "SVM": (lambda C, g: Clf(lambda: SVC(C=C, gamma=g / 40), 40, seed), [dict(C=C, g=g) for C in (.3, 1, 4, 16) for g in (.03, .1, .3, 1.)]),
         "RF": (lambda mf: Clf(lambda: RandomForestClassifier(200, max_features=mf, min_samples_leaf=2, n_jobs=1, random_state=seed), 40, seed), [dict(mf=v) for v in (.1, .2, .4)]),
         "LightGBM": (lambda **k: Clf(lambda: lgb(**k), 40, seed), [dict(num_leaves=l, min_child_samples=c) for l in (3, 7, 15) for c in (10, 30)]),
         "MLP": (lambda alpha, h: Clf(lambda: MLPClassifier((h, h // 2), alpha=alpha, early_stopping=True, max_iter=200, random_state=seed), 40, seed), [dict(alpha=a, h=h) for a in (.1, 1., 10.) for h in (32, 64)])}
    if M.torch: s["CNN"] = (lambda **k: CNNc(epochs=4 if quick else 30, seed=seed, **k), [dict(lr=l, wd=1e-2) for l in (3e-4, 1e-3)])
    return s

def tune(fac, grid, X, y, g, seed, cap=1500):
    i = np.arange(len(y)) if "a" in grid[0] or len(y) <= cap else np.random.default_rng(seed).choice(len(y), cap, replace=False); X, y, g = X[i], y[i], g[i]; err = np.zeros(len(grid))
    if len(grid) > 1:
        for a, b in StratifiedGroupKFold(3, shuffle=True, random_state=seed).split(X, y, g): err += [(fac(**k).fit(X[a], y[a]).predict(X[b]) != y[b]).sum() for k in grid]
    return grid[int(np.argmin(err))], float(err.min() / len(y))

def run(data, seed, quick, out):
    if M.torch: M.torch.set_num_threads(1)
    z = np.load(ROOT / f"data/processed/{data}.npz"); X, y, g = z["X"], z[f"y_{LABEL[data]}"], z["group"]; sp = specs(seed, quick); P = np.zeros((len(y), len(sp)), "float32"); Q = np.zeros_like(P); info = dict(data=data, target=LABEL[data], seed=seed, quick=quick, models={})
    folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=seed).split(X, y, g))
    if "hospital" in z: h = z["hospital"]; folds = [(np.flatnonzero(h != k), np.flatnonzero(h == k)) for k in np.unique(h)]
    for j, (name, (fac, grid)) in enumerate(sp.items()):
        t0 = time.time(); best = []
        for a, b in folds:
            assert not set(g[a]) & set(g[b]), "patient leakage"
            k, cv = tune(fac, grid[:2] if quick else grid, X[a], y[a], g[a], seed); m = fac(**k).fit(X[a], y[a]); P[b, j], Q[b, j] = m.predict(X[b]), m.score(X[b]); best.append(dict(k, cv_error=cv))
        p = P[:, j]; info["models"][name] = dict(accuracy=float((p == y).mean()), balanced_accuracy=float(np.mean([(p[y == c] == c).mean() for c in (0, 1)])), chosen=best, total_s=time.time() - t0); print(data, seed, name, {k: round(v, 3) for k, v in info["models"][name].items() if k != "chosen"}, flush=True)
    info.update(n=len(y), groups=len(set(g)), majority_class=float(max(y.mean(), 1 - y.mean()))); out = pathlib.Path(out); np.savez_compressed(out / f"{data}_{LABEL[data]}_{seed}.npz", y=y, group=g, **{k: z[k] for k in ("hospital", "centre") if k in z}, pred=P, score=Q, models=np.array(list(sp))); (out / f"{data}_{LABEL[data]}_{seed}.json").write_text(json.dumps(info, indent=1))
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--data"); p.add_argument("--seed", type=int); p.add_argument("--quick", action="store_true"); p.add_argument("--out", default=str(ROOT / "data/predictions")); a = p.parse_args(); c = claim(a.out, f"{a.data}_{LABEL[a.data]}_{a.seed}")
    if c is None: sys.exit(0)
    try: run(a.data, a.seed, a.quick, a.out)
    finally: c.unlink(missing_ok=True)
