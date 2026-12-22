"""Priors for the moderated test. 'same' = other targets of the same matrix; 'cross' = the other matrix only.
The evaluated target never contributes to its own prior."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import pandas as pd
from src.comparison import prior_from_moments
def main(sim=ROOT / "data/sim"):
    sim = pathlib.Path(sim); T = {f.stem[8:]: pd.read_csv(f) for f in sorted(sim.glob("moments_*.csv"))}; out = {}
    key = lambda t: (("milk" if t.startswith("milk") else "soil"), "_".join(t.split("@")[0].split("_")[:2]), t.split("@")[1] if "@" in t else "")
    for t in T:
        mat, tgt, grp = key(t); same = [u for u in T if key(u)[0] == mat and key(u)[1] != tgt and key(u)[2] == grp]; cross = [u for u in T if key(u)[0] != mat and "@" not in u]; out[t] = {}
        for name, src in (("same", same), ("cross", cross)):
            if not src: continue
            M = pd.concat([T[u] for u in src]); out[t][name] = {f"{K}_{m}": prior_from_moments(g.m1, g.m2, K) for (K, m), g in M.groupby(["K", "m"])}
        out[t]["sources"] = dict(same=same, cross=cross)
    src = {t: v.pop("sources") for t, v in out.items()}; (sim / "priors.json").write_text(json.dumps(out, indent=1)); (sim / "prior_sources.json").write_text(json.dumps(src, indent=1)); print("priors for", len(out), "tasks")
if __name__ == "__main__": main(*sys.argv[1:])
