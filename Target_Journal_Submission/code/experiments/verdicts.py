"""How often does a significant sample-level result stay significant at group level? K=5, m=20, original data (exploratory).
Also: how large a true RMSE ratio is found, for the log-ratio test, by number of groups."""
import argparse, itertools, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from src import comparison as c
from simulate import load, rng_for
p = argparse.ArgumentParser(); p.add_argument("--pred", default=str(ROOT / "data/predictions")); p.add_argument("--results", default=str(ROOT.parent / "results")); p.add_argument("--B", type=int, default=1000); a = p.parse_args(); rows, eff = [], []
for f in sorted(f for f in pathlib.Path(a.pred).glob("*.npz") if f.name.startswith(("mir_", "vis_", "milk_"))):      # first study only
    E, gi, size, start, names = load(a.pred, f.stem, None); L = E ** 2; d, t, s = f.stem.split("_"); r = rng_for(f.stem, None, 5, 20, "verdicts"); gm = np.array([np.bincount(gi, e) / size for e in L]); X5 = L[:, c.draw(start, size, a.B, 5, 20, r)]; XM = {K: np.log(L[:, c.draw(start, size, a.B, K, 20, r)].mean(3) + 1e-12) for K in (3, 5, 10, 20)}
    for i, j in itertools.combinations(range(len(names)), 2):
        D = X5[i] - X5[j]; ps = c.sample_t(D) < .05; pl = c.group_t(np.log(X5[i].mean(2) / X5[j].mean(2))[:, :, None]) < .05; pg = c.group_t(D) < .05; b = np.sign(D.mean((1, 2))) != np.sign((gm[i] - gm[j]).mean())
        rows.append(dict(data=d, target=t, seed=s, pair=f"{names[i]}|{names[j]}", sample=ps.mean(), both_log=(ps & pl).mean(), both_group=(ps & pg).mean(), log_only=(pl & ~ps).mean(), wrong_given=(ps & b).mean()))
        ratio = np.exp(abs(np.log(gm[i] / gm[j]).mean()) / 2); eff += [dict(data=d, target=t, pair=rows[-1]["pair"], K=K, ratio=ratio, found=(c.group_t((v[i] - v[j])[:, :, None]) < .05).mean()) for K, v in XM.items()]
q, e = pd.DataFrame(rows), pd.DataFrame(eff); R = pathlib.Path(a.results); q.to_csv(R / "verdicts.csv", index=False); e["bin"] = pd.cut(e.ratio, [1, 1.05, 1.1, 1.2, 1.5, 99], labels=["1.00-1.05", "1.05-1.10", "1.10-1.20", "1.20-1.50", "above 1.50"]); t = e.groupby(["bin", "K"], observed=True).found.agg(["mean", "size"]).reset_index(); t.to_csv(R / "tables/detectable_ratio.csv", index=False)
o = dict(survive_log=q.both_log.sum() / q["sample"].sum(), survive_group=q.both_group.sum() / q["sample"].sum(), sample_rate=q["sample"].mean(), log_only=q.log_only.mean(), wrong_among_significant=q.wrong_given.sum() / q["sample"].sum()); (R / "verdicts.json").write_text(json.dumps({k: float(v) for k, v in o.items()}, indent=1)); print(o); print(t.pivot(index="bin", columns="K", values="mean").mul(100).round(0).to_string(), t.groupby("bin", observed=True)["size"].first().to_dict())
