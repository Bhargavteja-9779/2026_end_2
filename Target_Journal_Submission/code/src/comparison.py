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

def fit_prior(ref):
    """Prior on V/MSW from reference studies (list of (B,K,m) arrays); moment matching to a scaled F as in limma."""
    v, k = [], None
    for D in ref:
        k = D.shape[1]; s2, w = _components(D); ok = (s2 > 0) & (w > 0); v.append(np.log(s2[ok] / w[ok]))
    # equal weight for each reference task
    mu = np.mean([x.mean() for x in v]); var = np.mean([((x - mu) ** 2).mean() for x in v]); h = (k - 1) / 2
    ex = var - special.polygamma(1, h)
    if ex <= 1e-3: d0 = 2e3
    else: d0 = float(np.clip(2 * _trigamma_inv(ex), 1e-3, 2e3))
    log_r = mu - special.digamma(h) + np.log(h) + special.digamma(d0 / 2) - np.log(d0 / 2)
    return dict(ratio=float(np.exp(log_r)), d0=d0)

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
