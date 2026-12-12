"""
Minimal cascade formant synthesizer (after Klatt 1980), used only as a
psychophysics instrument: it can shift one formant by an exact amount, which
the Pink Trombone cannot. This is how human formant thresholds were
measured (synthetic vowels).

Source: impulse train at F0 shaped by a 2-pole lowpass (glottal roll-off,
-12 dB/oct). Then cascade resonators F1..F5, then +6 dB/oct radiation
(first difference). Net spectral slope is about -6 dB/oct.
"""
import numpy as np
from numba import njit
from scipy.signal import lfilter

# Peterson & Barney (1952) adult-male averages (F1, F2, F3), Hz, as widely
# reproduced from their table (not re-checked against the original).
PB_MALE = {
    'i': (270, 2290, 3010),
    'I': (390, 1990, 2550),
    'E': (530, 1840, 2480),
    'ae': (660, 1720, 2410),
    'a': (730, 1090, 2440),
    'c': (570, 840, 2410),
    'U': (440, 1020, 2240),
    'u': (300, 870, 2240),
    'uh': (640, 1190, 2390),
    'er': (490, 1350, 1690),
}
# The five-vowel subset used for the E0c JND calibration.
VOWELS = {k: PB_MALE[k] for k in ('i', 'ae', 'a', 'u', 'uh')}
F4, F5 = 3300.0, 3750.0
BANDWIDTHS = (60.0, 90.0, 150.0, 200.0, 200.0)


def _resonator(x, f, bw, sr):
    '''Klatt digital resonator: y = A x + B y[-1] + C y[-2].'''
    T = 1.0 / sr
    C = -np.exp(-2 * np.pi * bw * T)
    B = 2 * np.exp(-np.pi * bw * T) * np.cos(2 * np.pi * f * T)
    A = 1 - B - C
    return lfilter([A], [1, -B, -C], x)


def vowel(formants, f0=120.0, duration=0.4, sr=16000, settle=0.05):
    '''
    Steady synthetic vowel. `formants` = (F1, F2, F3[, F4, F5]) in Hz.
    The first `settle` seconds (filter start-up) are dropped.
    '''
    n = int(sr * (duration + settle))
    src = np.zeros(n)
    period = sr / f0
    src[(np.arange(0, n / period) * period).astype(int)] = 1.0
    x = _resonator(src, 0.0, 100.0, sr)           # glottal roll-off
    fs = list(formants) + [F4, F5][len(formants) - 3:]
    for f, bw in zip(fs, BANDWIDTHS):
        x = _resonator(x, f, bw, sr)
    x = np.diff(x, prepend=0.0)                   # lip radiation
    x = x[int(sr * settle):]
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-12)


@njit(cache=True)
def _tv_resonator(x, f, bw, sr):
    """Klatt resonator with per-sample centre frequency f[n] (Hz)."""
    y = np.zeros_like(x)
    T = 1.0 / sr
    C = -np.exp(-2 * np.pi * bw * T)
    r = np.exp(-np.pi * bw * T)
    y1 = 0.0
    y2 = 0.0
    for n in range(len(x)):
        B = 2 * r * np.cos(2 * np.pi * f[n] * T)
        A = 1 - B - C
        yn = A * x[n] + B * y1 + C * y2
        y[n] = yn
        y2 = y1
        y1 = yn
    return y


def vowel_track(times, tracks, f0=120.0, duration=0.3, sr=16000, settle=0.05):
    """
    Vowel whose formants follow `tracks` (n_points, 3: F1-F3 in Hz) at
    `times` (fractions of the duration, increasing). Formants are linearly
    interpolated per sample and held flat before the first and after the
    last point; F4/F5 fixed as in `vowel`. Same source and radiation as
    `vowel`. The first `settle` seconds are rendered at the first point's
    formants and dropped.
    """
    n_set, n_dur = int(sr * settle), int(sr * duration)
    n = n_set + n_dur
    src = np.zeros(n)
    period = sr / f0
    idx = (np.arange(0, n / period) * period).astype(int)
    src[idx[idx < n]] = 1.0
    x = _resonator(src, 0.0, 100.0, sr)
    tt = np.concatenate([np.zeros(n_set), np.arange(n_dur) / max(n_dur - 1, 1)])
    tracks = np.asarray(tracks, float)
    for k in range(3):
        f = np.interp(tt, np.asarray(times, float), tracks[:, k])
        x = _tv_resonator(x, f, BANDWIDTHS[k], float(sr))
    for fk, bw in zip((F4, F5), BANDWIDTHS[3:]):
        x = _resonator(x, fk, bw, sr)
    x = np.diff(x, prepend=0.0)
    x = x[n_set:]
    return x / (np.sqrt(np.mean(x ** 2)) + 1e-12)
