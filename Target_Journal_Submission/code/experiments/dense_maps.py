"""Third extension (protocol): maps of oesophageal tissue, 50 patients, three centres. Does Eq. (4) predict the false claims, and do repeated maps of one
patient count as independent? Writes ../results/dense_maps.json, dense_maps.csv, dense_maps_planning.csv, dense_maps_models.csv"""
import itertools, json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from scipy import stats
from src import comparison as c
from design_effect import estimated
from planning_corrected import one as plan
from simulate import rng_for
S = (11, 22, 33); K = 20; B = 1000; MS = (10, 50, 100)
def components(d, p, s):
    """Variance of the loss difference: patient, centre within patient, spectrum (nested analysis of variance with average cell sizes)."""
    f = pd.DataFrame(dict(d=d, p=p, s=s)); cell = f.groupby(["p", "s"]).d.agg(["mean", "size", "var"]); n = stats.hmean(cell["size"]); w = np.average(cell["var"], weights=cell["size"] - 1); g = cell["mean"].groupby("p"); a = stats.hmean(g.size()); between_cells = g.var(ddof=1).mean(); vs = max(between_cells - w / n, 0); vp = max(g.mean().var(ddof=1) - between_cells / a, 0); return vp, vs, w
def one(seed):
    t = f"oes_neoplasia_{seed}"; z = np.load(ROOT / f"data/predictions/{t}.npz"); W_ = (z["pred"].T != z["y"]).astype(float); p = np.unique(z["group"], return_inverse=True)[1]; s = z["centre"]; names = list(z["models"]); n = p.max() + 1; R = [np.flatnonzero(p == k) for k in range(n)]; C = [[np.flatnonzero((p == k) & (s == q)) for q in range(3)] for k in range(n)]; gm = np.array([[w[r].mean() for r in R] for w in W_]); cm = np.array([[np.mean([w[q].mean() for q in x]) for x in C] for w in W_]); r = rng_for(t, None, K, 0, "dense"); out = []
    def draw(m, w=None): g = r.choice(n, (B, K), p=w); return np.array([[r.choice(R[k], m, replace=False) for k in b] for b in g])
    def draw_maps(w): g = r.choice(n, (B, K), p=w); return np.array([[[r.choice(q, 17, replace=False) for q in C[k]] for k in b] for b in g])
    shift = {m: draw(m) for m in MS}
    for i, j in itertools.combinations(range(len(names)), 2):
        d = W_[i] - W_[j]; rho = c.icc(d, p)[0]; x = gm[i] - gm[j]; w, wc = c.tilt(x), c.tilt(cm[i] - cm[j]); vp, vs, ve = components(d, p, s); row = dict(seed=seed, A=names[i], B=names[j], rho=rho, var_patient=vp, var_centre=vs, var_spectrum=ve, usual_all=stats.binomtest(int((d > 0).sum()), max(int((d != 0).sum()), 1)).pvalue, group_all=stats.ttest_1samp(x, 0).pvalue)
        for m in MS:
            D = 1 + (m - 1) * max(rho, 0); y = d[shift[m]]; row |= {f"deff_{m}": D, f"expected_{m}": 2 * stats.norm.sf(1.96 / np.sqrt(D)), f"observed_{m}": float((c.sample_t(y - x.mean()) < .05).mean()), f"patient_centred_{m}": float((c.mean_t(y.mean(2) - x.mean()) < .05).mean()), f"called_low_{m}": float((estimated(y) < 1.25).mean())}
            if w is not None: v = draw(m, w); a, b = W_[i][v], W_[j][v]; row |= {f"mcnemar_{m}": float((c.mcnemar(a, b) < .05).mean()), f"patient_t_{m}": float((c.mean_t((a - b).mean(2)) < .05).mean())}
        if wc is not None: q = d[draw_maps(wc)].mean(3); row |= dict(map_t=float((c.mean_t(q.reshape(B, -1)) < .05).mean()), patient_t_maps=float((c.mean_t(q.mean(2)) < .05).mean()))
        out.append(row)
    return out
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as e: a = e.map(one, S); b = e.map(plan, [(f"oes_neoplasia_{s}", 50, 50) for s in S]); d, P = pd.DataFrame(sum(a, [])), pd.DataFrame(sum(b, []))
    R_ = ROOT.parent / "results"; mods = []
    for s in S: z = np.load(ROOT / f"data/predictions/oes_neoplasia_{s}.npz"); h = z["pred"].T == z["y"]; mods += [dict(data="oes", target="neoplasia", seed=s, model=n, n=h.shape[1], groups=len(np.unique(z["group"])), accuracy=float(h[k].mean()), balanced_accuracy=float((h[k][z["y"] == 1].mean() + h[k][z["y"] == 0].mean()) / 2)) for k, n in enumerate(z["models"])]
    pd.DataFrame(mods).to_csv(R_ / "dense_maps_models.csv", index=False); d.to_csv(R_ / "dense_maps.csv", index=False); P.to_csv(R_ / "dense_maps_planning.csv", index=False); d["pair"] = d.A + d.B; g = np.random.default_rng(0)
    def ci(k): v = d.groupby("pair")[k].mean().dropna().to_numpy(); q = v[g.integers(len(v), size=(2000, len(v)))].mean(1); return [float(v.mean()), *map(float, np.percentile(q, [2.5, 97.5]))]
    dev = np.abs(d[[f"expected_{m}" for m in MS]].to_numpy() - d[[f"observed_{m}" for m in MS]].to_numpy()); u, v = d.usual_all < .05, d.group_all < .05; T = d[["var_patient", "var_centre", "var_spectrum"]].sum(); G5 = float(P[P.gain == .1].detected.mean())
    r = dict(positive_share=float(z["y"].mean()), rates={k: ci(k) for k in d.columns if k.split("_")[0] in ("expected", "observed", "mcnemar", "patient", "map", "deff")}, called_low_when_deff_above_2={m: float(d[d[f"deff_{m}"] > 2][f"called_low_{m}"].mean()) for m in MS}, share_deff_above_2={m: float((d[f"deff_{m}"] > 2).mean()) for m in MS}, rho_median=float(d.rho.median()), pairs=len(d), without_balance=int(d.mcnemar_50.isna().sum()), whole=dict(usual=float(u.mean()), group=float(v.mean()), lost=float((u & ~v).sum() / max(u.sum(), 1))), variance_share={k: float(x) for k, x in (T / T.sum()).items()}, centre_share_of_group_variance=float(T.var_centre / (T.var_centre + T.var_patient)), spearman=float(stats.spearmanr(np.r_[tuple(d[f"expected_{m}"] for m in MS)], np.r_[tuple(d[f"observed_{m}"] for m in MS)])[0]), planning={f"{k:g}": dict(K=[int(round(q)) for q in np.percentile(x.K, [25, 50, 75])], pairs=len(x), detected=float(x.detected.mean()), sd=float(x.sd.median())) for k, x in P.groupby("gain")})
    Q = r["rates"]; r["criteria"] = dict(G1=dict(value=float(dev.mean()), met=bool(dev.mean() <= .05)), G2=dict(value=Q["mcnemar_50"], met=Q["mcnemar_50"][0] > .15), G3=dict(value=Q["patient_t_50"], met=Q["patient_t_50"][0] <= .075), G4=dict(value=Q["map_t"], met=Q["map_t"][0] > .075), G5=dict(value=G5, met=bool(.75 <= G5 <= .9)))
    (R_ / "dense_maps.json").write_text(json.dumps(r, indent=1)); print(json.dumps(r, indent=1))
