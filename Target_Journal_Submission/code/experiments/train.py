"""Train all models for one task and store per-sample predictions for unseen groups.
python experiments/train.py --data mir --target oc --seed 11 [--quick]"""
import argparse, json, os, pathlib, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import numpy as np
from src import models as M
def claim(out, tag, redo=False):
    """Let several workers share one queue: False if the task is finished or a live process already holds it."""
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); f = out / f"{tag}.claim"
    if (out / f"{tag}.npz").exists() and not redo: return None
    try: fd = os.open(f, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        try: os.kill(int(f.read_text()), 0); return None
        except (ProcessLookupError, ValueError): f.unlink(missing_ok=True); return claim(out, tag, redo)
    os.write(fd, str(os.getpid()).encode()); os.close(fd); return f

def run(data, target, seed, quick, out, ntrain=6000, mingroup=20, keep=()):
    """keep: models whose stored predictions are reused, not retrained."""
    if M.torch: M.torch.set_num_threads(1)
    z = np.load(ROOT / f"data/processed/{data}.npz"); y = z[f"y_{target}"]; ok = np.isfinite(y); X, y, g = z["X"][ok], y[ok], z["group"][ok]
    extra = {"cow": z["cow"][ok]} if "cow" in z else {}; rng = np.random.default_rng(seed); info = dict(data=data, target=target, seed=seed, quick=quick, torch=bool(M.torch), models={})
    if data == "milk": folds = [(np.where(g != d)[0], np.where(g == d)[0]) for d in np.unique(g)][: 3 if quick else None]   # leave one date out
    elif data in ("afsis", "icraf"):   # small collections: five-fold cross-validation by group, so that every group is predicted while unseen
        fo = rng.permutation(np.arange(len(np.unique(g))) % 5)[np.unique(g, return_inverse=True)[1]]; folds = [(np.where(fo != k)[0], np.where(fo == k)[0]) for k in range(5)][: 2 if quick else None]
    else:
        u, n = np.unique(g, return_counts=True); u = rng.permutation(u); tr = np.isin(g, u[: len(u) // 2])
        te = np.where(~tr & np.isin(g, np.unique(g)[n >= mingroup]))[0]; tr = np.where(tr)[0]; tr = rng.choice(tr, min(600 if quick else ntrain, len(tr)), replace=False)
        folds = [(np.sort(tr), te[:3000] if quick else te)]
    sp = M.specs(seed, quick); te = np.concatenate([b for _, b in folds]); P = np.zeros((len(te), len(sp)), "float32")
    old = pathlib.Path(out) / f"{data}_{target}_{seed}"
    if keep: oz, oj = np.load(f"{old}.npz"), json.loads(pathlib.Path(f"{old}.json").read_text()); assert (oz["y"] == y[te]).all() and (oz["group"] == g[te]).all()
    for j, (name, (fac, grid)) in enumerate(sp.items()):
        if name in keep: P[:, j] = oz["pred"][:, list(oz["models"]).index(name)]; info["models"][name] = oj["models"][name]; continue
        t0 = time.time(); tt = tp = 0; ps, best = [], []
        for a, b in folds:
            assert not set(g[a]) & set(g[b]), "group leakage"
            k, cv = M.tune(fac, grid[:2] if quick and "a" not in grid[0] else grid, X[a], y[a], g[a], seed, cap=1500 if data != "milk" else 700); s = time.time(); m = fac(**k).fit(X[a], y[a]); tt += time.time() - s
            s = time.time(); ps.append(m.predict(X[b])); tp += time.time() - s; best.append(dict(k, cv_rmse=cv))
        P[:, j] = np.concatenate(ps); e = P[:, j] - y[te]
        info["models"][name] = dict(rmsep=float(np.sqrt((e ** 2).mean())), bias=float(e.mean()), r2=float(1 - (e ** 2).sum() / ((y[te] - y[te].mean()) ** 2).sum()), chosen=best, fit_s=tt, predict_us_per_sample=1e6 * tp / len(te), total_s=time.time() - t0)
        print(f"{data}-{target}-{seed} {name:9s} RMSEP={info['models'][name]['rmsep']:.4f} R2={info['models'][name]['r2']:.3f} {time.time()-t0:.1f}s", flush=True)
    info.update(n_train=int(np.mean([len(a) for a, _ in folds])), n_test=len(te), test_groups=int(len(np.unique(g[te])))); out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / f"{data}_{target}_{seed}.npz", y=y[te], group=g[te], pred=P, models=np.array(list(sp)), **{k: v[te] for k, v in extra.items()}); (out / f"{data}_{target}_{seed}.json").write_text(json.dumps(info, indent=1))
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--data"); p.add_argument("--target"); p.add_argument("--seed", type=int); p.add_argument("--quick", action="store_true"); p.add_argument("--keep", nargs="*", default=[]); p.add_argument("--out", default=str(ROOT / "data/predictions"))
    a = p.parse_args(); c = claim(a.out, f"{a.data}_{a.target}_{a.seed}", bool(a.keep))
    if c is None: sys.exit(0)
    try: run(a.data, a.target, a.seed, a.quick, a.out, keep=a.keep)
    finally: c.unlink(missing_ok=True)
