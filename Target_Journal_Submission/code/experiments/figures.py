"""Draw all figures from the result tables. No number is typed here."""
import argparse, json, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
from matplotlib.patches import FancyBboxPatch
INK, SUB, GRID = "#191919", "#666666", "#e4e4e4"; COL = dict(sample_signflip="#257de0", group_t="#f47230", moderated_same="#00b894")
NAME = dict(sample_t="Paired t (samples)", sample_signflip="Randomisation test (samples)", sample_bootstrap="Bootstrap (samples)", sample_wilcoxon="Wilcoxon (samples)", f_test="F-test on MSE ratio", pitman="Pitman-Morgan", group_t="t on group means", group_signflip="Sign-flip (groups)", group_bootstrap="Bootstrap (groups)", moderated_same="Moderated group t", moderated_cross="Moderated group t, cross-matrix prior", fixedratio_same="Fixed variance ratio")
SHORT = dict(NAME, sample_signflip="Sample-level randomisation test", group_t="Group-level t-test", moderated_same="Moderated group t-test"); MK = dict(sample_signflip="o", group_t="s", moderated_same="D"); DN = {"mir": "Soil, mid-infrared (projects)", "vis": "Soil, vis-NIR (projects)", "milk": "Milk, NIR (dates)", "milk (cows)": "Milk, NIR (cows)"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": SUB, "axes.labelcolor": INK, "xtick.color": SUB, "ytick.color": SUB, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": .6, "axes.axisbelow": True, "axes.linewidth": .7, "axes.titlesize": 8.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "legend.frameon": False})
def save(f, out, n): [f.savefig(out / f"{n}.{e}", dpi=400 if e == "png" else None, bbox_inches="tight", facecolor="white") for e in ("png", "pdf")]; plt.close(f)
def nominal(ax, x): ax.axhline(5, color=INK, lw=.9, ls=(0, (4, 3)), zorder=1); ax.annotate("nominal 5%", (x, 5), xytext=(0, 3), textcoords="offset points", ha="right", va="bottom", color=SUB, fontsize=7)
def lines(ax, D, tests, scen, x="K"):
    for t in tests:
        g = D[(D.test == t) & (D.scenario == scen)].sort_values(x); ax.plot(g[x], 100 * g["mean"], color=COL[t], lw=1.8, marker=MK[t], ms=5, mec="white", mew=.8, label=SHORT[t], clip_on=False, zorder=3)
def main():
    p = argparse.ArgumentParser(); p.add_argument("--results", type=pathlib.Path); r = p.parse_args().results; out = r / "figures"; out.mkdir(exist_ok=True); T = r / "tables"
    D, R, C = pd.read_csv(T / "rates_by_dataset.csv"), pd.read_csv(T / "rates_by_setting.csv"), pd.read_csv(r / "comparison_components.csv"); ks = sorted(D.K.unique()); tk = [k for k in ks if k not in (3, 4, 8, 15)]
    # 1 design
    f, ax = plt.subplots(figsize=(7.1, 2.3)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 30)
    B = [(0, "1  Train", "8 calibration models\ntuned on training\ngroups only"), (26, "2  Establish the truth", "Predict every sample of\nall unseen groups; mean\nloss difference = truth"), (52, "3  Virtual studies", "Draw K groups with m\nsamples each, 2000 times\nper setting"), (78, "4  Score each test", "How often does it claim\na difference that is\nnot there?")]
    for x, h, b in B: ax.add_patch(FancyBboxPatch((x + .5, 5), 20.5, 20, boxstyle="round,pad=0.3,rounding_size=1.2", fc="#f4f8fe", ec="#257de0", lw=1)); ax.text(x + 2, 21.6, h, weight="bold", color=INK, va="center", fontsize=8.2); ax.text(x + 2, 12.6, b, color=INK, va="center", fontsize=7.4, linespacing=1.4)
    for x in (22, 48, 74): ax.annotate("", (x + 4, 15), (x, 15), arrowprops=dict(arrowstyle="-|>", color=SUB, lw=1.2))
    save(f, out, "Fig1_design")
    # 2 variance structure
    C["d"] = np.where(C.grouping == "cow", "milk (cows)", C.data); o = [d for d in DN if d in set(C.d)]; f, ax = plt.subplots(1, 2, figsize=(7.1, 2.5), sharey=True); rg = np.random.default_rng(0)
    for a, v, l in ((ax[0], "icc", "Intraclass correlation of loss differences"), (ax[1], "reversal", "Groups in which the ranking is reversed (%)")):
        for i, d in enumerate(o): x = C[C.d == d][v] * (100 if v == "reversal" else 1); a.scatter(x, i + rg.uniform(-.24, .24, len(x)), s=9, color="#257de0", alpha=.35, lw=0); a.plot([x.median()] * 2, [i - .34, i + .34], color=INK, lw=1.8)
        a.set_xlabel(l); a.set_yticks(range(len(o)), [DN[d] for d in o]); a.invert_yaxis() if a is ax[0] else None; a.grid(axis="y", visible=False); a.set_xlim(left=0)
    ax[0].set_title("a"); ax[1].set_title("b"); save(f, out, "Fig2_variance_structure")
    # 3 false claims v K
    o3 = [d for d in ("mir", "vis", "milk") if d in set(D.data)]; f, ax = plt.subplots(1, len(o3), figsize=(7.1, 2.6), sharey=True)
    for i, (a, d) in enumerate(zip(np.atleast_1d(ax), o3)): lines(a, D[(D.data == d) & (D.m == 20)], ["sample_signflip", "group_t", "moderated_same"], "shift"); a.set_title(f"{'abc'[i]}  {DN[d]}"); nominal(a, ks[-1]); a.set_xlabel("Groups in the test set, K"); a.set_ylim(0); a.set_xscale("log"); a.set_xticks(tk, tk); a.minorticks_off()
    np.atleast_1d(ax)[0].set_ylabel("False claims (%)"); h, l = np.atleast_1d(ax)[0].get_legend_handles_labels(); f.legend(h, l, loc="upper center", bbox_to_anchor=(.5, 1.08), ncol=3); save(f, out, "Fig3_false_claims")
    # 4 all tests at K=5 m=20
    q = R[(R.K == 5) & (R.m == 20)]; ts = [t for t in NAME if t in set(q.test) and not t.startswith("fixed") and t != "moderated_cross"]; f, a = plt.subplots(figsize=(5.4, 3))
    for sc, mk, dy, fc in (("shift", "o", -.13, "#257de0"), ("swap", "o", .13, "white")):
        for i, t in enumerate(ts):
            g = q[(q.test == t) & (q.scenario == sc)]
            if len(g): g = g.iloc[0]; a.plot([100 * g.lo, 100 * g.hi], [i + dy] * 2, color="#257de0", lw=1.4); a.plot(100 * g["mean"], i + dy, mk, ms=5.5, mfc=fc, mec="#257de0", mew=1.3, label={"shift": "Null 1: shifted to the true difference", "swap": "Null 2: labels swapped by group"}[sc] if t == "sample_t" else None)
    a.axvline(5, color=INK, lw=.9, ls=(0, (4, 3))); a.set_yticks(range(len(ts)), [NAME[t] for t in ts]); a.invert_yaxis(); a.set_xlim(0); a.set_xlabel("False claims at nominal 5% (%)"); a.grid(axis="y", visible=False); a.legend(loc="upper center", bbox_to_anchor=(.35, 1.2), ncol=1, fontsize=7.2); save(f, out, "Fig4_all_tests")
    # 5 few groups: error and power
    f, ax = plt.subplots(1, 2, figsize=(7.1, 2.6)); w = R[(R.m == 10) & (R.K <= 10)]
    for a, sc, t, yl in ((ax[0], "shift", "a", "False claims (%)"), (ax[1], "actual", "b", "Real differences detected (%)")): lines(a, w, ["group_t", "moderated_same"], sc); a.set_title(t); a.set_ylabel(yl); a.set_xlabel("Groups in the test set, K"); a.set_ylim(0); a.set_xticks([2, 3, 4, 5, 8, 10])
    ax[0].set_ylim(0, max(12, ax[0].get_ylim()[1])); nominal(ax[0], 10); h, l = ax[0].get_legend_handles_labels(); f.legend(h, l, loc="upper center", bbox_to_anchor=(.5, 1.08), ncol=2); f.subplots_adjust(wspace=.28); save(f, out, "Fig5_few_groups")
    # 6 same 100 samples
    f, a = plt.subplots(figsize=(3.6, 2.6)); P = [(5, 20), (10, 10), (20, 5)]
    for t in ("group_t", "moderated_same"): a.plot(range(3), [100 * R[(R.K == K) & (R.m == m) & (R.test == t) & (R.scenario == "actual")]["mean"].iloc[0] for K, m in P], color=COL[t], lw=1.8, marker=MK[t], ms=5.5, mec="white", mew=.8, label=SHORT[t])
    a.set_xticks(range(3), [f"{K} groups\n× {m}" for K, m in P]); a.set_ylabel("Real differences detected (%)"); a.set_ylim(0); a.set_xlim(-.25, 2.25); a.legend(loc="lower right", fontsize=7); save(f, out, "Fig6_allocation"); print("figures ok")
if __name__ == "__main__": main()
