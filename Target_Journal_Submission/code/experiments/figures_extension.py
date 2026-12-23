"""Figures that combine both studies: Fig1_design, Fig3_all_sources, Fig5_patients, Fig6_planning, Graphical_abstract. No number is typed here."""
import argparse, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import numpy as np, pandas as pd
from figures import plt, save, INK, SUB, GRID, FancyBboxPatch
from extension_analysis import needed
BL, OR, PU, GY, GR = "#257de0", "#f47230", "#6a3fb5", "#8a8a8a", "#00a37f"
SRC = [("mir", "Soil, mid-infrared, KSSL"), ("afsis", "Soil, mid-infrared, AfSIS"), ("icraf", "Soil, mid-infrared, ICRAF-ISRIC"), ("vis", "Soil, vis-NIR, KSSL"), ("milk", "Milk, near-infrared, dates"), ("cow", "Milk, near-infrared, cows"), ("urine", "Urine, Raman"), ("sers", "Urine, SERS")]
def main():
    p = argparse.ArgumentParser(); p.add_argument("--results", type=pathlib.Path); r = p.parse_args().results; out = r / "figures"; E = json.loads((r / "extension.json").read_text()); CK, DS = json.loads((r / "extension_checks.json").read_text()), json.loads((r / "distinct_soil.json").read_text()); DI = {k: v["paired_t"] for k, v in DS.items()} | {k: CK[k]["mcnemar_distinct"] for k in ("urine", "sers")}; R, PLN = E["rates"], E["planning"]; pc = lambda v: 100 * v[0]
    f, ax = plt.subplots(figsize=(7.1, 2.15)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 34)
    B = [(0, "1  Train", "8 models per task,\ntuned on training\ngroups only"), (26, "2  Find the truth", "Average difference\nover all unseen sites,\nanimals or patients"), (52, "3  Virtual studies", "Draw K groups with\nm spectra each, 2000\ntimes per setting"), (78, "4  Score the tests", "How often is a winner\nclaimed when there\nis none?")]
    for x, h, b in B: ax.add_patch(FancyBboxPatch((x + .5, 9), 20.5, 20, boxstyle="round,pad=0.3,rounding_size=1.2", fc="#f4f8fe", ec=BL, lw=1)); ax.text(x + 2, 25.6, h, weight="bold", color=INK, va="center", fontsize=7.4); ax.text(x + 2, 16.6, b, color=INK, va="center", fontsize=6.6, linespacing=1.4)
    for x in (22, 48, 74): ax.annotate("", (x + 4, 19), (x, 19), arrowprops=dict(arrowstyle="-|>", color=SUB, lw=1.2))
    ax.text(.5, 3.2, "First study: KSSL soil, milk.  Extension with criteria fixed beforehand: AfSIS and ICRAF-ISRIC soil, urine Raman, urine SERS.", color=SUB, fontsize=6.8, va="center"); save(f, out, "Fig1_design")
    C = pd.read_csv(r / "extension_components.csv"); f, a = plt.subplots(figsize=(6.0, 2.9)); g = np.random.default_rng(0)
    for i, (s, n) in enumerate(SRC): x = C[C.source == s].icc; a.scatter(x, i + g.uniform(-.25, .25, len(x)), s=8, color=BL, alpha=.3, lw=0); a.plot([x.median()] * 2, [i - .36, i + .36], color=INK, lw=1.8)
    a.set_yticks(range(len(SRC)), [n for _, n in SRC], color=INK); a.invert_yaxis(); a.set_xlim(0); a.set_xlabel("Intraclass correlation of the loss difference between two models"); a.grid(axis="y", visible=False); save(f, out, "Fig2_correlation")
    f, a = plt.subplots(figsize=(6.3, 3.4)); L = set()
    def dot(x, y, mk, col, fc, lab, c=None): a.plot(x, y, mk, ms=6, mfc=fc, mec=col, mew=1.3, ls="none", label=None if lab in L else lab, clip_on=False, zorder=3); L.add(lab)
    for i, (s, n) in enumerate(SRC):
        cl = s in ("urine", "sers"); q = R[s]["K20_m10" if cl else "K5_m5" if s == "icraf" else "K5_m20"]; u, v, w = (q["balanced|mcnemar"], q["iid_balanced|mcnemar"], q["balanced|group_t"]) if cl else (q["shift|sample_t"], q["iid_shift|sample_t"], q["equal_mse|two_scale"])
        a.plot([pc(v), pc(u)], [i, i], color=GRID, lw=3, zorder=1, solid_capstyle="round"); dot(pc(u), i, "o", BL, BL, "Usual test, grouped spectra"); dot(pc(v), i, "v", GY, "white", "Usual test, ungrouped spectra (control)"); dot(pc(w), i, "D", OR, OR, "Recommended test over groups")
        if s in DI: dot(100 * DI[s], i, "o", BL, "white", "Usual test, no spectrum drawn twice")
    a.axvline(5, color=INK, lw=.9, ls=(0, (4, 3)), zorder=0); a.set_yticks(range(len(SRC)), [n for _, n in SRC], color=INK); a.invert_yaxis(); a.set_xlim(0); a.set_xlabel("False claims at a nominal 5% level (%)"); a.grid(axis="y", visible=False); a.legend(loc="upper center", bbox_to_anchor=(.35, 1.24), ncol=2, fontsize=7, columnspacing=1.2, handletextpad=.3); save(f, out, "Fig3_all_sources")
    f, ax = plt.subplots(1, 3, figsize=(7.4, 2.5)); TS = [("mcnemar", "McNemar test, all spectra", BL, "o"), ("group_t", "t-test, one value per patient", OR, "s"), ("mcnemar_vote", "McNemar test, one vote per patient", PU, "^")]; Ks = [5, 10, 20, 30, 50]
    for a, s, n in ((ax[0], "urine", "a  Raman"), (ax[1], "sers", "b  SERS")):
        for t, l, c, k in TS: a.plot(Ks, [pc(R[s][f"K{K}_m10"][f"balanced|{t}"]) for K in Ks], color=c, marker=k, ms=5, mec="white", mew=.8, lw=1.8, label=l, clip_on=False)
        a.set_title(n); a.set_xlabel("Patients, 10 spectra each"); a.set_ylabel("False claims (%)"); a.set_ylim(0, 45); a.set_xticks(Ks); a.axhline(5, color=INK, lw=.9, ls=(0, (4, 3)), zorder=1)
    for s, n, c, k in (("urine", "Raman", BL, "o"), ("sers", "SERS", GR, "D")): ms_ = (5, 10) if s == "urine" else (5, 10, 20); y = [pc(R[s][f"K20_m{m}"]["balanced|mcnemar"]) for m in ms_]; ax[2].plot(ms_, y, color=c, marker=k, ms=5, mec="white", mew=.8, lw=1.8, clip_on=False); ax[2].annotate(n, (ms_[-1], y[-1]), xytext=(4, 5), textcoords="offset points", ha="left" if s == "urine" else "right", fontsize=7.5, color=INK)
    ax[2].set_title("c  McNemar, 20 patients"); ax[2].set_xlabel("Spectra per patient"); ax[2].set_ylabel("False claims (%)"); ax[2].set_ylim(0, 45); ax[2].set_xticks((5, 10, 20)); ax[2].axhline(5, color=INK, lw=.9, ls=(0, (4, 3)), zorder=1); h, l = ax[0].get_legend_handles_labels(); f.legend(h, l, loc="upper center", bbox_to_anchor=(.5, 1.09), ncol=3); f.subplots_adjust(wspace=.36); save(f, out, "Fig5_patients")
    f, ax = plt.subplots(1, 2, figsize=(7.1, 2.6)); D = dict(SRC); D["milk"] = "Milk, dates"
    for a, ss, xs, fx, xl, t in ((ax[0], ("mir", "afsis", "milk"), np.linspace(5, 40, 36), lambda e: -np.log(1 - e / 100), "True reduction in RMSEP (%)", "a"), (ax[1], ("urine", "sers"), np.linspace(3, 25, 45), lambda e: e / 100, "True difference in accuracy (percentage points)", "b")):
        for s, c in zip(ss, (BL, GR, OR) if a is ax[0] else (BL, GR)): sd = PLN[s]["sd_quartiles"]; lo, md, hi = ([needed(fx(e), v) for e in xs] for v in sd); a.plot(xs, md, color=c, lw=1.8, label=D[s].replace("mid-infrared, ", "")); a.fill_between(xs, lo, hi, color=c, alpha=.13, lw=0)
        a.set_yscale("log"); a.set_yticks([3, 5, 10, 20, 50, 100, 300], [3, 5, 10, 20, 50, 100, 300]); a.minorticks_off(); a.set_ylim(3, 400); a.set_xlabel(xl); a.set_ylabel("Batches or sites needed" if a is ax[0] else "Patients needed"); a.set_title(t); a.legend(fontsize=7)
    f.subplots_adjust(wspace=.3); save(f, out, "Fig6_planning")
    f, a = plt.subplots(figsize=(5.4, 2.4)); B = [("Raman, 20 patients × 10 spectra", "Counting spectra (McNemar)", [CK["urine"]["mcnemar_distinct"]], BL), ("", "Counting patients (t-test)", [CK["urine"]["patient_t_distinct"]], OR), ("Infrared, 5 sites × 20 samples", "Counting samples (paired t)", [DS["afsis"]["paired_t"]], BL), ("", "Counting sites (two-scale rule)", [DS["afsis"]["two_scale"]], OR)]; ys = [0, 1, 2.7, 3.7]
    for y, (g, n, v, c) in zip(ys, B): a.barh(y, pc(v), color=c, height=.72); a.text(max(pc(v), 5) + .8, y, f"{pc(v):.0f}%", va="center", color=INK, fontsize=9, weight="bold"); a.text(0, y - .62, g, fontsize=8, weight="bold", color=INK, va="center") if g else None
    [a.plot([5, 5], w, color=INK, lw=1, ls=(0, (4, 3))) for w in ((-.36, 1.4), (2.3, 4.1))]; a.set_yticks(ys, [b[1] for b in B], fontsize=8.5, color=INK); a.set_ylim(4.3, -.95); a.set_xlim(0, 46); a.set_xlabel("False claims that one model is better (expected: 5%)"); a.grid(axis="y", visible=False); save(f, out, "Graphical_abstract"); print("extension figures ok")
if __name__ == "__main__": main()
