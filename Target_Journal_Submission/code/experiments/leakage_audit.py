"""Leakage audit for the KSSL group splits. python experiments/leakage_audit.py OSSL_PARQUET"""
import json, pathlib, sys
import numpy as np, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[1]
def main(pq):
    cols = ["dataset.code_ascii_txt", "id.project_ascii_txt", "id.dataset.site_ascii_txt", "scan_mir.1504_abs"]; d = pd.read_parquet(pq, columns=cols, filters=[(cols[0], "==", "KSSL.SSL")]); d = d[d[cols[3]].notna()]; d.columns = ["ds", "project", "site", "x"]
    s = d.groupby("site").project.nunique(); r = dict(sites=int(len(s)), sites_in_more_than_one_project=int((s > 1).sum()), samples_at_shared_sites=int(d.site.isin(s[s > 1].index).sum()), samples=int(len(d)))
    z = np.load(ROOT / "data/processed/mir.npz"); ok = np.isfinite(z["y_oc"]); X, y, g = z["X"][ok], z["y_oc"][ok], z["group"][ok]; X = X - X.mean(1, keepdims=True); X /= np.linalg.norm(X, axis=1, keepdims=True); rng = np.random.default_rng(0); q = rng.choice(len(X), 3000, replace=False); hi = {t: 0 for t in (.9999, .99995, .99999)}; same = 0
    for b in np.array_split(q, 10):
        C = X[b] @ X.T; C[g[b][:, None] == g[None]] = -1; j = C.argmax(1); m = C[np.arange(len(b)), j]
        for t in hi: hi[t] += int((m > t).sum())
        same += int(((m > .9999) & (np.abs(y[b] - y[j]) < 1e-9)).sum())
    r["near_duplicates_in_other_projects_of_3000_queried"] = {str(k): v for k, v in hi.items()}; r["near_duplicates_above_0.9999_with_identical_carbon"] = same
    (ROOT.parent / "results/leakage_audit.json").write_text(json.dumps(r, indent=1)); print(json.dumps(r, indent=1))
main(sys.argv[1])
