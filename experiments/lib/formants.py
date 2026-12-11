"""
Formant measurement by LPC root-finding (as pre-registered for E0b).

F1 and F2 are the lowest two LPC resonances above FMIN Hz whose bandwidth
is below MAX_BW Hz, taken per frame. The token value is the median over
frames that yielded both.
"""
import numpy as np

from experiments.lib.ear import lpc_frames

ORDER = 18     # sr/1000 + 2 at 16 kHz
FMIN = 200.0
MAX_BW = 400.0


def frame_formants(a: np.ndarray, sr: int) -> tuple:
    '''(F1, F2) in Hz from one LPC polynomial; nan where not found.'''
    roots = np.roots(a)
    roots = roots[np.imag(roots) > 0]
    freqs = np.angle(roots) * sr / (2 * np.pi)
    bws = -sr / np.pi * np.log(np.abs(roots))
    keep = np.sort(freqs[(freqs > FMIN) & (bws < MAX_BW)])
    f1 = keep[0] if len(keep) > 0 else np.nan
    f2 = keep[1] if len(keep) > 1 else np.nan
    return f1, f2


def formants(audio: np.ndarray, sr: int, order: int = ORDER) -> tuple:
    '''
    Token (F1, F2) in Hz: median over frames where both were found.
    nan if fewer than half the frames yielded both.
    '''
    A = lpc_frames(audio, sr, order=order)
    ff = np.array([frame_formants(a, sr) for a in A])
    ok = np.all(np.isfinite(ff), axis=1)
    if ok.sum() < 0.5 * len(ff):
        return np.nan, np.nan
    f1, f2 = np.median(ff[ok], axis=0)
    return float(f1), float(f2)
