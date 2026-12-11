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
from scipy.fft import dct
from scipy.linalg import solve_toeplitz
from scipy.signal import get_window, resample_poly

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


def lpc_cepstrum(audio: np.ndarray, sr: int, n_ceps: int = 13,
                 n_filters: int = 26, frame_ms: float = 25,
                 hop_ms: float = 10, order: int = None) -> np.ndarray:
    '''
    Like mfcc(), but each frame's spectrum is replaced by its LPC envelope,
    which keeps the resonances (formants) and drops harmonic fine structure,
    i.e. pitch. LPC order follows the textbook rule sr/1000 + 2.
    '''
    order = order or int(sr / 1000) + 2
    audio = audio / (np.sqrt(np.mean(audio ** 2)) + 1e-12)
    audio = np.append(audio[0], audio[1:] - 0.97 * audio[:-1])  # pre-emphasis
    frames, frame = _frames(audio, sr, frame_ms, hop_ms)
    frames = frames * get_window('hamming', frame)
    n_fft = 1 << (frame - 1).bit_length()
    envs = np.empty((len(frames), n_fft // 2 + 1))
    for t, f in enumerate(frames):
        r = np.correlate(f, f, 'full')[frame - 1:frame + order]
        r[0] *= 1 + 1e-6  # tiny ridge for numerical stability
        a = solve_toeplitz(r[:order], -r[1:order + 1])
        envs[t] = 1.0 / (np.abs(np.fft.rfft(np.concatenate([[1.0], a]), n_fft)) ** 2 + 1e-12)
    log_mel = np.log(envs @ mel_filterbank(n_filters, n_fft, sr).T + 1e-10)
    return dct(log_mel, type=2, axis=1, norm='ortho')[:, 1:n_ceps]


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
    f0s = []
    for f in frames * get_window('hann', frame):
        spec = np.fft.rfft(f, n_fft)
        r = np.fft.irfft(np.abs(spec) ** 2)[:hi + 2]
        if r[0] <= 0:
            continue
        r = r / r[0]
        seg = r[lo:hi + 1]
        best = seg.max()
        if best < 0.3:
            continue
        # local maxima within 10% of best, take the shortest lag
        cands = [k for k in range(1, len(seg) - 1)
                 if seg[k] >= seg[k - 1] and seg[k] >= seg[k + 1]
                 and seg[k] >= 0.9 * best]
        k = cands[0] if cands else int(np.argmax(seg))
        lag = lo + k
        # parabolic interpolation around the peak
        a, b, c = r[lag - 1], r[lag], r[lag + 1]
        denom = a - 2 * b + c
        lag = lag + (0.5 * (a - c) / denom if denom != 0 else 0)
        f0s.append(sr / lag)
    return float(np.median(f0s)) if f0s else float('nan')


ENVELOPES = {'mfcc': mfcc, 'lpc': lpc_cepstrum}


def to_ear_rate(audio: np.ndarray, sr_in: int, sr_ear: int = EAR_SR) -> np.ndarray:
    if sr_in == sr_ear:
        return audio
    g = gcd(sr_in, sr_ear)
    return resample_poly(audio, sr_ear // g, sr_in // g)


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
