"""Draw all figures from the result tables. No number is typed here."""
import argparse, json, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
from matplotlib.patches import FancyBboxPatch
INK, SUB, GRID = "#191919", "#666666", "#e4e4e4"; COL = dict(sample_signflip="#257de0", group_t="#f47230", moderated_same="#00b894", group_logratio="#6a3fb5", iid="#8a8a8a", sample_t="#257de0")
NAME = dict(sample_t="Paired t (samples)", sample_signflip="Randomisation test (samples)", sample_bootstrap="Bootstrap (samples)", sample_wilcoxon="Wilcoxon (samples)", f_test="F-test on MSE ratio", pitman="Pitman-Morgan", group_t="t on group means", group_signflip="Sign-flip (groups)", group_bootstrap="Bootstrap (groups)", moderated_same="Moderated group t", moderated_cross="Moderated group t, cross-matrix prior", fixedratio_same="Fixed variance ratio", group_logratio="t on error ratios (groups)")
SHORT = dict(NAME, sample_signflip="Sample-level randomisation test", group_t="t-test on group means", moderated_same="Moderated t-test (groups)", group_logratio="t-test on error ratios (groups)", sample_t="Paired t-test, grouped samples", iid="Paired t-test, ungrouped samples (control)"); MK = dict(group_logratio="^", iid="v", sample_t="o", sample_signflip="o", group_t="s", moderated_same="D"); DN = {"mir": "Soil, mid-infrared (projects)", "vis": "Soil, vis-NIR (projects)", "milk": "Milk, NIR (dates)", "milk (cows)": "Milk, NIR (cows)"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": SUB, "axes.labelcolor": INK, "xtick.color": SUB, "ytick.color": SUB, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": .6, "axes.axisbelow": True, "axes.linewidth": .7, "axes.titlesize": 8.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "legend.frameon": False})
def save(f, out, n): [f.savefig(out / f"{n}.{e}", dpi=400 if e == "png" else None, bbox_inches="tight", facecolor="white") for e in ("png", "pdf")]; plt.close(f)
def nominal(ax, x): ax.axhline(5, color=INK, lw=.9, ls=(0, (4, 3)), zorder=1); ax.annotate("nominal 5%", (x, 5), xytext=(0, -4), textcoords="offset points", ha="right", va="top", color=SUB, fontsize=7)
def lines(ax, D, tests, scen, x="K"):
    for t in tests:
        g = D[(D.test == t) & (D.scenario == scen)].sort_values(x); ax.plot(g[x], 100 * g["mean"], color=COL[t], lw=1.8, marker=MK[t], ms=5, mec="white", mew=.8, label=SHORT[t], clip_on=False, zorder=3)
def main():
    p = argparse.ArgumentParser(); p.add_argument("--results", type=pathlib.Path); r = p.parse_args().results; out = r / "figures"; out.mkdir(exist_ok=True); T = r / "tables"
    D, R, C = pd.read_csv(T / "rates_by_dataset.csv"), pd.read_csv(T / "rates_by_setting.csv"), pd.read_csv(r / "comparison_components.csv"); ks = sorted(D.K.unique()); tk = [k for k in ks if k not in (3, 4, 8, 15)]
    # 1 design
    f, ax = plt.subplots(figsize=(7.1, 1.9)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 30)
    B = [(0, "1  Train", "8 calibration\nmodels, tuned on\ntraining groups"), (26, "2  Find the truth", "Mean loss difference\nover all samples of\nall unseen groups"), (52, "3  Virtual studies", "Draw K groups of m\nsamples, 2000 times\nper setting"), (78, "4  Score tests", "How often is a\ndifference claimed\nthat is not there?")]
    for x, h, b in B: ax.add_patch(FancyBboxPatch((x + .5, 5), 20.5, 20, boxstyle="round,pad=0.3,rounding_size=1.2", fc="#f4f8fe", ec="#257de0", lw=1)); ax.text(x + 2, 21.6, h, weight="bold", color=INK, va="center", fontsize=7.4); ax.text(x + 2, 12.6, b, color=INK, va="center", fontsize=6.6, linespacing=1.4)
    for x in (22, 48, 74): ax.annotate("", (x + 4, 15), (x, 15), arrowprops=dict(arrowstyle="-|>", color=SUB, lw=1.2))
    save(f, out, "Fig1_design")
    # 2 variance structure
    C["d"] = np.where(C.grouping == "cow", "milk (cows)", C.data); o = [d for d in DN if d in set(C.d)]; f, ax = plt.subplots(1, 2, figsize=(7.1, 2.5), sharey=True); rg = np.random.default_rng(0)
    for a, v, l in ((ax[0], "icc", "Intraclass correlation of loss differences"), (ax[1], "reversal", "Groups in which the ranking is reversed (%)")):
        for i, d in enumerate(o): x = C[C.d == d][v] * (100 if v == "reversal" else 1); a.scatter(x, i + rg.uniform(-.24, .24, len(x)), s=9, color="#257de0", alpha=.35, lw=0); a.plot([x.median()] * 2, [i - .34, i + .34], color=INK, lw=1.8)
        a.set_xlabel(l); a.set_yticks(range(len(o)), [DN[d] for d in o]); a.invert_yaxis() if a is ax[0] else None; a.grid(axis="y", visible=False); a.set_xlim(left=0)
    ax[0].set_title("a"); ax[1].set_title("b"); save(f, out, "Fig2_variance_structure")
    # controls: rates per task and pair, pilot data only
    Q = pd.read_csv(r / "controls_results.csv.gz"); Q = Q[~Q.confirm]; mean = lambda q: q.groupby("K").rate.mean().reset_index()
    def cl(ax, q, t, sc, key=None): g = mean(q[(q.test == t) & (q.scenario == sc)]); k = key or t; ax.plot(g.K, 100 * g.rate, color=COL[k], lw=1.8, ls="--" if k == "iid" else "-", marker=MK[k], ms=5, mec="white", mew=.8, label=SHORT[k], clip_on=False, zorder=3)
    # 3 false claims v K
    o3 = ["mir", "vis", "milk (cows)", "milk"]; f, ax = plt.subplots(1, 4, figsize=(7.4, 2.4), sharey=True)
    for i, (a, d) in enumerate(zip(ax, o3)):
        w = Q[(Q.set == d) & (Q.m == 20)]; cl(a, w, "sample_t", "shift"); cl(a, w, "sample_t", "iid", "iid"); cl(a, w, "group_t", "shift"); cl(a, w, "group_logratio", "logratio_shift")
        a.set_title("abcd"[i] + "  " + DN[d].replace(" (", "\n("), fontsize=7.6); a.axhline(5, color=INK, lw=.9, ls=(0, (4, 3)), zorder=1); a.set_xlabel("Groups, K"); a.set_ylim(0, 40); a.set_xscale("log"); a.set_xticks([2, 5, 10, 30], [2, 5, 10, 30]); a.minorticks_off()
    ax[0].set_ylabel("False claims (%)"); h, l = ax[0].get_legend_handles_labels(); f.legend(h, l, loc="upper center", bbox_to_anchor=(.5, 1.2), ncol=2); save(f, out, "Fig3_false_claims")
    # 4 all tests at K=5 m=20
    q = R[(R.K == 5) & (R.m == 20)]; V = Q[(Q.K == 5) & (Q.m == 20) & (Q.set != "milk (cows)")]; ts = ["sample_t", "sample_signflip", "sample_bootstrap", "sample_wilcoxon", "f_test", "pitman", "group_t", "group_signflip", "group_bootstrap", "moderated_same", "group_logratio"]; f, a = plt.subplots(figsize=(5.6, 3.5)); seen = set()
    L = {"shift": "Grouped samples, null 1 (true difference subtracted)", "swap": "Grouped samples, null 2 (labels swapped by group)", "iid": "Ungrouped samples, labels swapped (control)"}
    for i, t in enumerate(ts):
        for sc, mk, dy, fc, col in (("shift", "o", -.2, "#257de0", "#257de0"), ("swap", "o", .02, "white", "#257de0"), ("iid", "v", .24, "#8a8a8a", "#8a8a8a")):
            if sc == "iid": g = V[(V.test == t) & (V.scenario == "iid_swap")].rate; v = None if g.empty else (g.mean(), None, None)
            elif t == "group_logratio": e = json.loads((r / "statistics.json").read_text())["controls"]["main"]["K5_m20"][f"logratio_{sc}|group_logratio"]; v = e
            else: g = q[(q.test == t) & (q.scenario == sc)]; v = None if g.empty else (g.iloc[0]["mean"], g.iloc[0].lo, g.iloc[0].hi)
            if v is None: continue
            if v[1] is not None: a.plot([100 * v[1], 100 * v[2]], [i + dy] * 2, color=col, lw=1.4)
            a.plot(100 * v[0], i + dy, mk, ms=5.2, mfc=fc, mec=col, mew=1.2, label=None if sc in seen else L[sc], clip_on=False, ls="none"); seen.add(sc)
    a.axvline(5, color=INK, lw=.9, ls=(0, (4, 3))); a.axhline(5.5, color=GRID, lw=1); a.set_yticks(range(len(ts)), [NAME[t] for t in ts]); a.invert_yaxis(); a.set_xlim(0); a.set_xlabel("False claims at nominal 5% (%)"); a.grid(axis="y", visible=False); a.legend(loc="upper center", bbox_to_anchor=(.3, 1.24), ncol=1, fontsize=7.2); save(f, out, "Fig4_all_tests")
    # 5 few groups: error and power
    f, ax = plt.subplots(1, 2, figsize=(7.1, 2.6)); w = R[(R.m == 10) & (R.K <= 10)]; u = Q[(Q.m == 10) & (Q.K <= 10) & (Q.set != "milk (cows)")]
    for a, sc, t, yl in ((ax[0], "shift", "a", "False claims (%)"), (ax[1], "actual", "b", "Differences detected (%)")): lines(a, w, ["group_t", "moderated_same"], sc); cl(a, u, "group_logratio", "logratio_" + sc); a.set_title(t); a.set_ylabel(yl); a.set_xlabel("Groups in the test set, K"); a.set_ylim(0); a.set_xticks([2, 3, 4, 5, 8, 10])
    ax[0].set_ylim(0, max(12, ax[0].get_ylim()[1])); ax[0].axhline(5, color=INK, lw=.9, ls=(0, (4, 3)), zorder=1); h, l = ax[0].get_legend_handles_labels(); f.legend(h, l, loc="upper center", bbox_to_anchor=(.5, 1.08), ncol=3); f.subplots_adjust(wspace=.28); save(f, out, "Fig5_few_groups")
    # 6 same 100 samples
    f, a = plt.subplots(figsize=(3.6, 2.6)); P = [(5, 20), (10, 10), (20, 5)]; u = Q[Q.set != "milk (cows)"]
    for t, sc in (("group_t", "actual"), ("group_logratio", "logratio_actual")): a.plot(range(3), [100 * u[(u.K == K) & (u.m == m) & (u.test == t) & (u.scenario == sc)].rate.mean() for K, m in P], color=COL[t], lw=1.8, marker=MK[t], ms=5.5, mec="white", mew=.8, label=SHORT[t])
    a.set_xticks(range(3), [f"{K} groups\n× {m}" for K, m in P]); a.set_ylabel("Differences detected (%)"); a.set_ylim(0, 60); a.set_xlim(-.25, 2.25); a.legend(loc="lower right", fontsize=7); save(f, out, "Fig6_allocation")
    # graphical abstract
    c5 = json.loads((r / "statistics.json").read_text())["controls"]["main"]["K5_m20"]; f, a = plt.subplots(figsize=(5.2, 2.3)); B = [("Paired t-test on samples", "shift|sample_t", "#257de0"), ("t-test on group means", "shift|group_t", "#f47230"), ("t-test on error ratios per group", "logratio_shift|group_logratio", "#6a3fb5")]
    for i, (n, k, col) in enumerate(B): v = 100 * c5[k][0]; a.barh(i, v, color=col, height=.55); a.text(v + .6, i, f"{v:.0f}%", va="center", color=INK, fontsize=9, weight="bold")
    a.axvline(5, color=INK, lw=1, ls=(0, (4, 3))); a.text(5.3, 2.62, "expected: 5%", color=SUB, fontsize=7.5, va="center"); a.set_yticks(range(3), [b[0] for b in B], fontsize=8.5, color=INK); a.set_ylim(2.8, -.5); a.set_xlim(0, 30); a.set_xlabel("False claims that one model is better (5 batches × 20 samples)"); a.grid(axis="y", visible=False); save(f, out, "Graphical_abstract"); print("figures ok")
if __name__ == "__main__": main()
