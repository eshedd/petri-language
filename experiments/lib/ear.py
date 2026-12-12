"""
A fixed, non-learned "ear".

Two channels, roughly as human hearing separates them:
  envelope: spectral shape (vowel quality, nasality, breathiness),
            via MFCC or the smoother LPC-envelope cepstrum
  pitch:    log2 F0 from an autocorrelation pitch tracker

Loudness is removed (RMS normalization, c0 dropped) so volume cannot act
as a Clever Hans cue.
"""
from math import gcd

import numpy as np
from numba import njit
from scipy.fft import dct
from scipy.signal import firwin, get_window, resample_poly

EAR_SR = 16000


def _hz_to_mel(f):
    return 2595 * np.log10(1 + f / 700)


def _mel_to_hz(m):
    return 700 * (10 ** (m / 2595) - 1)


_FB_CACHE = {}


def mel_filterbank(n_filters: int, n_fft: int, sr: int,
                   fmin: float = 50, fmax: float = None) -> np.ndarray:
    key = (n_filters, n_fft, sr, fmin, fmax)
    if key in _FB_CACHE:
        return _FB_CACHE[key]
    fmax = fmax or sr / 2
    mels = np.linspace(_hz_to_mel(fmin), _hz_to_mel(fmax), n_filters + 2)
    bins = np.floor((n_fft + 1) * _mel_to_hz(mels) / sr).astype(int)
    fb = np.zeros((n_filters, n_fft // 2 + 1))
    for i in range(1, n_filters + 1):
        left, center, right = bins[i - 1], bins[i], bins[i + 1]
        for k in range(left, center):
            fb[i - 1, k] = (k - left) / max(center - left, 1)
        for k in range(center, right):
            fb[i - 1, k] = (right - k) / max(right - center, 1)
    _FB_CACHE[key] = fb
    return fb


def _frames(audio, sr, frame_ms, hop_ms):
    frame = int(sr * frame_ms / 1000)
    hop = int(sr * hop_ms / 1000)
    n_frames = 1 + (len(audio) - frame) // hop
    idx = np.arange(frame)[None, :] + hop * np.arange(n_frames)[:, None]
    return audio[idx], frame


def mfcc(audio: np.ndarray, sr: int, n_ceps: int = 13, n_filters: int = 26,
         frame_ms: float = 25, hop_ms: float = 10) -> np.ndarray:
    '''(n_frames, n_ceps - 1) MFCCs, c0 excluded.'''
    audio = audio / (np.sqrt(np.mean(audio ** 2)) + 1e-12)
    frames, frame = _frames(audio, sr, frame_ms, hop_ms)
    n_fft = 1 << (frame - 1).bit_length()
    power = np.abs(np.fft.rfft(frames * get_window('hamming', frame), n_fft)) ** 2
    log_mel = np.log(power @ mel_filterbank(n_filters, n_fft, sr).T + 1e-10)
    return dct(log_mel, type=2, axis=1, norm='ortho')[:, 1:n_ceps]


@njit(cache=True)
def lpc_batch(frames: np.ndarray, order: int) -> np.ndarray:
    '''
    LPC polynomial [1, a1..a_order] for each (already windowed) frame:
    autocorrelation, then Levinson-Durbin. Same solution as
    scipy.linalg.solve_toeplitz(r[:order], -r[1:order+1]).
    '''
    n, L = frames.shape
    out = np.zeros((n, order + 1))
    r = np.zeros(order + 1)
    a = np.zeros(order + 1)
    prev = np.zeros(order + 1)
    for t in range(n):
        for k in range(order + 1):
            acc = 0.0
            for i in range(L - k):
                acc += frames[t, i] * frames[t, i + k]
            r[k] = acc
        r[0] *= 1 + 1e-6  # tiny ridge for numerical stability
        a[:] = 0.0
        a[0] = 1.0
        err = r[0]
        for i in range(1, order + 1):
            if err <= 0:
                break
            acc = r[i]
            for j in range(1, i):
                acc += a[j] * r[i - j]
            k = -acc / err
            prev[:] = a
            for j in range(1, i):
                a[j] = prev[j] + k * prev[i - j]
            a[i] = k
            err *= 1 - k * k
        out[t] = a
    return out


def lpc_frames(audio: np.ndarray, sr: int, frame_ms: float = 25,
               hop_ms: float = 10, order: int = None) -> np.ndarray:
    '''Per-frame LPC polynomials (RMS-normalized, pre-emphasized, Hamming).'''
    order = order or int(sr / 1000) + 2
    audio = audio / (np.sqrt(np.mean(audio ** 2)) + 1e-12)
    audio = np.append(audio[0], audio[1:] - 0.97 * audio[:-1])  # pre-emphasis
    frames, frame = _frames(audio, sr, frame_ms, hop_ms)
    return lpc_batch(np.ascontiguousarray(frames * get_window('hamming', frame)),
                     order)


def lpc_cepstrum(audio: np.ndarray, sr: int, n_ceps: int = 13,
                 n_filters: int = 26, frame_ms: float = 25,
                 hop_ms: float = 10, order: int = None) -> np.ndarray:
    '''
    Like mfcc(), but each frame's spectrum is replaced by its LPC envelope,
    which keeps the resonances (formants) and drops harmonic fine structure,
    i.e. pitch. LPC order follows the textbook rule sr/1000 + 2.
    '''
    A = lpc_frames(audio, sr, frame_ms, hop_ms, order)
    frame = int(sr * frame_ms / 1000)
    n_fft = 1 << (frame - 1).bit_length()
    envs = 1.0 / (np.abs(np.fft.rfft(A, n_fft, axis=1)) ** 2 + 1e-12)
    log_mel = np.log(envs @ mel_filterbank(n_filters, n_fft, sr).T + 1e-10)
    return dct(log_mel, type=2, axis=1, norm='ortho')[:, 1:n_ceps]


@njit(cache=True)
def _pick_f0(R, lo, hi, sr):
    '''Per-frame F0 from autocorrelations R (frames, lags); nan = unvoiced.'''
    n = R.shape[0]
    out = np.full(n, np.nan)
    for t in range(n):
        r0 = R[t, 0]
        if r0 <= 0:
            continue
        best = -np.inf
        best_k = 0
        for k in range(hi - lo + 1):
            v = R[t, lo + k] / r0
            if v > best:
                best = v
                best_k = k
        if best < 0.3:
            continue
        # shortest local maximum within 10% of the best (octave-down guard)
        chosen = -1
        for k in range(1, hi - lo):
            v = R[t, lo + k] / r0
            if (v >= R[t, lo + k - 1] / r0 and v >= R[t, lo + k + 1] / r0
                    and v >= 0.9 * best):
                chosen = k
                break
        if chosen == -1:
            chosen = best_k
        lag = lo + chosen
        a = R[t, lag - 1] / r0
        b = R[t, lag] / r0
        c = R[t, lag + 1] / r0
        denom = a - 2 * b + c
        frac = 0.5 * (a - c) / denom if denom != 0 else 0.0
        out[t] = sr / (lag + frac)
    return out


def estimate_f0(audio: np.ndarray, sr: int, fmin: float = 60,
                fmax: float = 500, frame_ms: float = 40,
                hop_ms: float = 10) -> float:
    '''
    Median F0 (Hz) over frames, from normalized autocorrelation. Takes the
    shortest lag whose peak is within 10% of the best, which guards against
    octave-down errors. Returns nan if no frame looks voiced.
    '''
    frames, frame = _frames(audio - audio.mean(), sr, frame_ms, hop_ms)
    lo, hi = int(sr / fmax), int(sr / fmin)
    n_fft = 1 << (2 * frame - 1).bit_length()
    spec = np.fft.rfft(frames * get_window('hann', frame), n_fft, axis=1)
    R = np.ascontiguousarray(np.fft.irfft(np.abs(spec) ** 2, axis=1)[:, :hi + 2])
    f0s = _pick_f0(R, lo, hi, float(sr))
    f0s = f0s[np.isfinite(f0s)]
    return float(np.median(f0s)) if len(f0s) else float('nan')


ENVELOPES = {'mfcc': mfcc, 'lpc': lpc_cepstrum}


_RESAMPLE_FIR = {}


def to_ear_rate(audio: np.ndarray, sr_in: int, sr_ear: int = EAR_SR) -> np.ndarray:
    '''Resample to the ear's rate. The anti-alias filter is the one
    resample_poly designs by default (firwin, Kaiser beta 5), cached instead
    of re-designed on every call; output is bit-identical.'''
    if sr_in == sr_ear:
        return audio
    g = gcd(sr_in, sr_ear)
    up, down = sr_ear // g, sr_in // g
    key = (up, down)
    if key not in _RESAMPLE_FIR:
        m = max(up, down)
        _RESAMPLE_FIR[key] = firwin(2 * 10 * m + 1, 1.0 / m, window=('kaiser', 5.0))
    return resample_poly(audio, up, down, window=_RESAMPLE_FIR[key])


def hear(audio: np.ndarray, sr: int, envelope: str = 'lpc',
         pitch: bool = True) -> np.ndarray:
    '''
    Feature vector for a held sound (audio already at the ear's rate):
    envelope cepstra mean + std over time, then log2 F0 if pitch=True.
    '''
    e = ENVELOPES[envelope](audio, sr)
    feats = [e.mean(axis=0), e.std(axis=0)]
    if pitch:
        f0 = estimate_f0(audio, sr)
        feats.append([np.log2(f0) if np.isfinite(f0) else 0.0])
    return np.concatenate(feats)


# ---------------------------------------------------------------------------
# Auditory ear (v3): ERB-spaced excitation pattern + pitch + internal noise.
# A psychoacoustic model rather than an engineering envelope. Its
# discrimination thresholds are set by internal noise, calibrated to human
# JNDs (see experiments/e0c_ear.py).
# ---------------------------------------------------------------------------

def erb_bandwidth(f):
    '''Glasberg & Moore (1990) equivalent rectangular bandwidth, Hz.'''
    return 24.7 * (4.37 * f / 1000 + 1)


def erb_number(f):
    return 21.4 * np.log10(4.37 * f / 1000 + 1)


def erb_number_to_hz(e):
    return (10 ** (e / 21.4) - 1) * 1000 / 4.37


ERB_FMIN, ERB_FMAX = 50.0, 7500.0
_ROEX_CACHE = {}


def roex_filterbank(n_fft: int, sr: int, spacing: float = 1.0) -> tuple:
    '''
    Rounded-exponential (roex(p)) auditory filters (Patterson et al. 1982),
    centers spaced `spacing` ERB apart from ERB_FMIN to ERB_FMAX.
    Returns (weights (n_ch, n_fft//2+1), center frequencies).
    '''
    key = (n_fft, sr, spacing)
    if key not in _ROEX_CACHE:
        e = np.arange(erb_number(ERB_FMIN), erb_number(ERB_FMAX) + 1e-9, spacing)
        fc = erb_number_to_hz(e)
        f = np.fft.rfftfreq(n_fft, 1 / sr)
        p = 4 * fc / erb_bandwidth(fc)
        g = np.abs(f[None, :] - fc[:, None]) / fc[:, None]
        W = (1 + p[:, None] * g) * np.exp(-p[:, None] * g)
        # zero weights below -100 dB: inaudible, and the tiny tail values are
        # denormal floats that make the matmul ~1000x slower
        W[W < 1e-10] = 0.0
        _ROEX_CACHE[key] = (W, fc)
    return _ROEX_CACHE[key]


def excitation_pattern(audio: np.ndarray, sr: int, frame_ms: float = 25,
                       hop_ms: float = 10) -> np.ndarray:
    '''(n_frames, n_channels) excitation in dB, after RMS normalization.'''
    audio = audio / (np.sqrt(np.mean(audio ** 2)) + 1e-12)
    frames, frame = _frames(audio, sr, frame_ms, hop_ms)
    n_fft = 1 << (frame - 1).bit_length()
    power = np.abs(np.fft.rfft(frames * get_window('hann', frame), n_fft,
                               axis=1)) ** 2
    W, _ = roex_filterbank(n_fft, sr)
    return 10 * np.log10(power @ W.T + 1e-12)


def estimate_f0_sift(audio: np.ndarray, sr: int, fmin: float = 60,
                     fmax: float = 500, frame_ms: float = 40,
                     hop_ms: float = 10, dec_sr: int = 4000,
                     order: int = 6) -> float:
    '''
    SIFT pitch tracker (Markel 1972): low-pass/decimate to `dec_sr`, LPC
    inverse-filter each frame to remove formant structure, then
    autocorrelate the residual (same peak picking as estimate_f0()).
    Avoids plain autocorrelation's formant-pull bias (e.g. F1 near 2*F0).
    4 kHz / order 6 was chosen on instrument tests (EXPERIMENTS.md, E0c
    instrument notes): spurious pitch change from formant shifts <= 1.3
    cents, no false unvoiced on Pink Trombone, 1.3% gross errors.
    '''
    x = to_ear_rate(audio - audio.mean(), sr, dec_sr)
    frames, frame = _frames(x, dec_sr, frame_ms, hop_ms)
    win = get_window('hann', frame)
    wf = np.ascontiguousarray(frames * win)
    A = lpc_batch(wf, order)
    resid = np.empty_like(wf)
    for t in range(len(wf)):
        resid[t] = np.convolve(wf[t], A[t])[:frame]
    resid *= win
    lo, hi = int(dec_sr / fmax), int(dec_sr / fmin)
    n_fft = 1 << (2 * frame - 1).bit_length()
    spec = np.fft.rfft(resid, n_fft, axis=1)
    R = np.ascontiguousarray(np.fft.irfft(np.abs(spec) ** 2, axis=1)[:, :hi + 2])
    f0s = _pick_f0(R, lo, hi, float(dec_sr))
    f0s = f0s[np.isfinite(f0s)]
    return float(np.median(f0s)) if len(f0s) else float('nan')


def hear_auditory(audio: np.ndarray, sr: int) -> np.ndarray:
    '''
    Noise-free percept of a held sound: mean excitation pattern (dB per ERB
    channel), then pitch in semitones re 100 Hz (0 if unvoiced).
    Internal noise is added separately by perceive().
    '''
    pattern = excitation_pattern(audio, sr).mean(axis=0)
    f0 = estimate_f0_sift(audio, sr)
    st = 12 * np.log2(f0 / 100.0) if np.isfinite(f0) else 0.0
    return np.concatenate([pattern, [st]])


def perceive(percept: np.ndarray, rng: np.random.Generator,
             sigma_db: float, sigma_st: float) -> np.ndarray:
    '''One noisy presentation: independent Gaussian internal noise on every
    excitation channel (dB) and on pitch (semitones).'''
    noise = np.concatenate([rng.normal(0, sigma_db, len(percept) - 1),
                            rng.normal(0, sigma_st, 1)])
    return percept + noise


def noise_scaled(percept: np.ndarray, sigma_db: float,
                 sigma_st: float) -> np.ndarray:
    '''Percept in internal-noise units, where Euclidean distance is d'.'''
    scale = np.concatenate([np.full(len(percept) - 1, 1 / sigma_db),
                            [1 / sigma_st]])
    return percept * scale
