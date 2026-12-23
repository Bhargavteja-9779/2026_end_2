"""Leakage audit of the extension data. Near-identical spectra in different groups, and group overlap between folds. Writes ../results/leakage_audit_extension.json"""
import json, pathlib
import numpy as np
from concurrent.futures import ProcessPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[1]
def one(d):
    z = np.load(ROOT / f"data/processed/{d}.npz", allow_pickle=False); X = z["X"].astype(np.float32); g = np.unique(z["group"], return_inverse=True)[1]; X = X - X.mean(1, keepdims=True); X /= np.linalg.norm(X, axis=1, keepdims=True); best = np.empty(len(X)); within = []; exact = 0
    for b in np.array_split(np.arange(len(X)), max(1, len(X) // 500)):
        C = X[b] @ X.T; s = g[b][:, None] == g[None]; W = np.where(s, C, np.nan); W[np.arange(len(b)), b] = np.nan; w = [np.nanmedian(r) for r in W if np.isfinite(r).any()]; within += w; C[s] = -1; best[b] = C.max(1)
    H = {}; [H.setdefault(x.tobytes(), set()).add(int(k)) for x, k in zip(z["X"], g)]; exact = sum(len(v) > 1 for v in H.values())
    o = dict(spectra=len(X), groups=int(g.max() + 1), identical_spectra_in_two_groups=exact, share_with_neighbour_above_0_9999_in_other_group=float((best > .9999).mean()), median_correlation_within_group=float(np.median(within)), median_best_correlation_with_other_group=float(np.median(best)))
    if "y" in z.files: y = z["y"]; o["groups_with_two_labels"] = int(sum(len(np.unique(y[g == k])) > 1 for k in range(g.max() + 1)))
    return d, o
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as e: r = dict(e.map(one, ("afsis", "icraf", "urine", "sers532", "sers633", "tissue", "oes")))
    (ROOT.parent / "results/leakage_audit_extension.json").write_text(json.dumps(r, indent=1)); print(json.dumps(r, indent=1))
