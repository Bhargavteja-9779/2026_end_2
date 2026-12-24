"""Fourth extension (protocol): false claims about the area under the ROC curve. DeLong's test over spectra against the clustered test of Obuchowski (1997) with
Welch's t reference. Writes ../results/auc.json, auc.csv, auc_models.csv"""
import argparse, itertools, json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from scipy import stats
from src import comparison as c
from simulate import rng_for
DATA = {"urine": ("urine_diabetes", 8), "sers532": ("sers532_stroke", 10), "sers633": ("sers633_stroke", 10), "tissue": ("tissue_cancer", 4), "oes": ("oes_neoplasia", 50)}; SEEDS = (11, 22, 33); K = 10; B = 1000
NAME = dict(sers532="sers", sers633="sers")
def share_below(x, ref, w=None):
    """For every x the (weighted) share of ref below it, ties counted half."""
    o = np.argsort(ref); r = ref[o]; cw = np.r_[0, np.cumsum(np.full(len(r), 1 / len(r)) if w is None else w[o] / w.sum())]; return (cw[np.searchsorted(r, x, "left")] + cw[np.searchsorted(r, x, "right")]) / 2
def components(pos, neg, wp=None, wn=None): return share_below(pos, neg, wn), 1 - share_below(neg, pos, wp)
def welch(a, b, shift=0.):
    """t-test on the mean structural components of whole groups; a, b: positive and negative groups in the last axis."""
    p, q = a.var(-1, ddof=1) / a.shape[-1], b.var(-1, ddof=1) / b.shape[-1]; v = p + q; ok = v > 0; v = np.where(ok, v, 1); df = v ** 2 / np.maximum(p ** 2 / (a.shape[-1] - 1) + q ** 2 / (b.shape[-1] - 1), 1e-300); return np.where(ok, 2 * stats.t.sf(np.abs(a.mean(-1) - shift) / np.sqrt(v), np.where(ok, df, 1)), 1.)
def delong(a, b, shift=0.):
    v = a.var(-1, ddof=1) / a.shape[-1] + b.var(-1, ddof=1) / b.shape[-1]; ok = v > 0; return np.where(ok, 2 * stats.norm.sf(np.abs(a.mean(-1) - shift) / np.sqrt(np.where(ok, v, 1))), 1.)
def obuchowski(V, U, gp, gn, n):
    """Complete data, groups of any size and mixed classes. V, U: differences of the components of the positive and negative spectra."""
    M, N = len(V), len(U); t = V.mean(); mp, mn = np.bincount(gp, minlength=n), np.bincount(gn, minlength=n); a, b = np.bincount(gp, V, n) - mp * t, np.bincount(gn, U, n) - mn * t; I, J, L = (mp > 0).sum(), (mn > 0).sum(), n
    p, q, r = I / (I - 1) * (a ** 2).sum() / M ** 2, J / (J - 1) * (b ** 2).sum() / N ** 2, 2 * L / (L - 1) * (a * b).sum() / (M * N); v = p + q + r; return t, 2 * stats.t.sf(abs(t) / np.sqrt(v), (p + q) ** 2 / (p ** 2 / (I - 1) + q ** 2 / (J - 1))) if v > 0 else 1.
def one(a):
    data, seed, pred = a; task, m = DATA[data]; z = np.load(pathlib.Path(pred) / f"{task}_{seed}.npz"); y = z["y"].astype(int); g = np.unique(z["group"], return_inverse=True)[1]; Q = z["score"].T.astype(float); names = list(z["models"]); nq = len(names); n = g.max() + 1; size = np.bincount(g); k1 = np.bincount(g, y); w = 1 / size[g]; P, N = y == 1, y == 0
    V = [components(q[P], q[N], w[P], w[N]) for q in Q]; truth = np.array([np.average(v[0], weights=w[P]) for v in V]); models = [dict(source=data, seed=seed, model=names[i], auc_groups_equal=truth[i], auc_spectra=float(share_below(q[P], q[N]).mean())) for i, q in enumerate(Q)]
    use = [np.flatnonzero((size >= m) & (k1 == s)) for s in (size, 0)]; idx = [np.flatnonzero(g == k) for k in range(n)]; r = rng_for(task, None, K, m, "auc"); A, C = np.empty((nq, B, K, m)), np.empty((nq, B, K, m))
    # truth for the groups that can be drawn (prostate: without the cores of both classes)
    keep = np.isin(g, np.concatenate(use)); P2, N2 = P & keep, N & keep; V2 = [components(q[P2], q[N2], w[P2], w[N2]) for q in Q]; true2 = np.array([np.average(v[0], weights=w[P2]) for v in V2])
    for b in range(B):
        s = [np.array([r.choice(idx[k], m, replace=False) for k in r.choice(u, K)]).ravel() for u in use]
        for i in range(nq): v, u = components(Q[i][s[0]], Q[i][s[1]]); A[i, b], C[i, b] = v.reshape(K, m), u.reshape(K, m)
    out = []; full = [components(q[P], q[N]) for q in Q]
    for i, j in itertools.combinations(range(nq), 2):
        d = true2[i] - true2[j]; a_, b_ = A[i] - A[j], C[i] - C[j]; x, u = V2[i][0] - V2[j][0], V2[i][1] - V2[j][1]; (r1, s1, w1), (r0, s0, w0) = c.icc(x, g[P2]), c.icc(u, g[N2]); t1, t0 = s1 + w1, s0 + w0; D = (t1 * (1 + (m - 1) * r1) + t0 * (1 + (m - 1) * r0)) / (t1 + t0); fv, fu = full[i][0] - full[j][0], full[i][1] - full[j][1]
        fa, fb = a_.reshape(B, -1), b_.reshape(B, -1); ga, gb = a_.mean(2), b_.mean(2)
        out.append(dict(source=data, seed=seed, A=names[i], B=names[j], m=m, true_difference=d, rho=(t1 * r1 + t0 * r0) / (t1 + t0), deff=D, expected=2 * stats.norm.sf(1.96 / np.sqrt(D)), delong=float((delong(fa, fb, d) < .05).mean()), clustered=float((welch(ga, gb, d) < .05).mean()), clustered_normal=float((delong(ga, gb, d) < .05).mean()),
                        delong_found=float((delong(fa, fb) < .05).mean()), clustered_found=float((welch(ga, gb) < .05).mean()), all_delong=float(delong(fv, fu)), all_clustered=float(obuchowski(fv, fu, g[P], g[N], n)[1])))
    return out, models
if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--pred", default=str(ROOT / "data/predictions")); p.add_argument("--data", nargs="*", default=list(DATA)); p.add_argument("--print-only", action="store_true"); a = p.parse_args()
    with ProcessPoolExecutor(4) as e: R = list(e.map(one, [(d, s, a.pred) for d in a.data for s in SEEDS]))
    d, M = pd.DataFrame(sum([r[0] for r in R], [])), pd.DataFrame(sum([r[1] for r in R], [])); d["collection"] = d.source.replace(NAME); d["pair"] = d.A + d.B + d.source; g = np.random.default_rng(0); o = {}
    def ci(x, k): v = x.groupby("pair")[k].mean().to_numpy(); q = v[g.integers(len(v), size=(2000, len(v)))].mean(1); return [float(v.mean()), *map(float, np.percentile(q, [2.5, 97.5]))]
    for s, x in d.groupby("collection"): u, v = x.all_delong < .05, x.all_clustered < .05; o[s] = dict(m=int(x.m.iloc[0]), pairs=len(x), **{k: ci(x, k) for k in ("delong", "clustered", "clustered_normal", "expected", "delong_found", "clustered_found")}, deviation=float((x.expected - x.delong).abs().mean()), rho_median=float(x.rho.median()), deff_median=float(x.deff.median()), spearman=float(stats.spearmanr(x.expected, x.delong)[0]), complete=dict(delong=float(u.mean()), clustered=float(v.mean()), lost=float((u & ~v).sum() / max(u.sum(), 1))), auc=[float(q) for q in M[M.source.replace(NAME) == s].groupby(["source", "model"]).auc_spectra.mean().agg(["min", "max"])])
    if set(o) == {"urine", "sers", "tissue", "oes"}: dev = float(np.mean([v["deviation"] for v in o.values()])); o["criteria"] = dict(A1=dict(urine=o["urine"]["delong"], oes=o["oes"]["delong"], met=min(o["urine"]["delong"][0], o["oes"]["delong"][0]) > .15), A2=dict(value=dev, met=dev <= .05), A3=dict(value={k: o[k]["clustered"] for k in ("urine", "sers", "tissue", "oes")}, met=max(o[k]["clustered"][0] for k in ("urine", "sers", "tissue", "oes")) <= .075), A4=dict(urine=o["urine"]["complete"]["lost"], oes=o["oes"]["complete"]["lost"], met=min(o["urine"]["complete"]["lost"], o["oes"]["complete"]["lost"]) > .5))
    print(json.dumps(o, indent=1))
    if not a.print_only: F = ROOT.parent / "results"; d.drop(columns="pair").to_csv(F / "auc.csv", index=False); M.to_csv(F / "auc_models.csv", index=False); (F / "auc.json").write_text(json.dumps(o, indent=1))
