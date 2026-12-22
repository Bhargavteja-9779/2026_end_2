"""One example study, chosen by rule: first soil property (organic carbon), first seed, the two best-known model types (PLS on
derivative spectra, CNN), first five projects drawn by a generator seeded with the year. The outcome was not used to select it."""
import argparse, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from compare_models import compare
p = argparse.ArgumentParser(); p.add_argument("--pred", default=str(ROOT / "data/predictions")); p.add_argument("--results", default=str(ROOT.parent / "results")); a = p.parse_args(); f = pathlib.Path(a.pred) / "mir_oc_11.npz"
if not f.exists(): sys.exit(0)
z = np.load(f); r = np.random.default_rng(2026); u, n = np.unique(z["group"], return_counts=True); g = r.choice(u[n >= 20], 5, replace=False); ix = np.concatenate([r.choice(np.where(z["group"] == k)[0], 20, replace=False) for k in g]); nm = list(z["models"]); d = pd.DataFrame(dict(project=np.repeat([f"P{i+1}" for i in range(5)], 20), reference=z["y"][ix], pls=z["pred"][ix, nm.index("PLS-d1")], cnn=z["pred"][ix, nm.index("CNN")])); R = pathlib.Path(a.results); full = pathlib.Path(a.pred).resolve() == (ROOT / "data/predictions").resolve(); X = ROOT / "example" if full else R; X.mkdir(exist_ok=True); d.to_csv(X / "example.csv", index=False)      # quick runs must not replace the committed example
o = compare(d.reference, d.pls, d.cnn, d.project); A, B = (z["pred"][:, nm.index("PLS-d1")] - z["y"]) ** 2, (z["pred"][:, nm.index("CNN")] - z["y"]) ** 2; gi = np.unique(z["group"], return_inverse=True)[1]; c = np.bincount(gi); a_, b_ = np.bincount(gi, A) / c, np.bincount(gi, B) / c
o.update(ratios=[float(np.sqrt(((x.reference - x.pls) ** 2).mean() / ((x.reference - x.cnn) ** 2).mean())) for _, x in d.groupby("project")], true_typical_ratio=float(np.exp(np.log(a_ / b_).mean() / 2)), true_rmsep_ratio=float(np.sqrt(a_.mean() / b_.mean())), cnn_better_share=float((b_ < a_).mean())); (R / "worked_example.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o, indent=1))
