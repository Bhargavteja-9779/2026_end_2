"""Data for the extension study. Usage:
python -m src.extra_data soil  OSSL_PARQUET OUT_DIR
python -m src.extra_data urine RAW_TSV META_TSV OUT_DIR
python -m src.extra_data tissue EXTRACTED_DIR OUT_DIR
python -m src.extra_data oes    DOWNLOAD_DIR OUT_DIR       (reads an 8.4 GB file)
python -m src.extra_data stroke EXTRACTED_DIR OUT_DIR      (needs renishawWiRE)
python -m src.extra_data blood  AllSpectraRaw_LD.csv OUT_DIR
python -m src.extra_data locust CvI_Raw.csv OUT_DIR"""
import json, pathlib, pickle, re, sys
import numpy as np, pandas as pd
from src.data import G, dedupe
LON, LAT, SITE = "longitude.point_wgs84_dd", "latitude.point_wgs84_dd", "id.dataset.site_ascii_txt"

def note(out, name, **k):
    f = pathlib.Path(out) / f"summary_{name}.json"; f.write_text(json.dumps(k, indent=1)); print(name, k)

def geo_groups(lon, lat, km=5):
    """Sampling sites: points linked by steps of at most `km` form one group."""
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    lo, la = np.radians(lon), np.radians(lat); t = cKDTree(np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    return connected_components(t.sparse_distance_matrix(t, km / 6371))[1]

def soil(pq, out):
    ax = np.arange(600, 4001, 8); cols = [f"scan_mir.{a}_abs" for a in ax]; num = lambda s: pd.to_numeric(s, errors="coerce").to_numpy(float); lg = lambda v: np.log1p(np.where(v >= 0, v, np.nan))
    T = dict(tc="c.tot_usda.a622_w.pct", clay="clay.tot_usda.a334_w.pct", ph="ph.h2o_usda.a268_index", cec="cec_usda.a723_cmolc.kg")
    for name, code, use in (("afsis", "AFSIS1.SSL", ("tc", "clay", "ph")), ("icraf", "ICRAF.ISRIC", ("clay", "ph", "cec"))):
        d = pd.read_parquet(pq, columns=[G, LON, LAT, SITE] + list(T.values()) + cols, filters=[(G, "==", code)]); n0 = len(d); X = d[cols].to_numpy("float32"); ok = np.isfinite(X).all(1)
        if name == "afsis": lon, lat = num(d[LON]), num(d[LAT]); ok &= np.isfinite(lon) & np.isfinite(lat)
        else: ok &= d[SITE].notna().to_numpy()
        d, X = d[ok], X[ok]; g = np.array([f"s{k}" for k in geo_groups(lon[ok], lat[ok])]) if name == "afsis" else d[SITE].to_numpy(str); i = dedupe(X)
        Y = {k: num(d[T[k]]) for k in use}; Y.update({k: lg(Y[k]) for k in ("tc", "cec") if k in Y})
        np.savez(pathlib.Path(out) / f"{name}.npz", X=X[i], axis=ax, group=g[i], **{f"y_{k}": v[i] for k, v in Y.items()}); n = np.unique(g[i], return_counts=True)[1]
        note(out, name, rows_in_collection=n0, rows_used=len(i), exact_duplicates_removed=int(len(X) - len(i)), groups=len(n), group_size_quartiles=np.percentile(n, [0, 25, 50, 75, 100]).tolist(), finite_targets={k: int(np.isfinite(v[i]).sum()) for k, v in Y.items()})

def urine(raw, meta, out):
    """Diabetic (with or without biopsy) against non-diabetic kidney patients; one group = one urine sample (barcode)."""
    m = pd.read_csv(meta, sep="\t"); m = m[m.Class.str.contains(r"\(DM\+\)|\(DN\)|\(DM-\)")]; m["pos"] = (~m.Class.str.contains(r"\(DM-\)")).astype(int); u = m.groupby("Barcode").pos.agg(["min", "max"]); amb = int((u["min"] != u["max"]).sum()); lab = u["max"][u["min"] == u["max"]]   # samples listed under both labels are left out
    d = pd.read_csv(raw, sep="\t", header=None, low_memory=False); ids = d[0].astype(str); V = d.iloc[:, 2:].apply(pd.to_numeric, errors="coerce").to_numpy(float); ax = np.arange(400, 1801, 2.); X, g, y, seen, cur = [], [], [], set(), None; dup = bad = 0
    for i, (k, kind) in enumerate(zip(ids, d[1])):
        if kind == "Wavenumbers": cur = (k, V[i]); continue
        b = re.sub(r"_\d+$", "", k)
        if b not in lab.index: continue
        if k in seen: dup += 1; continue                                         # the same scan identifier listed a second time
        seen.add(k); assert cur[0] == b, (cur[0], k); ok = np.isfinite(cur[1]) & np.isfinite(V[i])
        if ok.sum() < 700 or cur[1][ok].min() > 400 or cur[1][ok].max() < 1800 or np.ptp(V[i][ok]) == 0: bad += 1; continue
        X.append(np.interp(ax, cur[1][ok], V[i][ok])); g.append(b); y.append(lab[b])
    X = np.array(X, "float32"); j = dedupe(X); g, y = np.array(g)[j], np.array(y)[j]; np.savez(pathlib.Path(out) / "urine.npz", X=X[j], axis=ax, group=g, y_diabetes=y.astype(float))
    note(out, "urine", samples_with_conflicting_labels_excluded=amb, spectra=len(j), repeated_identifiers_skipped=dup, unusable=bad, exact_duplicates_removed=int(len(X) - len(j)), groups=len(set(g)), positive_groups=len(set(g[y == 1])), spectra_per_group=np.percentile(np.unique(g, return_counts=True)[1], [0, 50, 100]).tolist())

def stroke(root, out, per=40):
    """Ischaemic stroke against controls; one group = one participant; `per` random spectra per participant are kept."""
    from renishawWiRE import WDFReader
    root = pathlib.Path(root); p = pd.read_csv(next(root.rglob("PI/data.csv"))); assert p.groupby("Unnamed: 0").labels.nunique().max() == 1; lab = p.drop_duplicates("Unnamed: 0").set_index("Unnamed: 0").labels; ax = np.arange(500, 1621, 2.)
    for name, key in (("sers532", "532"), ("sers633", "632")):
        dr = next(x for x in (root.rglob("SERSspectra/*")) if x.name.startswith(key)); X, g, y, bad = [], [], [], 0; r = np.random.default_rng(0); by = {}
        for f in sorted(dr.glob("*.wdf")): by.setdefault(int(f.name.split(".")[0]), []).append(f)
        for k in sorted(by):
            S = []
            for f in by[k]:
                w = WDFReader(str(f)); s = w.spectra.reshape(-1, w.spectra.shape[-1]).astype(float); o = np.argsort(w.xdata); good = s.min(1) > 0; bad += int((~good).sum()); S += [np.interp(ax, w.xdata[o], v[o]) for v in s[good]]   # zero = saturated or empty, as in the original analysis
            S = np.array(S); S = S[np.sort(r.permutation(len(S))[:per])]; X.append(S); g += [f"p{k}"] * len(S); y += [int(lab[k])] * len(S)
        X = np.concatenate(X).astype("float32"); g, y = np.array(g), np.array(y); j = dedupe(X); np.savez(pathlib.Path(out) / f"{name}.npz", X=X[j], axis=ax, group=g[j], y_stroke=y[j].astype(float))
        note(out, name, spectra=len(j), unusable=bad, exact_duplicates_removed=int(len(X) - len(j)), groups=len(set(g)), positive_groups=len(set(g[y == 1])), spectra_per_group=np.percentile(np.unique(g[j], return_counts=True)[1], [0, 50, 100]).tolist())
class SafePickle(pickle.Unpickler):
    """The tissue data are pickled tables. Only pandas and numpy containers may be created; anything else is refused."""
    OK = {("pandas.core.frame", "DataFrame"), ("pandas.core.internals.managers", "BlockManager"), ("numpy", "dtype"), ("numpy", "ndarray"), ("numpy.core.multiarray", "_reconstruct"), ("pandas.core.indexes.range", "RangeIndex"), ("pandas.core.indexes.base", "Index"), ("pandas.core.indexes.base", "_new_Index"), ("builtins", "slice")}
    def find_class(s, m, n):
        if (m, n) not in s.OK: raise pickle.UnpicklingError(f"refused {m}.{n}")
        return super().find_class(m.replace("numpy.core", "numpy._core"), n)

def debaseline(X, order=6, it=100):
    """Iterative polynomial background: fit, keep the lower of spectrum and fit, repeat."""
    Q = np.linalg.qr(np.vander(np.linspace(-1, 1, X.shape[1]), order + 1))[0]; Y = X.copy()
    for _ in range(it): F = (Y @ Q) @ Q.T; Y = np.minimum(Y, F)
    return X - F

def tissue(root, out):
    f = next(pathlib.Path(root).rglob("Benign_vs_Cancer.pkl"))
    with open(f, "rb") as h: d = SafePickle(h).load()
    ax = np.arange(610., 1721., 2.); X = np.array([np.interp(ax, x, y) for x, y in zip(d.xAxis, d.RawSpectra)]); X = debaseline(X).astype("float32"); i = dedupe(X); d = d.iloc[i]; g = (d.Cohort + ":" + d.CoreID).to_numpy(str); y = (d.Label == "Cancer").to_numpy(float)
    np.savez(pathlib.Path(out) / "tissue.npz", X=X[i], axis=ax, group=g, hospital=d.Cohort.to_numpy(str), y_cancer=y); n = np.unique(g, return_counts=True)[1]
    note(out, "tissue", spectra=len(i), exact_duplicates_removed=int(len(X) - len(i)), groups=len(n), group_sizes={int(k): int((n == k).sum()) for k in np.unique(n)}, cancer=int(y.sum()), hospitals={str(k): int((d.Cohort == k).sum()) for k in d.Cohort.unique()})

def columns(f, keep):
    """Selected spectra from a very large text file with one line per wavenumber and one column per spectrum."""
    pick = __import__("operator").itemgetter(*map(int, keep)); X = []
    with open(f, "rb") as h:
        for line in h: v = line.split(b","); X.append(np.array(pick(v), "float32")); n = len(v)
    return np.array(X).T, n

def oes(root, out, per=200):
    """Maps of oesophageal tissue: up to `per` random spectra per patient, spread evenly over the maps of the patient."""
    P = "Uncorrected_MedianFiltered_SizeMatched_SMART_"; root = pathlib.Path(root); r = lambda k: np.array((root / f"{P}{k}.csv").read_text().strip().strip(",").split(","), float); m = pd.DataFrame({k: r(k).astype(int) for k in ("y", "centre", "patientID", "mapID")}); g = np.random.default_rng(20261223); keep = []; wn = r("wn")
    for _, x in m.groupby("patientID"):
        q = [g.permutation(y.index.to_numpy()) for _, y in x.groupby("mapID")]; o = [y[k] for k in range(max(map(len, q))) for y in q if k < len(y)]; keep += o[:per]
    keep = np.sort(keep)
    X, n = columns(root / f"{P}x.csv", keep); assert n == len(m) and X.shape == (len(keep), len(wn))
    maps(X, wn, m.iloc[keep], len(m), out)

def maps(X, wn, m, total, out):
    ax = np.arange(500., 1801., 2.); o = np.argsort(wn); X = debaseline(np.array([np.interp(ax, wn[o], x[o]) for x in X])).astype("float32"); full = X.std(1) > 1e-6; blank = (~full).sum(); X, m = X[full], m[full]; i = dedupe(X); m = m.iloc[i]
    np.savez(pathlib.Path(out) / "oes.npz", X=X[i], axis=ax, group=np.array([f"p{k}" for k in m.patientID]), centre=m.centre.to_numpy(), y_neoplasia=(m.y >= 2).to_numpy(float)); n = m.groupby("patientID").size()
    note(out, "oes", blank_spectra_removed=int(blank), spectra_in_collection=int(total), spectra_used=len(i), exact_duplicates_removed=int(len(X) - len(i)), groups=len(n), group_size_range=[int(n.min()), int(n.max())], patients_with_neoplasia=int(m[m.y >= 2].patientID.nunique()), neoplasia=int((m.y >= 2).sum()))

def table(name, X, wn, g, y, target, lo, out):
    """Spectra with an identified group from a plain table: same treatment as the tissue data."""
    ax = np.arange(lo, 1801., 2.); X = debaseline(np.array([np.interp(ax, wn, x) for x in X])).astype("float32"); i = dedupe(X); g, y = g[i], y[i]; u, n = np.unique(g, return_counts=True)
    assert all(len(set(y[g == k])) == 1 for k in u); np.savez(pathlib.Path(out) / f"{name}.npz", X=X[i], axis=ax, group=g, **{f"y_{target}": y.astype(float)})
    note(out, name, spectra=len(i), exact_duplicates_removed=int(len(X) - len(i)), groups=len(u), positive_groups=len(set(g[y == 1])), group_size_range=[int(n.min()), int(n.max())])

def blood(f, out):
    """Lyme disease: newer campaign only (codes LD...); the running number of the scan is stripped from the label."""
    d = pd.read_csv(f); g = d.Label.str.replace(r"\s+\d+$", "", regex=True).str.strip(); k = (g.str.startswith("LD") & (d.Include == 1)).to_numpy(); c = d.columns[4:]
    table("blood", d.loc[k, c].to_numpy(float), c.to_numpy(float), g[k].to_numpy(str), (d.Type[k] == "C").to_numpy(int), "lyme", 500., out)

def locust(f, out):
    """Haemolymph of locusts: isolated (1) or crowded (0); one group = one insect."""
    d = pd.read_csv(f); c = d.columns[5:]; table("locust", d[c].to_numpy(float), c.to_numpy(float), d.Sample.str.strip().to_numpy(str), (d.Env == "I").to_numpy(int), "isolated", 930., out)

if __name__ == "__main__": dict(blood=blood, locust=locust, oes=oes, tissue=tissue, soil=soil, urine=urine, stroke=stroke)[sys.argv[1]](*sys.argv[2:])
