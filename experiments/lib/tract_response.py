"""
Direct measurement of the Pink Trombone tract's resonances: replace the
glottal source with a single impulse (after the tract has settled into the
target shape), take the transfer function, and read resonance frequencies
and -3 dB bandwidths from it. This avoids LPC's bandwidth bias.
"""
import numpy as np
from scipy.signal import find_peaks

from experiments.lib.fastvoc import BLOCK, synthesize, tract_targets
from experiments.lib.synth import LOSSES, SAMPLE_RATE


def impulse_response(art, sr=SAMPLE_RATE, settle=0.15, length=0.25, **losses):
    n0 = int(sr * settle)
    n_total = n0 + int(sr * length)
    n_blocks = -(-n_total // BLOCK)
    targets = np.tile(tract_targets(art.tongue_index, art.tongue_diameter,
                                    art.lips), (n_blocks, 1))
    full = lambda v: np.full(n_blocks, float(v))
    src = np.zeros(n_blocks * BLOCK)
    src[n0] = 1.0
    out = synthesize(targets, full(art.velum), full(140.0), full(0.6),
                     np.zeros(n_blocks * BLOCK), sr, source=src,
                     **{**LOSSES, **losses})
    return out[n0:n_total]


def resonances(h, sr=SAMPLE_RATE, fmax=5000.0, n_fft=1 << 19, k=3):
    '''
    Lowest k resonances (Hz) and their -3 dB bandwidths (Hz) from an impulse
    response. Bandwidth is nan where a -3 dB point isn't reached before the
    neighbouring valley (merged peaks).
    '''
    H = np.abs(np.fft.rfft(h, n_fft)) ** 2
    f = np.fft.rfftfreq(n_fft, 1 / sr)
    m = f < fmax
    H, f = H[m], f[m]
    db = 10 * np.log10(H + 1e-30)
    peaks, _ = find_peaks(db, prominence=3)
    out = []
    for p in peaks[:k]:
        half = H[p] / 2
        lo = p
        while lo > 0 and H[lo] > half and not (H[lo - 1] > H[lo] and lo < p):
            lo -= 1
        hi = p
        while hi < len(H) - 1 and H[hi] > half and not (H[hi + 1] > H[hi] and hi > p):
            hi += 1
        if H[lo] > half or H[hi] > half:
            bw = np.nan
        else:
            # linear interpolation of the half-power crossings
            flo = np.interp(half, [H[lo], H[lo + 1]], [f[lo], f[lo + 1]])
            fhi = np.interp(half, [H[hi], H[hi - 1]], [f[hi], f[hi - 1]])
            bw = fhi - flo
        out.append((float(f[p]), float(bw)))
    while len(out) < k:
        out.append((np.nan, np.nan))
    return out
