"""Tests for comparing two calibration models on grouped test samples, vectorised over B virtual studies.
D has shape (B, K, m): paired loss differences (A - B) for K groups and m samples per group."""
import numpy as np
from scipy import special, stats

def _t_p(mean, var_of_mean, df):
    se = np.sqrt(np.maximum(var_of_mean, 1e-300))
    return 2 * stats.t.sf(np.abs(mean) / se, df)

def sample_t(D):
    B, K, m = D.shape; F = D.reshape(B, -1); n = K * m
    return _t_p(F.mean(1), F.var(1, ddof=1) / n, n - 1)

def sample_signflip(D, rng, R=499):
    """van der Voet (1994) randomisation test."""
    F = D.reshape(D.shape[0], -1); s = rng.choice([-1.0, 1.0], size=(R, F.shape[1]))
    return (1 + (np.abs(F @ s.T) >= np.abs(F.sum(1))[:, None] - 1e-12).sum(1)) / (R + 1)

def sample_wilcoxon(D):
    F = D.reshape(D.shape[0], -1); return stats.wilcoxon(F, axis=1, method="asymptotic").pvalue

def sample_bootstrap(D, rng, R=499):
    F = D.reshape(D.shape[0], -1); n = F.shape[1]; w = rng.multinomial(n, np.ones(n) / n, size=R) / n
    M = F @ w.T; c = (M <= 0).mean(1); return np.minimum(1, 2 * np.minimum(c, 1 - c) + 1 / (R + 1))

def f_test(LA, LB):
    n = LA.shape[1] * LA.shape[2]; r = LA.mean((1, 2)) / LB.mean((1, 2))
    return 2 * np.minimum(stats.f.sf(r, n, n), stats.f.cdf(r, n, n))

def pitman(EA, EB):
    """Pitman-Morgan test of equal error variances with paired predictions (recommended by Fearn, 2024). Signed errors."""
    B = EA.shape[0]; s, d = (EA + EB).reshape(B, -1), (EA - EB).reshape(B, -1); n = s.shape[1]
    s = s - s.mean(1, keepdims=True); d = d - d.mean(1, keepdims=True); r = (s * d).sum(1) / np.sqrt((s ** 2).sum(1) * (d ** 2).sum(1) + 1e-300)
    return 2 * stats.t.sf(np.abs(r) * np.sqrt((n - 2) / np.maximum(1 - r ** 2, 1e-300)), n - 2)

def group_t(D):
    G = D.mean(2); K = G.shape[1]; return _t_p(G.mean(1), G.var(1, ddof=1) / K, K - 1)

def group_signflip(D, rng, R=499):
    G = D.mean(2); K = G.shape[1]
    s = (np.array(np.meshgrid(*[[-1, 1]] * K)).reshape(K, -1).T if K <= 10 else rng.choice([-1, 1], size=(R, K))).astype(float)
    c = (np.abs(G @ s.T) >= np.abs(G.sum(1))[:, None] - 1e-12).sum(1)
    return c / len(s) if K <= 10 else (1 + c) / (R + 1)

def group_bootstrap(D, rng, R=499):
    return sample_bootstrap(D.mean(2)[:, :, None], rng, R)

def _components(D):
    """Variance of group means (df K-1) and pooled within-group variance."""
    return D.mean(2).var(1, ddof=1), D.var(2, ddof=1).mean(1)

def _trigamma_inv(y):
    x = 0.5 + 1 / y
    for _ in range(60):
        t = special.polygamma(1, x); step = t * (1 - t / y) / special.polygamma(2, x); x = x + step
        if abs(step / x) < 1e-10: break
    return x

def log_ratio_moments(D):
    """First two moments of log(S2/MSW), where S2 is the variance of group means and MSW the within-group variance."""
    s2, w = _components(D); ok = (s2 > 0) & (w > 0); x = np.log(s2[ok] / w[ok]); return float(x.mean()), float((x ** 2).mean())

def prior_from_moments(m1, m2, K):
    """Fit S2/MSW ~ ratio * F(K-1, d0) by matching the mean and variance of the log (as limma does for gene variances).
    m1, m2: one entry per reference comparison, equally weighted."""
    mu = float(np.mean(m1)); var = float(np.mean(m2)) - mu ** 2; h = (K - 1) / 2; ex = var - special.polygamma(1, h)
    d0 = 2e3 if ex <= 1e-3 else float(np.clip(2 * _trigamma_inv(ex), 1e-3, 2e3))
    return dict(ratio=float(np.exp(mu - special.digamma(h) + np.log(h) + special.digamma(d0 / 2) - np.log(d0 / 2))), d0=d0)

def fit_prior(ref):
    m = np.array([log_ratio_moments(D) for D in ref]); return prior_from_moments(m[:, 0], m[:, 1], ref[0].shape[1])

def moderated_t(D, prior):
    """Group t-test whose variance is shrunk towards MSW * ratio with d0 prior degrees of freedom."""
    K = D.shape[1]; s2, w = _components(D); d0 = prior["d0"]
    v = (d0 * prior["ratio"] * w + (K - 1) * s2) / (d0 + K - 1)
    return _t_p(D.mean((1, 2)), v / K, d0 + K - 1)

def draw(start, size, B, K, m, rng):
    """Indices of B studies: groups, then samples in groups, both with replacement (the reference set is the population)."""
    g = rng.integers(len(size), size=(B, K)); u = rng.random((B, K, m))
    return start[g][:, :, None] + (u * size[g][:, :, None]).astype(int)

def icc(d, group):
    """One-way ANOVA variance components with unequal group sizes."""
    _, gi = np.unique(group, return_inverse=True); n = np.bincount(gi); mu = np.bincount(gi, d) / n; N, G = len(d), len(n)
    msb = (n * (mu - d.mean()) ** 2).sum() / (G - 1); msw = ((d - mu[gi]) ** 2).sum() / (N - G)
    n0 = (N - (n ** 2).sum() / N) / (G - 1); sb = max(0.0, (msb - msw) / n0)
    return sb / (sb + msw), sb, msw

# --- extension study -------------------------------------------------------------------------------------------------
def mean_t(G):
    """One-sample t-test on per-group values, G of shape (B, K)."""
    K = G.shape[1]; return _t_p(G.mean(1), G.var(1, ddof=1) / K, K - 1)

def two_scale(MA, MB, tiny=1e-12):
    """Two-scale rule on per-group mean errors (B, K): the larger of the p-values of the t-test on group differences and the
    t-test on log ratios, and 1 if the two estimates point in opposite directions (an intersection-union test)."""
    d, q = MA - MB, np.log((MA + tiny) / (MB + tiny)); return np.where(np.sign(d.mean(1)) == np.sign(q.mean(1)), np.maximum(mean_t(d), mean_t(q)), 1.)

def mcnemar(WA, WB):
    """Exact McNemar test on 0/1 errors, all spectra treated as independent. Shapes (B, K, m)."""
    b, c = ((WA > WB).sum((1, 2)), (WB > WA).sum((1, 2))); n = b + c; return np.where(n == 0, 1., np.minimum(1, 2 * stats.binom.cdf(np.minimum(b, c), np.maximum(n, 1), .5)))

def mcnemar_clustered(WA, WB):
    """Durkalski et al. (2003) for clustered pairs, equal cluster sizes: chi-square with 1 df."""
    s = (WA - WB).mean(2); return stats.chi2.sf(s.sum(1) ** 2 / np.maximum((s ** 2).sum(1), 1e-300), 1)

def mcnemar_vote(WA, WB):
    """Exact McNemar test on one majority-vote decision per group (ties count as errors)."""
    return mcnemar((WA.mean(2) >= .5)[:, :, None].astype(float), (WB.mean(2) >= .5)[:, :, None].astype(float))

def tilt(d):
    """Selection probabilities for groups, as close as possible to equal, that make the population mean of d exactly zero."""
    from scipy.optimize import brentq
    if d.min() >= 0 or d.max() <= 0: return None
    s = np.abs(d).max(); f = lambda l: (np.exp(l * d / s - np.max(l * d / s)) * d).sum()
    lo, hi = -1., 1.
    while f(lo) > 0: lo *= 2
    while f(hi) < 0: hi *= 2
    l = brentq(f, lo, hi, xtol=1e-12); w = np.exp(l * d / s - np.max(l * d / s)); return w / w.sum()
