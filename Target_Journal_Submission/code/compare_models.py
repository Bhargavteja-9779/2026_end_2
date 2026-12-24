"""Compare two models on a test set whose samples or spectra come in groups (batch, patient, specimen, day, site).
Concentrations:  python compare_models.py mydata.csv --y reference --a model_A --b model_B --group batch
Classes:         python compare_models.py mydata.csv --y label --a model_A --b model_B --group patient --classes
                 add --only diseased to compare sensitivity (spectra of that class only); with the name of the other class, specificity
Class scores:    python compare_models.py mydata.csv --y label --a score_A --b score_B --group patient --auc diseased
Concentrations: the two-scale rule claims a lower error only if the t-test on group differences and the t-test on group error ratios
agree. Classes: t-test on the difference in error rate per group.
Class scores: difference in the area under the ROC curve, with the clustered test of Obuchowski (1997) and a t reference. The usual test that ignores groups is shown for contrast."""
import argparse
import numpy as np, pandas as pd
from scipy import stats
def compare(y, a, b, group, level=.95):
    y, a, b, group = np.asarray(y, float), np.asarray(a, float), np.asarray(b, float), np.asarray(group); ok = np.isfinite(y) & np.isfinite(a) & np.isfinite(b); y, a, b, group = y[ok], a[ok], b[ok], group[ok]
    ea, eb = (a - y) ** 2, (b - y) ** 2; u, g = np.unique(group, return_inverse=True); K = len(u); n = np.bincount(g)
    if K < 2: raise ValueError("At least two groups are needed; with one group no test of a general difference is possible.")
    ma, mb = np.bincount(g, ea) / n, np.bincount(g, eb) / n
    if (ma == 0).any() or (mb == 0).any(): raise ValueError("A model has zero error in a whole group; the log ratio is undefined.")
    q = np.log(ma / mb) / 2; d = ma - mb; se = q.std(ddof=1) / np.sqrt(K); h = stats.t.ppf(.5 + level / 2, K - 1) * se
    msb = (n * (d - (ea - eb).mean()) ** 2).sum() / (K - 1); msw = (((ea - eb) - d[g]) ** 2).sum() / max(len(y) - K, 1); n0 = (len(y) - (n ** 2).sum() / len(y)) / (K - 1); vb = max((msb - msw) / n0, 0); icc = vb / (vb + msw) if vb + msw > 0 else 0.
    return dict(groups=K, samples=len(y), rmsep_a=float(np.sqrt(ea.mean())), rmsep_b=float(np.sqrt(eb.mean())), rmse_ratio=float(np.exp(q.mean())), ratio_low=float(np.exp(q.mean() - h)), ratio_high=float(np.exp(q.mean() + h)),
                p_log_ratio=float(stats.ttest_1samp(q, 0).pvalue), p_group_means=float(stats.ttest_1samp(d, 0).pvalue), p_two_scale=float(max(stats.ttest_1samp(q, 0).pvalue, stats.ttest_1samp(d, 0).pvalue)) if np.sign(q.mean()) == np.sign(d.mean()) else 1., p_samples=float(stats.ttest_1samp(ea - eb, 0).pvalue), icc=float(icc), groups_favouring_a=int((ma < mb).sum()))
def compare_classes(y, a, b, group, level=.95):
    y, a, b, group = (np.asarray(v).astype(str) for v in (y, a, b, group)); wa, wb = (a != y).astype(float), (b != y).astype(float); _, g = np.unique(group, return_inverse=True); K = g.max() + 1; n = np.bincount(g)
    if K < 2: raise ValueError("At least two groups are needed.")
    d = np.bincount(g, wa - wb) / n; se = d.std(ddof=1) / np.sqrt(K); h = stats.t.ppf(.5 + level / 2, K - 1) * se; u, v = int((wa > wb).sum()), int((wb > wa).sum())
    return dict(groups=int(K), spectra=len(y), error_a=float((np.bincount(g, wa) / n).mean()), error_b=float((np.bincount(g, wb) / n).mean()), difference=float(d.mean()), low=float(d.mean() - h), high=float(d.mean() + h), p_groups=float(2 * stats.t.sf(abs(d.mean()) / se, K - 1)) if se > 0 else float(d.mean() == 0), p_mcnemar=float(stats.binomtest(u, u + v).pvalue) if u + v else 1.)
def compare_auc(y, a, b, group, level=.95):
    """y: True or 1 for the positive class; a, b: scores, higher values meaning positive; group: patient or specimen."""
    y, a, b = np.asarray(y).astype(bool), np.asarray(a, float), np.asarray(b, float); _, g = np.unique(np.asarray(group), return_inverse=True); L = g.max() + 1; gp, gn = g[y], g[~y]; M, N = len(gp), len(gn); mp, mn = np.bincount(gp, minlength=L), np.bincount(gn, minlength=L); I, J = (mp > 0).sum(), (mn > 0).sum()
    if I < 2 or J < 2: raise ValueError("At least two groups of each class are needed.")
    def part(s): below = lambda x, r: (np.searchsorted(r, x, "left") + np.searchsorted(r, x, "right")) / (2 * len(r)); return below(s[y], np.sort(s[~y])), 1 - below(s[~y], np.sort(s[y]))
    (va, ua), (vb, ub) = part(a), part(b); v, u = va - vb, ua - ub; d = v.mean(); p, q = np.bincount(gp, v, L) - mp * d, np.bincount(gn, u, L) - mn * d; s1, s0, s2 = I / (I - 1) * (p ** 2).sum() / M ** 2, J / (J - 1) * (q ** 2).sum() / N ** 2, 2 * L / (L - 1) * (p * q).sum() / (M * N)
    se = np.sqrt(max(s1 + s0 + s2, 0)); df = (s1 + s0) ** 2 / max(s1 ** 2 / (I - 1) + s0 ** 2 / (J - 1), 1e-300); h = stats.t.ppf(.5 + level / 2, df) * se if se > 0 else 0.; w = np.sqrt(v.var(ddof=1) / M + u.var(ddof=1) / N)
    return dict(groups=int(L), groups_positive=int(I), groups_negative=int(J), spectra=len(y), auc_a=float(va.mean()), auc_b=float(vb.mean()), difference=float(d), low=float(d - h), high=float(d + h), p_groups=float(2 * stats.t.sf(abs(d) / se, df)) if se > 0 else float(d == 0), p_delong=float(2 * stats.norm.sf(abs(d) / w)) if w > 0 else 1.)
if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("csv"); [p.add_argument(f"--{k}", required=True) for k in ("y", "a", "b", "group")]; p.add_argument("--classes", action="store_true"); p.add_argument("--auc", metavar="POSITIVE", help="a and b are scores; name of the positive class"); p.add_argument("--only", metavar="CLASS", help="with --classes: use the spectra of this true class only"); k = p.parse_args(); t = pd.read_csv(k.csv)
    if k.only:
        if not k.classes: raise SystemExit("--only needs --classes.")
        t = t[t[k.y].astype(str) == k.only]
        if t.empty: raise SystemExit(f"No row has the class {k.only!r} in column {k.y!r}.")
    if k.auc:
        t = t.dropna(subset=[k.y, k.a, k.b, k.group]); y = t[k.y].astype(str) == k.auc
        if y.all() or not y.any(): raise SystemExit(f"The positive class {k.auc!r} must occur next to another class in column {k.y!r}.")
        r = compare_auc(y, t[k.a], t[k.b], t[k.group]); print(f"{r['spectra']} spectra in {r['groups']} groups ({r['groups_positive']} positive, {r['groups_negative']} negative)\nArea under the ROC curve: A {r['auc_a']:.3f}, B {r['auc_b']:.3f}\nDifference A-B: {r['difference']:+.3f} (95% CI {r['low']:+.3f} to {r['high']:+.3f})\np, clustered test (recommended):            {r['p_groups']:.4f}\np, DeLong on all spectra (ignores groups):  {r['p_delong']:.4f}"); r["groups"] = min(r["groups_positive"], r["groups_negative"])
    elif k.classes:
        r = compare_classes(t[k.y], t[k.a], t[k.b], t[k.group]); print(f"{r['spectra']} spectra in {r['groups']} groups\nMean error rate per group: A {r['error_a']:.3f}, B {r['error_b']:.3f}\nDifference A-B: {r['difference']:+.3f} (95% CI {r['low']:+.3f} to {r['high']:+.3f})\np, t-test on groups (recommended):         {r['p_groups']:.4f}\np, McNemar on all spectra (ignores groups): {r['p_mcnemar']:.4f}")
    else:
        r = compare(t[k.y], t[k.a], t[k.b], t[k.group]); print(f"{r['samples']} samples in {r['groups']} groups\nRMSEP: A {r['rmsep_a']:.4g}, B {r['rmsep_b']:.4g}\nTypical RMSE ratio A/B per group: {r['rmse_ratio']:.3f} (95% CI {r['ratio_low']:.3f} to {r['ratio_high']:.3f}); A better in {r['groups_favouring_a']} of {r['groups']} groups\nCorrelation of loss differences within groups: {r['icc']:.3f}\np, two-scale rule (recommended):              {r['p_two_scale']:.4f}\n   t-test on error ratios:                    {r['p_log_ratio']:.4f}\n   t-test on group mean differences:          {r['p_group_means']:.4f}\np, paired t-test on samples (ignores groups): {r['p_samples']:.4f}")
        if (r["p_log_ratio"] < .05) != (r["p_group_means"] < .05): print("The two scales disagree: usually a few groups have very large errors. Look at the errors group by group.")
    if r["groups"] < 5: print("Fewer than five groups: these tests can miss even large differences.")
