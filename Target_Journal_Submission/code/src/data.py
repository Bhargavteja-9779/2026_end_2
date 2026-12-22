"""Build compact modelling tables from the downloaded files. Usage: python -m src.data OSSL_PARQUET MILK_CSV OUT_DIR"""
import sys, hashlib, json, pathlib
import numpy as np, pandas as pd
G, P = "dataset.code_ascii_txt", "id.project_ascii_txt"

def ossl(path, prefix, cols, targets):
    d = pd.read_parquet(path, columns=[G, P] + list(targets.values()) + cols, filters=[(G, "==", "KSSL.SSL")])
    X = d[cols].to_numpy("float32"); ok = np.isfinite(X).all(1)
    Y = {k: pd.to_numeric(d[v], errors="coerce").to_numpy("float64")[ok] for k, v in targets.items()}
    return X[ok], Y, d[P].to_numpy(str)[ok]

def dedupe(X):
    h = np.array([hashlib.md5(r.tobytes()).hexdigest() for r in X]); _, i = np.unique(h, return_index=True); return np.sort(i)

def save(out, name, X, Y, groups, axis, extra=None):
    i = dedupe(X); np.savez(out / f"{name}.npz", X=X[i], axis=axis, group=groups[i], **{f"y_{k}": v[i] for k, v in Y.items()}, **{k: v[i] for k, v in (extra or {}).items()})
    return dict(rows=len(X), exact_duplicates_removed=int(len(X) - len(i)), groups=int(len(np.unique(groups[i]))), finite_targets={k: int(np.isfinite(v[i]).sum()) for k, v in Y.items()})

def main(pq, milk, out):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); info = {}
    ax = np.arange(600, 4001, 8)
    X, Y, g = ossl(pq, "mir", [f"scan_mir.{a}_abs" for a in ax], dict(oc="oc_usda.c729_w.pct", clay="clay.tot_usda.a334_w.pct", ph="ph.h2o_usda.a268_index", cec="cec_usda.a723_cmolc.kg", nitrogen="n.tot_usda.a623_w.pct"))
    for k in ("cec", "nitrogen"): Y[k] = np.log1p(np.where(Y[k] >= 0, Y[k], np.nan))
    Y["oc"] = np.log1p(np.where(Y["oc"] >= 0, Y["oc"], np.nan)); info["mir"] = save(out, "mir", X, Y, g, ax)
    ax = np.arange(400, 2491, 10)
    X, Y, g = ossl(pq, "vis", [f"scan_visnir.{a}_ref" for a in ax], dict(tc="c.tot_usda.a622_w.pct"))
    X = np.log10(1 / np.clip(X, 1e-3, None)); Y["tc"] = np.log1p(np.where(Y["tc"] >= 0, Y["tc"], np.nan)); info["vis"] = save(out, "vis", X, Y, g, ax)
    m = pd.read_csv(milk); s = {k: m[[f"Trans_{k}_{i}" for i in range(1, 257)]].to_numpy(float) for k in ("Dark", "White", "Sample")}
    T = (s["Sample"] - s["Dark"]) / (s["White"] - s["Dark"]); good = np.isfinite(T).all(0) & (np.median(T, 0) > 0)
    X = np.log10(1 / np.clip(T[:, good], 1e-4, None)).astype("float32"); day = pd.to_datetime(m.Time_Sample, unit="s").dt.strftime("%Y-%m-%d").to_numpy(str)
    info["milk"] = save(out, "milk", X, {k: m[v].to_numpy(float) for k, v in dict(fat="Fat", protein="Prot", lactose="Lact", urea="Urea").items()}, day, np.where(good)[0] + 1, dict(cow=m.Cow_ID.to_numpy(str)))
    (out / "data_summary.json").write_text(json.dumps(info, indent=1)); print(json.dumps(info, indent=1))
if __name__ == "__main__": main(*sys.argv[1:4])
