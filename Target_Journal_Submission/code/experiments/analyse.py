"""Aggregate simulations into tables and statistics.json. Every number in the manuscript is read from these files."""
import argparse, json, pathlib
import numpy as np, pandas as pd
MATRIX = {"mir": "Soil MIR", "vis": "Soil vis-NIR", "milk": "Milk NIR"}
SAMPLE = ["sample_t", "sample_signflip", "sample_bootstrap", "sample_wilcoxon", "f_test", "pitman"]; GROUP = ["group_t", "group_signflip", "group_bootstrap", "moderated_same", "moderated_cross", "fixedratio_same", "fixedratio_cross"]

def read(sim, kind, ext):
    out = []
    for f in sorted(sim.glob(f"{kind}_*{ext}")):
        t = f.name[len(kind) + 1: -len(ext)]; b, _, g = t.partition("@"); d, y, s = b.split("_"); out.append(pd.read_csv(f).assign(data=d, target=y, seed=int(s), grouping=g or ("date" if d == "milk" else "project")))
    return pd.concat(out, ignore_index=True)

def boot(v, rng, R=2000):
    """Mean and 95% interval of a (target x pair) table; targets and pairs are both resampled."""
    a = v.to_numpy(); i = rng.integers(len(a), size=(R, len(a))); j = rng.integers(a.shape[1], size=(R, a.shape[1]))
    b = np.array([np.nanmean(a[x][:, y]) for x, y in zip(i, j)]); return [float(np.nanmean(a)), *map(float, np.nanpercentile(b, [2.5, 97.5]))]

def main():
    p = argparse.ArgumentParser(); [p.add_argument(x, type=pathlib.Path) for x in ("--pred", "--sim", "--results")]; a = p.parse_args(); a.results.mkdir(parents=True, exist_ok=True); tab = a.results / "tables"; tab.mkdir(exist_ok=True); rng = np.random.default_rng(0); st = {}
    perf = pd.DataFrame([dict(data=i["data"], target=i["target"], seed=i["seed"], model=k, n_train=i["n_train"], n_test=i["n_test"], test_groups=i["test_groups"], **{x: v[x] for x in ("rmsep", "bias", "r2", "fit_s", "predict_us_per_sample", "total_s")}) for f in sorted(a.pred.glob("*.json")) if f.name.startswith(("mir_", "vis_", "milk_")) for i in [json.loads(f.read_text())] for k, v in i["models"].items()])
    perf.to_csv(a.results / "raw_results.csv", index=False); perf.groupby(["data", "target", "model"])[["rmsep", "r2", "bias", "fit_s", "predict_us_per_sample"]].agg(["mean", "std"]).round(5).to_csv(tab / "model_performance.csv")
    (a.results / "metrics.json").write_text(json.dumps(perf.groupby(["data", "target", "model"])[["rmsep", "r2"]].mean().round(5).reset_index().to_dict("records"), indent=1))
    S = read(a.sim, "studies", ".csv.gz"); C = read(a.sim, "components", ".csv"); S["pair"] = S.A + "|" + S.B; C["pair"] = C.A + "|" + C.B; C.to_csv(a.results / "comparison_components.csv", index=False)
    S["task"] = S.data + "_" + S.target; C["task"] = C.data + "_" + C.target; main_ = S[S.grouping != "cow"]
    m = S.groupby(["grouping", "data", "task", "pair", "K", "m", "test", "scenario"], as_index=False)[["rate", "wrong_sign"]].mean(); m.to_csv(a.results / "simulation_results.csv.gz", index=False); mm = m[m.grouping != "cow"]
    tb = lambda d, v="rate": d.pivot_table(index="task", columns="pair", values=v)
    rows = []
    for (K, mm_, t, sc), g in mm.groupby(["K", "m", "test", "scenario"]): rows.append(dict(K=K, m=mm_, test=t, scenario=sc, **dict(zip(("mean", "lo", "hi"), boot(tb(g), rng, 500))), worst=g.rate.max(), wrong_sign=g.wrong_sign.mean() if sc == "actual" else np.nan))
    R = pd.DataFrame(rows); R.to_csv(tab / "rates_by_setting.csv", index=False)
    pd.DataFrame([dict(data=d, K=K, m=x, test=t, scenario=sc, mean=g.rate.mean(), worst=g.rate.max()) for (d, K, x, t, sc), g in m.assign(data=np.where(m.grouping == "cow", "milk (cows)", m.data)).groupby(["data", "K", "m", "test", "scenario"])]).to_csv(tab / "rates_by_dataset.csv", index=False)
    comp = C.assign(data=np.where(C.grouping == "cow", "milk (cows)", C.data)); comp["deff20"] = 1 + 19 * comp.icc; comp.groupby(["data", "target"])[["icc", "deff20", "reversal"]].describe(percentiles=[.25, .5, .75]).round(4).to_csv(tab / "variance_components.csv")
    ci = {}
    for d, g in comp.groupby("data"): ci[d] = dict(icc_median=float(g.icc.median()), icc_q1=float(g.icc.quantile(.25)), icc_q3=float(g.icc.quantile(.75)), deff20_median=float(g.deff20.median()), reversal_median=float(g.reversal.median()), groups=int(g.groups.median()))
    st["components"] = ci; get = lambda t, sc, K, x, d=mm: d[(d.test == t) & (d.scenario == sc) & (d.K == K) & (d.m == x)]
    h = {}
    h["H1"] = {t: {sc: boot(tb(get(t, sc, 5, 20)), rng) for sc in ("shift", "swap") if len(get(t, sc, 5, 20))} for t in SAMPLE}
    h["H2"] = {f"K{K}_m{x}": {sc: boot(tb(get("group_t", sc, K, x)), rng) for sc in ("shift", "swap")} for K in sorted(mm.K.unique()) for x in sorted(mm.m.unique())}
    h3 = {}
    for K in (2, 3, 4, 5):
        for x in sorted(mm.m.unique()):
            r = {}
            for t in [q for q in GROUP if q in set(mm.test)]:
                r[t] = dict(shift=boot(tb(get(t, "shift", K, x)), rng), swap=boot(tb(get(t, "swap", K, x)), rng), power=boot(tb(get(t, "actual", K, x)), rng), wrong_sign=float(get(t, "actual", K, x).wrong_sign.mean()), gain=boot(tb(get(t, "actual", K, x)) - tb(get("group_t", "actual", K, x)), rng))
            h3[f"K{K}_m{x}"] = r
    h["H3"] = h3; P = lambda K, x, t: tb(get(t, "actual", K, x))
    h["H4"] = {t: {"K5_m20": boot(P(5, 20, t), rng), "K10_m10": boot(P(10, 10, t), rng), "K20_m5": boot(P(20, 5, t), rng), "gain_K20m5_vs_K5m20": boot(P(20, 5, t) - P(5, 20, t), rng)} for t in ("group_t", "moderated_same")}
    h["H5"] = {d: {t: {sc: float(get(t, sc, 5, 20, m[(m.data == d) & ((m.grouping == "cow") == cow)]).rate.mean()) for sc in ("shift", "swap", "actual")} for t in SAMPLE + GROUP} for d, cow in (("mir", False), ("vis", False), ("milk", False))}
    # Exploratory (not in the protocol): does the design effect alone predict the false-claim rate of a sample-level test?
    from scipy import stats as ss
    e = mm[(mm.test == "sample_t") & (mm.scenario == "shift")].merge(C[C.grouping != "cow"].groupby(["task", "pair"], as_index=False).icc.mean(), on=["task", "pair"]); e["predicted"] = 2 * ss.norm.sf(1.959964 / np.sqrt(1 + (e.m - 1) * e.icc)); e.to_csv(a.results / "design_effect_prediction.csv", index=False)
    e5 = e[e.K >= 5]; st["exploratory_prediction"] = dict(n=len(e5), pearson=float(np.corrcoef(e5.rate, e5.predicted)[0, 1]), mean_abs_error=float((e5.rate - e5.predicted).abs().mean()), mean_error=float((e5.predicted - e5.rate).mean()))
    # Post-hoc controls and the confirmatory study
    Q = read(a.sim, "controls", ".csv.gz"); Q["task"] = Q.data + "_" + Q.target; Q["pair"] = Q.A + "|" + Q.B; Q["confirm"] = Q.target.isin(["cec", "nitrogen", "urea"]); Q["set"] = np.where(Q.grouping == "cow", "milk (cows)", Q.data)
    Q = Q.groupby(["confirm", "set", "task", "pair", "K", "m", "scenario", "test"], as_index=False)[["rate", "wrong_sign", "truths_disagree"]].mean(); Q.to_csv(a.results / "controls_results.csv.gz", index=False)
    pd.DataFrame([dict(zip(("confirm", "set", "K", "m", "scenario", "test"), k), mean=g.rate.mean(), worst=g.rate.max(), wrong_sign=g.wrong_sign.mean(), pairs=len(g)) for k, g in Q.groupby(["confirm", "set", "K", "m", "scenario", "test"])]).to_csv(tab / "controls_by_dataset.csv", index=False)
    ct = {}
    for lab, cf in (("main", False), ("confirm", True)):
        z = Q[(Q.confirm == cf) & (Q.set != "milk (cows)")]; ct[lab] = {}
        for K in (2, 3, 5, 10, 20, 30):
            for x in (5, 10, 20):
                w = z[(z.K == K) & (z.m == x)]; r = {f"{sc}|{t}": boot(tb(g), rng) for (sc, t), g in w.groupby(["scenario", "test"])}
                if not r: continue
                L, G = tb(w[(w.scenario == "logratio_actual")]), tb(w[(w.scenario == "actual") & (w.test == "group_t")]); r["gain_logratio"] = boot(L - G, rng); r["wrong_sign"] = {f"{sc}|{t}": float(g.wrong_sign.mean()) for (sc, t), g in w.groupby(["scenario", "test"]) if g.wrong_sign.notna().any()}; r["truths_disagree"] = float(w.truths_disagree.mean()); ct[lab][f"K{K}_m{x}"] = r
    c5 = ct["confirm"].get("K5_m20")
    if c5: ct["criteria"] = dict(C1=c5["logratio_shift|group_logratio"][0] <= .075, C2=c5["gain_logratio"][0] > 0, C3=c5["shift|sample_t"][0] > .15)
    st["controls"] = ct
    if list(__import__("pathlib").Path(a.sim).glob("review_*")):
        V = read(a.sim, "review", ".csv.gz"); V["task"] = V.data + "_" + V.target; V["confirm"] = V.target.isin(["cec", "nitrogen", "urea"]); V["set"] = np.where(V.grouping == "cow", "milk (cows)", V.data); V = V.groupby(["confirm", "set", "task", "pair", "cond", "test", "K"], as_index=False).rate.mean(); V.to_csv(a.results / "review_results.csv.gz", index=False)
        V.groupby(["confirm", "set", "cond", "test", "K"], as_index=False).rate.mean().to_csv(tab / "review_by_dataset.csv", index=False); z = V[(~V.confirm) & (V.set != "milk (cows)")]; st["review"] = {f"{cd}_K{K}": {t: boot(tb(g), rng) for t, g in w.groupby("test")} for (cd, K), w in z[z.cond.isin(["equal_mse", "distinct", "uneven_cr"])].groupby(["cond", "K"])}
        w = V[V.set == "milk (cows)"]; st["wrong_level"] = {f"{c_}_K{K}": float(g.rate.mean()) for (c_, K), g in w[w.cond.isin(["wrong_level", "right_level"])].groupby(["cond", "K"])}
    if list(__import__("pathlib").Path(a.sim).glob("sensitivity_*")):
        V = read(a.sim, "sensitivity", ".csv.gz"); V["task"] = V.data + "_" + V.target; V["set"] = np.where(V.grouping == "cow", "milk (cows)", V.data); V.to_csv(a.results / "sensitivity_results.csv.gz", index=False)
        V = V.groupby(["cond", "K", "test", "set", "task", "pair"], as_index=False)[["rate", "rate01"]].mean(); V.groupby(["cond", "K", "test", "set"], as_index=False)[["rate", "rate01"]].mean().to_csv(tab / "sensitivity_by_dataset.csv", index=False)
        z = V[V.set != "milk (cows)"]; st["sensitivity"] = {f"{cd}_K{K}": {t: dict(rate=float(g.rate.mean()), rate01=float(g.rate01.mean()) if g.rate01.notna().any() else None) for t, g in w.groupby("test")} for (cd, K), w in z.groupby(["cond", "K"])}
    st["hypotheses"] = h; (a.results / "statistics.json").write_text(json.dumps(st, indent=1, default=lambda o: None)); print("ok", len(S), "rows")
if __name__ == "__main__": main()
