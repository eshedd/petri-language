"""
Environmental (channel) noise: noise added to the audio before it reaches
the ear. This is distinct from the ear's internal noise (ear.perceive).

Speech-shaped noise (SSN) has the long-term average spectrum (LTAS) of the
agents' own speech, the way human studies build SSN from a talker's
recordings (amendment A3).
"""
import numpy as np
from scipy.signal import welch

from experiments.lib.ear import EAR_SR, to_ear_rate
from experiments.lib.synth import SAMPLE_RATE, Articulation, render

LTAS_NPERSEG = 1024


def speech_ltas(n_utterances: int = 500, seed: int = 4242,
                sr: int = EAR_SR) -> np.ndarray:
    '''Mean power spectral density of random full articulations at the ear's
    sample rate (Welch, nperseg 1024). Returns the PSD on rfft bins.'''
    rng = np.random.default_rng(seed)
    psd = np.zeros(LTAS_NPERSEG // 2 + 1)
    for i in range(n_utterances):
        x = to_ear_rate(render(Articulation.random(rng), seed=i),
                        SAMPLE_RATE, sr)
        x = x / (np.sqrt(np.mean(x ** 2)) + 1e-12)   # equal weight per utterance
        psd += welch(x, fs=sr, nperseg=LTAS_NPERSEG)[1]
    return psd / n_utterances


def shaped_noise(n: int, psd: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    '''Gaussian noise of length n with power spectrum shaped like `psd`.'''
    spec = np.fft.rfft(rng.normal(size=n))
    bins = np.linspace(0, 1, len(spec))
    gain = np.sqrt(np.interp(bins, np.linspace(0, 1, len(psd)), psd))
    return np.fft.irfft(spec * gain, n)


def add_noise(audio: np.ndarray, snr_db, rng: np.random.Generator,
              psd: np.ndarray = None) -> np.ndarray:
    '''
    Add noise at `snr_db` (RMS ratio); None = clean. White noise if `psd`
    is None, otherwise speech-shaped noise with that spectrum.
    '''
    if snr_db is None:
        return audio
    noise = (rng.normal(size=audio.shape) if psd is None
             else shaped_noise(len(audio), psd, rng))
    p_target = np.mean(audio ** 2) / (10 ** (snr_db / 10))
    return audio + noise * np.sqrt(p_target / (np.mean(noise ** 2) + 1e-30))
