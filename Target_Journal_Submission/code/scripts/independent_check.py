"""Recompute the headline rates without any project module: plain numpy/scipy, new random draws. K = 5, m = 20."""
import glob, json, pathlib, itertools, sys
import numpy as np
from scipy import stats
ROOT = pathlib.Path(__file__).resolve().parents[1]; out = {}; rng = np.random.default_rng(987654321)
FIRST = ("mir_", "vis_", "milk_")      # first study; the extension is recomputed in experiments/extension_checks.py
for f in sorted(f for f in glob.glob(str(ROOT / "data/predictions/*.npz")) if pathlib.Path(f).name.startswith(FIRST)):
    z = np.load(f); task = "_".join(pathlib.Path(f).stem.split("_")[:2]); lab = np.unique(z["group"]); idx = [np.flatnonzero(z["group"] == g) for g in lab]; idx = [i for i in idx if len(i) >= 10]; e2 = (z["pred"].astype(float) - z["y"][:, None]) ** 2
    means = np.array([e2[i].mean(0) for i in idx]); pick = [[rng.choice(idx[k], 20) for k in rng.integers(len(idx), size=5)] for _ in range(400)]; X = e2[np.array(pick)]                          # study, group, sample, model
    LX = np.log(X.mean(2)); centre = np.mean([np.log(np.array([e2[rng.choice(i, 20)].mean(0) for i in idx])).mean(0) for _ in range(150)], 0)
    for a, b in itertools.combinations(range(e2.shape[1]), 2):
        d = X[..., a] - X[..., b]; t = (means[:, a] - means[:, b]).mean(); q = LX[..., a] - LX[..., b]
        r = [(stats.ttest_1samp(d.reshape(400, -1), t, axis=1).pvalue < .05).mean(), (stats.ttest_1samp(d.mean(2), t, axis=1).pvalue < .05).mean(), (stats.ttest_1samp(q, centre[a] - centre[b], axis=1).pvalue < .05).mean(), (stats.ttest_1samp(d.mean(2), 0, axis=1).pvalue < .05).mean(), (stats.ttest_1samp(q, 0, axis=1).pvalue < .05).mean()]
        out.setdefault(task, []).append(r)
new = ("mir_cec", "mir_nitrogen", "milk_urea"); C = json.loads((ROOT.parent / "results/statistics.json").read_text())["controls"]; keys = ["shift|sample_t", "shift|group_t", "logratio_shift|group_logratio", "actual|group_t", "logratio_actual|group_logratio"]; worst = 0
for name, sel in (("main", [t for t in out if t not in new]), ("confirm", list(new))):
    m = np.mean([np.mean(out[t], 0) for t in sel], 0)
    for k, v in zip(keys, m): p = C[name]["K5_m20"][k][0]; worst = max(worst, abs(p - v)); print(f"{name:8s} {k:34s} paper {100*p:5.1f}  independent {100*v:5.1f}")
print(f"largest difference {100*worst:.2f} percentage points"); sys.exit(int(worst > .01))
