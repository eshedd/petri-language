"""
Articulation-level rendering on top of the fast Pink Trombone port.

An "articulation" is everything a speaker controls on purpose: tongue,
lips, velum, pitch and voice quality (tenseness). The only noise is
motor jitter (imprecise execution of the intended articulation) and the
channel noise added separately by add_noise().
"""
import math
from dataclasses import dataclass, asdict, replace

import numpy as np

from experiments.lib.fastvoc import (BLOCK, GLOTTAL_REFLECTION, LIP_REFLECTION,
                                     WALL_DAMPING, synthesize, tract_targets)

SAMPLE_RATE = 48000   # Pink Trombone's native design rate (see E0 findings)

# Tract losses. The original Pink Trombone is 2-3x over-damped compared with
# human formant bandwidths. Amendment A2 (EXPERIMENTS.md) retunes them to
# median B1/B2/B3 of 56/76/106 Hz (Klatt 1980 defaults: 50/70/110).
ORIGINAL_LOSSES = dict(glottal_reflection=GLOTTAL_REFLECTION,
                       lip_reflection=LIP_REFLECTION, wall_damping=WALL_DAMPING)
HUMAN_LOSSES = dict(glottal_reflection=0.90, lip_reflection=-0.97,
                    wall_damping=0.999)
LOSSES = HUMAN_LOSSES

# (low, high, log-scaled?)
ARTICULATION_RANGES = {
    'tongue_index': (12.0, 29.0, False),
    'tongue_diameter': (2.05, 3.5, False),
    'lips': (0.3, 1.5, False),      # kept open: closure is silence when held
    'velum': (0.01, 0.4, False),
    'pitch': (80.0, 320.0, True),   # Hz, two octaves
    'tenseness': (0.2, 0.95, False),
}
MOTOR_JITTER = 0.02   # std of execution noise, as a fraction of each range


def _to_unit(k, v):
    lo, hi, log = ARTICULATION_RANGES[k]
    if log:
        return (math.log(v) - math.log(lo)) / (math.log(hi) - math.log(lo))
    return (v - lo) / (hi - lo)


def _from_unit(k, u):
    lo, hi, log = ARTICULATION_RANGES[k]
    u = min(max(u, 0.0), 1.0)
    if log:
        return math.exp(math.log(lo) + u * (math.log(hi) - math.log(lo)))
    return lo + u * (hi - lo)


@dataclass(frozen=True)
class Articulation:
    tongue_index: float
    tongue_diameter: float
    lips: float
    velum: float
    pitch: float
    tenseness: float

    @staticmethod
    def random(rng: np.random.Generator) -> 'Articulation':
        return Articulation(**{k: _from_unit(k, rng.uniform())
                               for k in ARTICULATION_RANGES})

    def jittered(self, rng: np.random.Generator,
                 scale: float = MOTOR_JITTER) -> 'Articulation':
        return Articulation(**{
            k: _from_unit(k, _to_unit(k, v) + rng.normal(0, scale))
            for k, v in asdict(self).items()})

    def with_(self, **kw) -> 'Articulation':
        return replace(self, **kw)

    def as_unit_vector(self) -> np.ndarray:
        return np.array([_to_unit(k, v) for k, v in asdict(self).items()])


FAST_SETTLE = 0.03   # with fast_start: lets the waveguide reach steady state


def render(art: Articulation, duration: float = 0.4, settle: float = 0.15,
           seed: int = 0, sample_rate: int = SAMPLE_RATE,
           losses: dict = None, fast_start: bool = False) -> np.ndarray:
    '''
    Render a held articulation. The tract starts at rest and moves toward
    the target, so the first `settle` seconds are dropped. With
    `fast_start`, the tract starts at the target and only FAST_SETTLE
    seconds are dropped (speedup; see E1 methods check).
    '''
    if fast_start:
        settle = FAST_SETTLE
    n_total = int(sample_rate * (duration + settle))
    n_blocks = -(-n_total // BLOCK)
    targets = np.tile(tract_targets(art.tongue_index, art.tongue_diameter,
                                    art.lips), (n_blocks, 1))
    full = lambda v: np.full(n_blocks, float(v))
    noise = np.random.default_rng(seed).random(n_blocks * BLOCK)
    audio = synthesize(targets, full(art.velum), full(art.pitch),
                       full(art.tenseness), noise, float(sample_rate),
                       **(LOSSES if losses is None else losses),
                       init_at_target=fast_start)
    return audio[int(sample_rate * settle):n_total]


def add_noise(audio: np.ndarray, snr_db, rng: np.random.Generator) -> np.ndarray:
    '''Add white noise at the given signal-to-noise ratio (dB); None = clean.'''
    if snr_db is None:
        return audio
    p_noise = np.mean(audio ** 2) / (10 ** (snr_db / 10))
    return audio + rng.normal(0, np.sqrt(p_noise), size=audio.shape)


def render_sequence(arts, segment: float = 0.15, settle: float = 0.15,
                    seed: int = 0, sample_rate: int = SAMPLE_RATE,
                    losses: dict = None) -> np.ndarray:
    """
    Render a sequence of articulation targets, each held as the target for
    `segment` seconds (rounded to whole control blocks; a scalar, or one
    duration per target). The tract moves
    toward each new target at the synthesizer's own speed, so short segments
    may not reach their targets. The tract first settles on the first target
    for `settle` seconds, which are dropped. Pitch and tenseness are taken
    per target.
    """
    segs = segment if np.ndim(segment) else [segment] * len(arts)
    blocks = [max(1, int(round(x * sample_rate / BLOCK))) for x in segs]
    set_blocks = int(math.ceil(settle * sample_rate / BLOCK))
    per = [set_blocks + blocks[0]] + blocks[1:]
    targets = np.concatenate([np.tile(tract_targets(a.tongue_index, a.tongue_diameter,
                                                    a.lips), (n, 1))
                              for a, n in zip(arts, per)])
    col = lambda f: np.concatenate([np.full(n, float(f(a))) for a, n in zip(arts, per)])
    n_blocks = len(targets)
    noise = np.random.default_rng(seed).random(n_blocks * BLOCK)
    audio = synthesize(targets, col(lambda a: a.velum), col(lambda a: a.pitch),
                       col(lambda a: a.tenseness), noise, float(sample_rate),
                       **(LOSSES if losses is None else losses))
    return audio[set_blocks * BLOCK:]
