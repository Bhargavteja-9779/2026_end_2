"""Does the better model stay the same when the models are trained again on other projects? Uses the stored predictions (exploratory).
For each pair and property: sign of the true difference (mean over groups) in the three training seeds, for both criteria."""
import argparse, collections, itertools, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from simulate import load
p = argparse.ArgumentParser(); p.add_argument("--pred", default=str(ROOT / "data/predictions")); p.add_argument("--results", default=str(ROOT.parent / "results")); a = p.parse_args(); M, G = collections.defaultdict(list), collections.defaultdict(list); KU = []; W = []
for f in sorted(f for f in pathlib.Path(a.pred).glob("*.npz") if f.name.startswith(("mir_", "vis_", "milk_"))):      # first study only
    E, gi, size, start, names = load(a.pred, f.stem, None); gm = np.array([np.bincount(gi, e ** 2) / size for e in E]); d, t, s = f.stem.split("_"); KU += [dict(data=d, target=t, model=n, excess_kurtosis=float(((e - e.mean()) ** 4).mean() / e.var() ** 2 - 3)) for n, e in zip(names, E)]
    sw = np.array([(e ** 2).mean() for e in E])
    for i, j in itertools.combinations(range(len(names)), 2): W.append(np.sign(sw[i] - sw[j]) != np.sign(gm[i].mean() - gm[j].mean())); M[d, t, f"{names[i]}|{names[j]}"].append(np.log(gm[i].mean() / gm[j].mean()) / 2); G[d, t, f"{names[i]}|{names[j]}"].append(np.log(gm[i] / gm[j]).mean() / 2)
R = pd.DataFrame([dict(data=k[0], target=k[1], pair=k[2], same_mse=len({np.sign(x) for x in M[k]}) == 1, same_ratio=len({np.sign(x) for x in G[k]}) == 1, log_rmse_ratio=np.mean(M[k]), spread=np.std(M[k], ddof=1) if len(M[k]) > 1 else np.nan) for k in M]); R.to_csv(pathlib.Path(a.results) / "tables/seed_ranking.csv", index=False)
o = {d: dict(same_mse=float(g.same_mse.mean()), same_ratio=float(g.same_ratio.mean()), pairs=len(g)) for d, g in R.groupby("data")}; o["soil"] = dict(same_mse=float(R[R.data != "milk"].same_mse.mean()), same_ratio=float(R[R.data != "milk"].same_ratio.mean()), pairs=int((R.data != "milk").sum())); K = pd.DataFrame(KU); K.to_csv(pathlib.Path(a.results) / "tables/kurtosis.csv", index=False); o["kurtosis"] = dict(median=float(K.excess_kurtosis.median()), q10=float(K.excess_kurtosis.quantile(.1)), q90=float(K.excess_kurtosis.quantile(.9))); o["weighting_disagree"] = float(np.mean(W)); (pathlib.Path(a.results) / "seed_ranking.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o))
