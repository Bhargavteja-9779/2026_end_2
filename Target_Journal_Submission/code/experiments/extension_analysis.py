"""Summarise the extension study and judge criteria E1-E6. python experiments/extension_analysis.py --sim data/sim --pred data/predictions --results ../results"""
import argparse, itertools, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from scipy import stats
REGS, CLSS, SEEDS = {"afsis": ("tc", "clay", "ph"), "icraf": ("clay", "ph", "cec")}, {"urine": ("diabetes",), "sers532": ("stroke",), "sers633": ("stroke",)}, (11, 22, 33)
SECOND = {"tissue": ("cancer",)}      # second extension: reported on its own, never pooled into the criteria of the first
FIRST = dict(mir=("oc", "clay", "ph", "cec", "nitrogen"), vis=("tc",), milk=("fat", "protein", "lactose", "urea"), cow=("fat", "protein", "lactose", "urea"))   # the two-scale rule applied to the first study
SOURCE = dict(cow="cow", afsis="afsis", icraf="icraf", urine="urine", sers532="sers", sers633="sers", tissue="tissue", mir="mir", vis="vis", milk="milk")

def ci(d, col="rate", B=2000, seed=0):
    """Mean over pairs and targets with a 95% interval from resampling both (targets only if there are at least two)."""
    M = d.groupby(["unit", "pair"])[col].mean().unstack().to_numpy(); r = np.random.default_rng(seed); n, p = M.shape
    b = [np.nanmean(M[r.integers(n, size=n)][:, r.integers(p, size=p)]) for _ in range(B)]; return [float(np.nanmean(M)), *map(float, np.nanpercentile(b, [2.5, 97.5]))]

def needed(effect, sd, power=.8):
    """Smallest number of groups at which a two-sided 5% one-sample t-test reaches the power."""
    for K in range(2, 2001):
        t = stats.t.ppf(.975, K - 1); nc = effect / sd * np.sqrt(K)
        if stats.nct.sf(t, K - 1, nc) + stats.nct.cdf(-t, K - 1, nc) >= power: return K
    return None

def spread(pred, sims):
    """Between-group standard deviation of q = ln(RMSEP ratio) with 20 (5 for ICRAF-ISRIC) samples per group, and of the
    per-patient difference in error rate with 10 spectra per patient."""
    from extension import load, pick
    rows = []
    for data, target, kind in sims:
        for s in SEEDS:
            f = pathlib.Path(pred) / f"{data}_{target}_{s}.npz"
            if not f.exists(): continue
            m = 4 if data == "tissue" else 10 if kind == "cls" else 5 if data == "icraf" else 20; E, gi, size, start, names = load(pred, f.stem, 4 if data == "tissue" else 8 if kind == "cls" else 5 if data == "icraf" else 10); r = np.random.default_rng(s); W = (np.abs(E) > .5).astype(float) if kind == "cls" else E ** 2; X = W[:, pick(start, size, 400, 25, m, r)].mean(3).reshape(len(names), -1)
            for i, j in itertools.combinations(range(len(names)), 2):
                q = X[i] - X[j] if kind == "cls" else .5 * np.log((X[i] + 1e-12) / (X[j] + 1e-12)); rows.append(dict(kind=kind, data=data, target=target, seed=s, pair=f"{names[i]}|{names[j]}", sd=q.std(ddof=1), effect=abs(q.mean())))
    return pd.DataFrame(rows)

def main():
    p = argparse.ArgumentParser(); p.add_argument("--sim", type=pathlib.Path, default=ROOT / "data/sim"); p.add_argument("--pred", type=pathlib.Path, default=ROOT / "data/predictions"); p.add_argument("--results", type=pathlib.Path, default=ROOT.parent / "results"); a = p.parse_args(); out = {}; raw = []; comp = []
    for data, targets in {**FIRST, **REGS, **CLSS, **SECOND}.items():
        for t, s in itertools.product(targets, SEEDS):
            tag = f"{data}_{t}_{s}" if data != "cow" else f"milk_{t}_{s}@cow"; f = a.sim / f"extension_{tag}.csv.gz"
            if f.exists(): raw.append(pd.read_csv(f).assign(data=data, target=t, seed=s)); comp.append(pd.read_csv(a.sim / f"extcomp_{tag}.csv").assign(data=data, target=t, seed=s))
    d, c = pd.concat(raw), pd.concat(comp)
    for x in (d, c): x["pair"] = x.A + "|" + x.B; x["unit"] = x.data + "_" + x.target; x["source"] = x.data.map(SOURCE)
    d.drop(columns=["unit", "pair"]).to_csv(a.results / "extension_results.csv.gz", index=False); c.drop(columns=["unit", "pair"]).to_csv(a.results / "extension_components.csv", index=False)
    R = {}; g = {}
    for (src, K, m, sc, t), x in d.groupby(["source", "K", "m", "scenario", "test"]): g[(src, K, m, sc, t)] = ci(x); R.setdefault(src, {}).setdefault(f"K{K}_m{m}", {})[f"{sc}|{t}"] = g[(src, K, m, sc, t)]
    reg = d[((d.data == "afsis") & (d.m == 20)) | ((d.data == "icraf") & (d.m == 5))]; first = d[d.data.isin(("mir", "vis", "milk"))]; R["first"] = {f"K{K}_m{m}": {f"{sc}|{t}": ci(x) for (sc, t), x in y.groupby(["scenario", "test"])} for (K, m), y in first.groupby(["K", "m"])}; R["soil_new"] = {f"K{K}": {f"{sc}|{t}": ci(x) for (sc, t), x in y.groupby(["scenario", "test"])} for K, y in reg.groupby("K")}
    raman = d[d.data.isin(CLSS)]; R["raman_all"] = {f"K{K}_m{m}": {f"{sc}|{t}": ci(x) for (sc, t), x in y.groupby(["scenario", "test"])} for (K, m), y in raman.groupby(["K", "m"])}
    wr = d[d.scenario == "actual"].groupby(["source", "K", "m", "test"]).wrong_sign.mean(); out["wrong_sign"] = {"|".join(map(str, k)): float(v) for k, v in wr.items()}
    out["rates"] = R; n5 = R["soil_new"]["K5"]; get = lambda s, k: R[s]["K20_m10"][k]
    out["criteria"] = dict(E1=dict(value=g[("afsis", 5, 20, "shift", "sample_t")], met=g[("afsis", 5, 20, "shift", "sample_t")][0] > .15), E2=dict(value=n5["shift|ratio_t"], met=n5["shift|ratio_t"][0] <= .075), E3=dict(equal_mse=n5["equal_mse|two_scale"], equal_ratio=n5["equal_ratio|two_scale"], met=max(n5["equal_mse|two_scale"][0], n5["equal_ratio|two_scale"][0]) <= .075),
        E4=dict(two_scale=n5["actual|two_scale"], group_t=n5["actual|group_t"], share=n5["actual|two_scale"][0] / n5["actual|group_t"][0], met=n5["actual|two_scale"][0] >= .8 * n5["actual|group_t"][0]), E5=dict(urine=get("urine", "balanced|mcnemar"), sers=get("sers", "balanced|mcnemar"), met=min(get("urine", "balanced|mcnemar")[0], get("sers", "balanced|mcnemar")[0]) > .15), E6=dict(urine=get("urine", "balanced|group_t"), sers=get("sers", "balanced|group_t"), all=R["raman_all"]["K20_m10"]["balanced|group_t"], met=R["raman_all"]["K20_m10"]["balanced|group_t"][0] <= .075))
    b = R["tissue"]["K20_m4"]; out["criteria_second"] = dict(F1=dict(value=b["balanced|mcnemar"], met=b["balanced|mcnemar"][0] > .075), F2=dict(value=b["balanced|group_t"], met=b["balanced|group_t"][0] <= .075))
    out["icc_median"] = c.groupby("source").icc.median().to_dict(); out["groups"] = c.groupby("source")["groups"].agg(["min", "max"]).to_dict("index"); cl = c[c.data.isin(CLSS)]; out["pairs_without_balanced_population"] = [int(cl.effective_groups.isna().sum()), len(cl)]; out["effective_group_share_median"] = float((cl.effective_groups / cl.groups).median())
    sims = [("mir", t, "reg") for t in ("oc", "clay", "ph", "cec", "nitrogen")] + [("vis", "tc", "reg")] + [("milk", t, "reg") for t in ("fat", "protein", "lactose", "urea")] + [(k, t, "reg") for k, v in REGS.items() for t in v] + [(k, t, "cls") for k, v in {**CLSS, **SECOND}.items() for t in v]
    s = spread(a.pred, sims); s.to_csv(a.results / "between_group_spread.csv", index=False); s["source"] = s.data.map(SOURCE); plan = {}
    for src, x in s.groupby("source"):
        q = x.sd.quantile([.25, .5, .75]).tolist(); eff = (.05, .10, .15, .20) if x.kind.iloc[0] == "cls" else (.05, .10, .20, .30); plan[src] = dict(kind=x.kind.iloc[0], sd_quartiles=q, groups_needed={str(e): [needed(e if x.kind.iloc[0] == "cls" else -np.log(1 - e), v) for v in q] for e in eff})
    out["planning"] = plan; mods = []
    for data, targets in {**REGS, **CLSS, **SECOND}.items():
        for t, sd in itertools.product(targets, SEEDS):
            f = a.pred / f"{data}_{t}_{sd}.json"
            if f.exists():
                j = json.loads(f.read_text()); mods += [dict(data=data, target=t, seed=sd, model=k, n=j.get("n_test", j.get("n")), groups=j.get("test_groups", j.get("groups")), **{q: v[q] for q in ("rmsep", "r2", "accuracy", "balanced_accuracy") if q in v}) for k, v in j["models"].items()]
    pd.DataFrame(mods).to_csv(a.results / "extension_models.csv", index=False); (a.results / "extension.json").write_text(json.dumps(out, indent=1)); print(json.dumps([out["criteria"], out["criteria_second"]], indent=1)); print(json.dumps({k: out[k] for k in ("icc_median", "groups", "pairs_without_balanced_population", "effective_group_share_median", "planning")}))
if __name__ == "__main__": main()
