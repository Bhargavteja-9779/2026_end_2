"""Compare the main result with the first complete run, which used narrower tuning ranges (kept in data/sim_v1_narrow_grids)."""
import argparse, json, pathlib
import pandas as pd
ROOT = pathlib.Path(__file__).resolve().parents[1]; p = argparse.ArgumentParser(); p.add_argument("--results", default=str(ROOT.parent / "results")); a = p.parse_args()
def read(d): return {f.name.split("studies_")[1].split(".")[0]: pd.read_csv(f).query("K == 5 and m == 20 and test == 'sample_t' and scenario == 'shift'").rate.mean() for f in sorted((ROOT / d).glob("studies_*")) if "@" not in f.name}
x, y = read("data/sim_v1_narrow_grids"), read("data/sim"); c = sorted(set(x) & set(y))
if c: (pathlib.Path(a.results) / "narrow_grids.json").write_text(json.dumps(dict(narrow=float(pd.Series([x[k] for k in c]).mean()), wide=float(pd.Series([y[k] for k in c]).mean()), tasks=len(c), setting="sample_t, null 1, K=5, m=20"), indent=1))
