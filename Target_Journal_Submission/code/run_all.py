"""Reproduce the study.
python run_all.py --mode quick|full [--raw-ossl ossl.parquet --raw-milk data_table.csv --raw-urine DIR --raw-sers DIR --raw-tissue DIR --raw-oes DIR] [--workers N] [--from data|train|simulate|analyse]
quick: small training sets and few virtual studies, written to data/quick and ../results/quick; checks the pipeline only.
full : the complete experiment. Existing outputs of a finished stage are reused; delete them to recompute."""
import argparse, os, pathlib, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parent
TASKS = [("mir", "oc"), ("mir", "clay"), ("mir", "ph"), ("vis", "tc"), ("milk", "fat"), ("milk", "protein"), ("milk", "lactose")]; CONFIRM = [("mir", "cec"), ("mir", "nitrogen"), ("milk", "urea")]; SEEDS = (11, 22, 33); STAGES = ["data", "train", "simulate", "analyse"]
REG = [("afsis", "tc"), ("afsis", "clay"), ("afsis", "ph"), ("icraf", "clay"), ("icraf", "ph"), ("icraf", "cec")]; CLS = [("urine", "diabetes"), ("sers532", "stroke"), ("sers633", "stroke"), ("tissue", "cancer"), ("oes", "neoplasia")]
ENV = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONWARNINGS="ignore")

def pool(cmds, workers, logs):
    logs.mkdir(parents=True, exist_ok=True)
    def one(nc):
        with open(logs / f"{nc[0]}.log", "w") as f: return nc[0], subprocess.run([sys.executable, *map(str, nc[1])], cwd=ROOT, env=ENV, stdout=f, stderr=subprocess.STDOUT).returncode
    with ThreadPoolExecutor(workers) as p: bad = [n for n, r in p.map(one, cmds) if r]
    if bad: sys.exit(f"failed: {bad}; see {logs}")

def extension(a, run, seeds, pred, sim, res, logs, q, B, first):
    reg, cls = [(d, t, s) for d, t in REG for s in seeds], [(d, t, s) for d, t in CLS for s in seeds]; tn = lambda x: "_".join(map(str, x)); qk = ["--quick"] if q else []
    if "train" in run: pool([(f"ext_{tn(x)}", ["experiments/classify.py", "--data", x[0], "--seed", x[2], "--out", pred] + qk) for x in cls if not (pred / f"{tn(x)}.npz").exists()] + [(f"ext_{tn(x)}", ["experiments/train.py", "--data", x[0], "--target", x[1], "--seed", x[2], "--out", pred] + qk) for x in reg if not (pred / f"{tn(x)}.npz").exists()], a.workers, logs)
    if "simulate" in run: pool([(f"extension_{n}{'@' + g if g else ''}", ["experiments/extension.py", k, "--task", n, "--pred", pred, "--out", sim, "--B", B] + (["--group", g] if g else [])) for k, n, g in [("cls", tn(x), None) for x in cls if x[0] != "oes"] + [("reg", tn(x), None) for x in reg] + [("reg", n, None) for n in first] + [("reg", n, "cow") for n in first if n.startswith("milk")] if not (sim / f"extension_{n}{'@' + g if g else ''}.csv.gz").exists()], a.workers, logs)
    if "analyse" in run:
        pool([("extension_analysis", ["experiments/extension_analysis.py", "--sim", sim, "--pred", pred, "--results", res])], 1, logs)
        if not q:                                                        # these read the full predictions
            pool([(x, [f"experiments/{x}.py"]) for x in ("mse_candidates", "planning_check", "planning_classes", "leakage_audit_extension", "extension_checks", "distinct_soil", "replication", "planning_corrected", "design_effect", "whole_data", "dense_maps", "matrix_effects", "dense_maps_check", "auc", "auc_check", "spectral_correlation", "class_rates", "class_rates_check", "make_workbook")], 1, logs); pool([("figures_extension", ["experiments/figures_extension.py", "--results", res])], 1, logs)

def main():
    p = argparse.ArgumentParser(); p.add_argument("--mode", choices=["quick", "full"], default="quick"); p.add_argument("--raw-ossl"); p.add_argument("--raw-milk"); p.add_argument("--raw-urine", help="folder with raw.tsv and meta.tsv"); p.add_argument("--raw-sers", help="folder with the unpacked archive"); p.add_argument("--raw-tissue", help="folder with the unpacked archive"); p.add_argument("--raw-oes", help="folder with the downloaded files"); p.add_argument("--first-study-only", action="store_true"); p.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1)); p.add_argument("--from", dest="first", choices=STAGES, default="data"); a = p.parse_args()
    q = a.mode == "quick"; base = ROOT / ("data/quick" if q else "data"); pred, sim = base / "predictions", base / "sim"; res = ROOT.parent / "results" / ("quick" if q else ""); logs = res / "experiment_logs"; run = STAGES[STAGES.index(a.first):]; seeds = SEEDS[:1] if q else SEEDS; B = 200 if q else 2000
    if "data" in run and not (ROOT / "data/processed/milk.npz").exists():
        if not (a.raw_ossl and a.raw_milk): sys.exit("processed data missing: give --raw-ossl and --raw-milk (see README)")
        pool([("data", ["-m", "src.data", a.raw_ossl, a.raw_milk, ROOT / "data/processed"])], 1, logs)
    if "data" in run and not a.first_study_only and not (ROOT / "data/processed/sers633.npz").exists():
        if not (a.raw_ossl and a.raw_urine and a.raw_sers): sys.exit("extension data missing: give --raw-ossl, --raw-urine and --raw-sers, or --first-study-only (see README)")
        o = ROOT / "data/processed"; u = pathlib.Path(a.raw_urine).resolve(); pool([("data_soil", ["-m", "src.extra_data", "soil", pathlib.Path(a.raw_ossl).resolve(), o]), ("data_urine", ["-m", "src.extra_data", "urine", u / "raw.tsv", u / "meta.tsv", o]), ("data_sers", ["-m", "src.extra_data", "stroke", pathlib.Path(a.raw_sers).resolve(), o])], a.workers, logs)
    if "data" in run and not a.first_study_only and not (ROOT / "data/processed/tissue.npz").exists():
        if not a.raw_tissue: sys.exit("tissue data missing: give --raw-tissue, or --first-study-only (see README)")
        pool([("data_tissue", ["-m", "src.extra_data", "tissue", pathlib.Path(a.raw_tissue).resolve(), ROOT / "data/processed"])], 1, logs)
    if "data" in run and not a.first_study_only and not (ROOT / "data/processed/oes.npz").exists():
        if not a.raw_oes: sys.exit("oesophagus data missing: give --raw-oes, or --first-study-only (see README)")
        pool([("data_oes", ["-m", "src.extra_data", "oes", pathlib.Path(a.raw_oes).resolve(), ROOT / "data/processed"])], 1, logs)
    names = [f"{d}_{t}_{s}" for d, t in TASKS for s in seeds]; extra = [f"{d}_{t}_{s}" for d, t in CONFIRM for s in seeds]; alln = names + extra
    if "train" in run: pool([(f"train_{n}", ["experiments/train.py", "--data", n.split("_")[0], "--target", n.split("_")[1], "--seed", n.split("_")[2], "--out", pred] + (["--quick"] if q else [])) for n in alln if not (pred / f"{n}.npz").exists()], a.workers, logs)
    if "train" in run:
        while any((pred / f"{n}.claim").exists() and not (pred / f"{n}.npz").exists() for n in alln): time.sleep(5)      # another worker is still training
        missing = [n for n in alln if not (pred / f"{n}.npz").exists()]
        if missing: sys.exit(f"training outputs missing: {missing}")
    tasks = [(n, None) for n in names] + ([] if q else [(n, "cow") for n in names if n.startswith("milk")])
    if "simulate" in run:
        f = lambda st, n, g: (f"{st}_{n}{'@' + g if g else ''}", ["experiments/simulate.py", st, "--task", n, "--pred", pred, "--out", sim, "--priors", sim / "priors.json", "--B", B] + (["--group", g] if g else []))
        tag = lambda n, g: n + (f"@{g}" if g else "")
        pool([f("moments", n, g) for n, g in tasks if not (sim / f"moments_{tag(n, g)}.csv").exists()], a.workers, logs); pool([("priors", ["experiments/priors.py", sim])], 1, logs)
        pool([f("studies", n, g) for n, g in tasks if not (sim / f"studies_{tag(n, g)}.csv.gz").exists()], a.workers, logs)
        ct = tasks + [(n, None) for n in extra] + ([] if q else [(n, "cow") for n in extra if n.startswith("milk")])
        pool([(f"controls_{tag(n, g)}", ["experiments/controls.py", "--task", n, "--pred", pred, "--out", sim, "--B", B] + (["--group", g] if g else [])) for n, g in ct if not (sim / f"controls_{tag(n, g)}.csv.gz").exists()], a.workers, logs)
        pool([(f"sensitivity_{tag(n, g)}", ["experiments/sensitivity.py", "--task", n, "--pred", pred, "--out", sim, "--B", B] + (["--group", g] if g else [])) for n, g in ct if not (sim / f"sensitivity_{tag(n, g)}.csv.gz").exists()], a.workers, logs)
        pool([(f"review_{tag(n, g)}", ["experiments/review_checks.py", "--task", n, "--pred", pred, "--out", sim, "--B", B] + (["--group", g] if g else [])) for n, g in ct if not (sim / f"review_{tag(n, g)}.csv.gz").exists()], a.workers, logs)
    if "analyse" in run: pool([("analyse", ["experiments/analyse.py", "--pred", pred, "--sim", sim, "--results", res]), ("verdicts", ["experiments/verdicts.py", "--pred", pred, "--results", res, "--B", 1000]), ("seed_ranking", ["experiments/seed_ranking.py", "--pred", pred, "--results", res]), ("worked_example", ["experiments/worked_example.py", "--pred", pred, "--results", res])] + ([] if q else [("narrow_grids", ["experiments/narrow_grids.py", "--results", res]), ("pls_components", ["experiments/pls_components.py"])]), 1, logs); pool([("figures", ["experiments/figures.py", "--results", res])], 1, logs)
    if not a.first_study_only: extension(a, run, seeds, pred, sim, res, logs, q, B, alln)
    print("done:", a.mode, "->", res)
if __name__ == "__main__": main()
