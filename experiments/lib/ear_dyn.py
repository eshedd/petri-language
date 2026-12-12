"""
Time-aware ear (E0e): keeps the A4 excitation pattern per frame instead of
averaging it.

  sequence()   noise-free percept: (n_frames, 31) excitation in dB
               (25 ms frames, 10 ms hop, RMS-normalized, as in A4)
  perceive()   one noisy presentation: independent Gaussian internal noise
               (sigma_frame dB) on every frame and channel
  Listener     learns from labelled noisy percepts: a Mahalanobis whitener
               from the pooled within-category covariance of token-mean
               patterns (as the A4 listener), applied to every frame;
               recognition = category whose K_NEAREST closest exemplars have
               the smallest mean DTW distance (template matching, Jurgens &
               Brand 2009; "focus on small distances, neglect outliers")

DTW: Euclidean frame distance in the whitened space, symmetric steps
(match, insertion, deletion), total cost divided by (n + m). Amendment
E0e-A1: a match step is weighted 2 (Sakoe & Chiba 1978 symmetric form), so
every path's weights sum to n + m and the normalized cost is a true
per-frame average, insensitive to length mismatch. (The original E0e ear
weighted it 1, which made the cost grow with length mismatch alone.)
Pitch is not used (vowel benchmarks; see EXPERIMENTS.md E0e).
"""
import numpy as np
from numba import njit

from experiments.lib.ear import excitation_pattern

K_NEAREST = 5
DIAG_WEIGHT = 2.0     # E0e-A1 (was 1.0 in E0e)
# E0h: warping penalty kappa. Stretch/squash steps cost (1 + kappa) * c, a match
# step 2 * c. kappa = 0 is the E0e-A1 ear; kappa = 1 ranks paths exactly as the
# original E0e ear (all costs x2), so both earlier ears are members of this family.
KAPPA = 0.0
# E0i: weight of spectral-change (delta) features appended to whitened frames.
DELTA_W = 0.0


def sequence(audio, sr):
    return excitation_pattern(audio, sr)


def perceive(seq, rng, sigma_frame):
    return seq + rng.normal(0, sigma_frame, seq.shape)


@njit(cache=True)
def dtw(a, b, kappa=0.0):
    n, m = a.shape[0], b.shape[0]
    D = np.full((n + 1, m + 1), np.inf)
    D[0, 0] = 0.0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            s = 0.0
            for k in range(a.shape[1]):
                d = a[i - 1, k] - b[j - 1, k]
                s += d * d
            c = np.sqrt(s)
            best = D[i - 1, j - 1] + (DIAG_WEIGHT - 1.0) * c
            if D[i - 1, j] + kappa * c < best:
                best = D[i - 1, j] + kappa * c
            if D[i, j - 1] + kappa * c < best:
                best = D[i, j - 1] + kappa * c
            D[i, j] = c + best
    return D[n, m] / (n + m)


def whitener(train, labels, shrink=1e-6):
    '''Mahalanobis whitener from pooled within-category covariance of
    token-mean patterns.'''
    means = np.array([t.mean(0) for t in train])
    labels = np.asarray(labels)
    resid = np.concatenate([means[labels == c] - means[labels == c].mean(0)
                            for c in np.unique(labels)])
    cov = resid.T @ resid / max(len(resid) - len(np.unique(labels)), 1)
    cov += shrink * np.trace(cov) / len(cov) * np.eye(len(cov))
    v, V = np.linalg.eigh(cov)
    return means.mean(0), V @ np.diag(v ** -0.5) @ V.T


def add_deltas(x, w):
    '''E0i: append w * spectral-change features (regression deltas over +-2
    frames, as in standard speech recognition) to whitened frames x (T, F).'''
    if w == 0:
        return x
    p = np.concatenate([x[:1], x[:1], x, x[-1:], x[-1:]])
    d = (2 * (p[4:] - p[:-4]) + (p[3:-1] - p[1:-3])) / 10.0
    return np.ascontiguousarray(np.hstack([x, w * d]))


class Listener:
    def __init__(self, train, labels, kappa=KAPPA, delta_w=DELTA_W):
        self.kappa, self.delta_w = kappa, delta_w
        self.labels = np.asarray(labels)
        self.mu, self.W = whitener(train, labels)
        self.train = [add_deltas(np.ascontiguousarray((t - self.mu) @ self.W), delta_w) for t in train]
        self.cats = np.unique(self.labels)

    def classify(self, seq):
        x = add_deltas(np.ascontiguousarray((seq - self.mu) @ self.W), self.delta_w)
        d = np.array([dtw(x, t, self.kappa) for t in self.train])
        score = [np.mean(np.sort(d[self.labels == c])[:K_NEAREST]) for c in self.cats]
        return self.cats[int(np.argmin(score))]


@njit(cache=True)
def dtw_matrix(X, Y, kappa=0.0):
    '''DTW distances between every token in X (n, T, F) and Y (m, T2, F).'''
    out = np.empty((X.shape[0], Y.shape[0]))
    for i in range(X.shape[0]):
        for j in range(Y.shape[0]):
            out[i, j] = dtw(X[i], Y[j], kappa)
    return out


@njit(cache=True)
def dtw_matrix_len(X, lx, Y, ly, kappa=0.0):
    '''As dtw_matrix, for zero-padded tokens with true lengths lx, ly.'''
    out = np.empty((X.shape[0], Y.shape[0]))
    for i in range(X.shape[0]):
        for j in range(Y.shape[0]):
            out[i, j] = dtw(X[i, :lx[i]], Y[j, :ly[j]], kappa)
    return out
