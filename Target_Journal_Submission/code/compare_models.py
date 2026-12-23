"""Compare two models on a test set whose samples or spectra come in groups (batch, patient, specimen, day, site).
Concentrations:  python compare_models.py mydata.csv --y reference --a model_A --b model_B --group batch
Classes:         python compare_models.py mydata.csv --y label --a model_A --b model_B --group patient --classes
Concentrations: the two-scale rule claims a lower error only if the t-test on group differences and the t-test on group error ratios
agree. Classes: t-test on the difference in error rate per group. The usual test that ignores groups is shown for contrast."""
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
if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("csv"); [p.add_argument(f"--{k}", required=True) for k in ("y", "a", "b", "group")]; p.add_argument("--classes", action="store_true"); k = p.parse_args(); t = pd.read_csv(k.csv)
    if k.classes:
        r = compare_classes(t[k.y], t[k.a], t[k.b], t[k.group]); print(f"{r['spectra']} spectra in {r['groups']} groups\nMean error rate per group: A {r['error_a']:.3f}, B {r['error_b']:.3f}\nDifference A-B: {r['difference']:+.3f} (95% CI {r['low']:+.3f} to {r['high']:+.3f})\np, t-test on groups (recommended):         {r['p_groups']:.4f}\np, McNemar on all spectra (ignores groups): {r['p_mcnemar']:.4f}")
    else:
        r = compare(t[k.y], t[k.a], t[k.b], t[k.group]); print(f"{r['samples']} samples in {r['groups']} groups\nRMSEP: A {r['rmsep_a']:.4g}, B {r['rmsep_b']:.4g}\nTypical RMSE ratio A/B per group: {r['rmse_ratio']:.3f} (95% CI {r['ratio_low']:.3f} to {r['ratio_high']:.3f}); A better in {r['groups_favouring_a']} of {r['groups']} groups\nCorrelation of loss differences within groups: {r['icc']:.3f}\np, two-scale rule (recommended):              {r['p_two_scale']:.4f}\n   t-test on error ratios:                    {r['p_log_ratio']:.4f}\n   t-test on group mean differences:          {r['p_group_means']:.4f}\np, paired t-test on samples (ignores groups): {r['p_samples']:.4f}")
        if (r["p_log_ratio"] < .05) != (r["p_group_means"] < .05): print("The two scales disagree: usually a few groups have very large errors. Look at the errors group by group.")
    if r["groups"] < 5: print("Fewer than five groups: these tests can miss even large differences.")
