import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np, pytest
from scipy import stats
from src import comparison as c
def sim(B, K, m, rho, rng, mu=0.0): return mu + np.sqrt(rho) * rng.normal(size=(B, K, 1)) + np.sqrt(1 - rho) * rng.normal(size=(B, K, m))
def rate(p): return (p < 0.05).mean()
def test_sample_t_matches_scipy():
    D = sim(5, 4, 6, .2, np.random.default_rng(0)); assert np.allclose(c.sample_t(D), stats.ttest_1samp(D.reshape(5, -1), 0, axis=1).pvalue)
def test_group_t_matches_scipy():
    D = sim(5, 4, 6, .2, np.random.default_rng(1)); assert np.allclose(c.group_t(D), stats.ttest_1samp(D.mean(2), 0, axis=1).pvalue)
def test_f_test_reference():
    r = np.random.default_rng(2); a, b = r.chisquare(1, (3, 4, 5)), r.chisquare(1, (3, 4, 5)); q = a.mean((1, 2)) / b.mean((1, 2))
    assert np.allclose(c.f_test(a, b), 2 * np.minimum(stats.f.sf(q, 20, 20), stats.f.cdf(q, 20, 20)))
def test_nominal_when_independent():
    r = np.random.default_rng(3); D = sim(6000, 5, 10, 0, r)
    for p in (c.sample_t(D), c.sample_signflip(D, r), c.sample_wilcoxon(D), c.group_t(D)): assert abs(rate(p) - .05) < .015
def test_clustering_breaks_sample_but_not_group():
    D = sim(6000, 5, 20, .3, np.random.default_rng(4)); assert rate(c.sample_t(D)) > .3; assert abs(rate(c.group_t(D)) - .05) < .012
def test_prior_recovers_known_scaled_f():
    r = np.random.default_rng(5); d0, ratio, K, m = 8., .4, 5, 40; ref = []
    for _ in range(300):
        v = ratio * d0 / r.chisquare(d0, (200, 1, 1)); e = r.normal(size=(200, K, m)); e -= e.mean(2, keepdims=True)
        ref.append(np.sqrt(v) * r.normal(size=(200, K, 1)) + e)
    p = c.fit_prior(ref); assert abs(p["d0"] - d0) < 1.5; assert abs(p["ratio"] - ratio) < .05
def test_moderated_nominal_and_more_powerful():
    r = np.random.default_rng(6); pr = c.fit_prior([sim(4000, 3, 10, .3, r)]); D = sim(8000, 3, 10, .3, r); E = sim(8000, 3, 10, .3, r, .9)
    assert abs(rate(c.moderated_t(D, pr)) - .05) < .015; assert rate(c.moderated_t(E, pr)) > rate(c.group_t(E)) + .1
def test_moderated_reduces_to_group_t():
    D = sim(10, 4, 6, .2, np.random.default_rng(7)); assert np.allclose(c.moderated_t(D, dict(ratio=1., d0=1e-9)), c.group_t(D))
def test_draw_stays_in_group():
    size = np.array([3, 7, 5]); start = np.array([0, 3, 10]); i = c.draw(start, size, 500, 4, 6, np.random.default_rng(8)); lab = np.repeat([0, 1, 2], size)[i]
    assert (lab == lab[:, :, :1]).all() and i.max() < 15
def test_icc():
    r = np.random.default_rng(9); g = np.repeat(np.arange(800), 10); assert abs(c.icc(np.sqrt(.3) * r.normal(size=800)[g] + np.sqrt(.7) * r.normal(size=8000), g)[0] - .3) < .03
def test_pitman():
    r = np.random.default_rng(10); z = r.normal(size=(6000, 5, 10)); a, b = z + r.normal(size=z.shape), z + r.normal(size=z.shape)
    assert abs(rate(c.pitman(a, b)) - .05) < .012; assert rate(c.pitman(1.5 * a, b)) > .5
    q = stats.pearsonr((a + b)[0].ravel(), (a - b)[0].ravel()).pvalue; assert np.isclose(c.pitman(a, b)[0], q)

def test_user_tool_matches_reference_code():
    from compare_models import compare
    r = np.random.default_rng(3); K, m = 6, 8; g = np.repeat(np.arange(K), m); y = r.normal(size=K * m); a = y + r.normal(size=K * m); b = y + 1.3 * r.normal(size=K * m); o = compare(y, a, b, g)
    A, B = ((a - y) ** 2).reshape(1, K, m), ((b - y) ** 2).reshape(1, K, m)
    assert np.isclose(o["p_group_means"], c.group_t(A - B)[0]); assert np.isclose(o["p_samples"], c.sample_t(A - B)[0]); assert np.isclose(o["p_log_ratio"], c.group_t(np.log(A.mean(2) / B.mean(2))[:, :, None])[0]); assert o["ratio_low"] < o["rmse_ratio"] < o["ratio_high"]

def test_log_ratio_level_under_grouped_null():
    r = np.random.default_rng(5); n, K, m = 20000, 5, 10; s = np.exp(.5 * r.normal(size=(2, n, K, 1))); e = (s * r.normal(size=(2, n, K, m))) ** 2; q = np.log(e[0].mean(2) / e[1].mean(2)); p = c.group_t(q[:, :, None]); assert .04 < (p < .05).mean() < .06

def test_equivalences_stated_in_the_paper():
    r = np.random.default_rng(7); K, m = 6, 9; D = r.normal(size=(4, K, m)) + r.normal(size=(4, K, 1)); s = D.sum(2); mu = D.mean((1, 2)); N = K * m
    v = K / (K - 1) * ((s - m * mu[:, None]) ** 2).sum(1) / N ** 2; assert np.allclose(c._t_p(mu, v, K - 1), c.group_t(D))        # cluster-robust = t on group means
    a, b = np.abs(r.normal(size=(2, 40))); y = np.stack([a, b], 1); g = y.mean(); ssm = 40 * ((y.mean(0) - g) ** 2).sum(); e = y - y.mean(0) - y.mean(1, keepdims=True) + g
    F = ssm / ((e ** 2).sum() / 39); assert np.isclose(stats.f.sf(F, 1, 39), stats.ttest_rel(a, b).pvalue)                           # two-way ANOVA = paired t

def test_two_scale_is_never_smaller_than_its_parts():
    r = np.random.default_rng(1); A, B = np.exp(r.normal(size=(500, 6))), np.exp(r.normal(size=(500, 6))); p = c.two_scale(A, B)
    assert (p >= c.mean_t(A - B) - 1e-12).all() and (p >= c.mean_t(np.log(A / B)) - 1e-9).all()

def test_mcnemar_matches_scipy():
    from scipy import stats
    r = np.random.default_rng(2); A, B = (r.random((40, 4, 5)) < .4) * 1., (r.random((40, 4, 5)) < .2) * 1.; p = c.mcnemar(A, B)
    for k in range(40):
        b, q = int(((A[k] > B[k])).sum()), int((B[k] > A[k]).sum()); assert abs(p[k] - (stats.binomtest(b, b + q).pvalue if b + q else 1)) < 1e-9

def test_tilt_makes_mean_zero_and_keeps_equal_weights_when_nothing_to_do():
    r = np.random.default_rng(3); d = r.normal(.4, 1, 60); w = c.tilt(d); assert abs((w * d).sum()) < 1e-9 and abs(w.sum() - 1) < 1e-12 and (w > 0).all()
    e = np.r_[d - d.mean()]; assert np.allclose(c.tilt(e), 1 / 60, atol=1e-6); assert c.tilt(np.abs(d)) is None
def test_auc_tool_matches_analysis_code_and_sklearn():
    from sklearn.metrics import roc_auc_score
    from compare_models import compare_auc
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "experiments")); import auc
    r = np.random.default_rng(3); g = np.repeat(np.arange(24), 6); y = (g % 2).astype(bool); y[:3] = True; a, b = (y + r.normal(size=len(y)) + r.normal(size=24)[g] for _ in range(2)); a, b = a.round(1), b.round(1); t = compare_auc(y, a, b, g)
    (v, u), (w, x) = auc.components(a[y], a[~y]), auc.components(b[y], b[~y]); d, p = auc.obuchowski(v - w, u - x, g[y], g[~y], 24)
    assert t["auc_a"] == pytest.approx(roc_auc_score(y, a)) and t["difference"] == pytest.approx(d) and t["p_groups"] == pytest.approx(p) and t["p_delong"] == pytest.approx(float(auc.delong(v - w, u - x)))
def test_clustered_auc_keeps_the_level_and_delong_does_not():
    from compare_models import compare_auc
    r = np.random.default_rng(5); g = np.repeat(np.arange(20), 10); y = g < 10; P = []
    for _ in range(600): a, b = (y + r.normal(size=200) + r.normal(size=20)[g] for _ in range(2)); t = compare_auc(y, a, b, g); P.append((t["p_groups"], t["p_delong"]))
    q = (np.array(P) < .05).mean(0); assert q[0] < .075 and q[1] > .2
def test_only_restricts_the_class_comparison(tmp_path):
    import subprocess, pandas as pd; r = np.random.default_rng(5); g = np.repeat(np.arange(20), 5); y = np.where(g % 2, "ill", "well"); f = lambda q: np.where(r.random(100) < q, y, np.where(y == "ill", "well", "ill")); t = pd.DataFrame(dict(y=y, a=f(.9), b=f(.6), g=g)); t.to_csv(tmp_path / "x.csv", index=False)
    from compare_models import compare_classes
    k = t[t.y == "ill"]; w = compare_classes(k.y, k.a, k.b, k.g); q = lambda *x: subprocess.run([sys.executable, str(pathlib.Path(__file__).resolve().parents[1] / "compare_models.py"), str(tmp_path / "x.csv"), "--y", "y", "--a", "a", "--b", "b", "--group", "g", *x], capture_output=True, text=True)
    out = q("--classes", "--only", "ill"); assert "50 spectra in 10 groups" in out.stdout and f"{w['p_groups']:.4f}" in out.stdout; assert q("--only", "ill").returncode and q("--classes", "--only", "none").returncode
