"""Does the planning formula (noncentral t with the measured spread between groups) agree with the virtual studies? Writes ../results/planning_check.json"""
import json, pathlib
import numpy as np, pandas as pd
from scipy import stats
R = pathlib.Path(__file__).resolve().parents[2] / "results"
s = pd.read_csv(R / "between_group_spread.csv"); d = pd.read_csv(R / "extension_results.csv.gz"); d["pair"] = d.A + "|" + d.B
a = d[(d.scenario == "actual") & (((d.test == "ratio_t") & (d.m.eq(20) | d.data.eq("icraf"))) | ((d.test == "group_t") & d.data.isin(["urine", "sers532", "sers633"]) & d.m.eq(10)))].merge(s, on=["data", "target", "seed", "pair"])
def power(e, sd, K): t = stats.t.ppf(.975, K - 1); n = e / sd * np.sqrt(K); x = stats.nct.sf(t, K - 1, n) + stats.nct.cdf(-t, K - 1, n); return np.where(np.isnan(x), 1., x)   # nct returns nan only for extreme effects, where power is 1
a["pred"] = power(a.effect.values, a.sd.values, a.K.values); o = {f"{k}|{K}": dict(formula=float(g.pred.mean()), studies=float(g.rate.mean()), mean_abs_difference=float((g.pred - g.rate).abs().mean()), n=len(g)) for (k, K), g in a.groupby(["kind", "K"])}
z = a[a.pred.between(.7, .9) & (a.kind == "reg")]; o["reg_planned_70_90"] = dict(formula=float(z.pred.mean()), studies=float(z.rate.mean()), n=len(z)); (R / "planning_check.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o))
