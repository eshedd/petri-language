"""
Shared pieces for agents whose words are sequences of articulatory targets
(E3c copying check, E6 moving-word naming game).

Production: each target jittered (tract jitter 3.9%), segment durations
jittered (lognormal CV 0.10), 450 ms per word, voice fixed (140 Hz, 0.6),
+5 dB speech-shaped noise (agents' LTAS).

Hearing: the chosen ear (EXPERIMENTS.md E0i): excitation frames + sensory
noise sigma_s, whitened by a metric learned from the agent's own babble,
spectral-change features with weight w, DTW with warping penalty kappa.
Stored exemplars get extra memory noise sigma_m. Recognition: category whose
K_NEAREST (5) exemplars are nearest on average.
"""
import json
from collections import deque
from pathlib import Path

import numpy as np

import experiments.e1_naming_game as E
from experiments.lib import ear_dyn as ED
from experiments.lib.ear import EAR_SR, to_ear_rate
from experiments.lib.noise import add_noise
from experiments.lib.synth import (ARTICULATION_RANGES, SAMPLE_RATE, Articulation,
                                   _from_unit, render_sequence)

WORD_S, TIMING_CV, JITTER, SNR = 0.45, 0.10, 0.039, 5
KEYS = ['tongue_index', 'tongue_diameter', 'lips', 'velum']
BABBLE, SELF_HEARINGS = 200, 5
STEP = 0.08                    # local-search step (unit articulation space)
# Variable-length words (E3v): k <= 0 means each word has 1..LMAX targets,
# each held SEG_S seconds (set via env so spawned workers inherit it).
# Unset, words have a fixed total duration WORD_S (E3c-E6 behaviour).
import os as _os
SEG_S = float(_os.environ['SEQ_SEG_S']) if _os.environ.get('SEQ_SEG_S') else None
LMAX = int(_os.environ.get('SEQ_LMAX', 6))


def load_ear(path=None):
    '''Chosen ear parameters written by the overnight ear chain ($EAR_FILE overrides).'''
    import os
    path = path or os.environ.get('EAR_FILE',
                                  '/private/tmp/claude-501/s/113589755441/scratchpad/chain/ear.txt')
    kv = dict(x.split('=') for x in Path(path).read_text().split())
    return dict(kappa=float(kv['K']), delta_w=float(kv['W']),
                sigma_s=float(kv['S']), sigma_m=float(kv['M']))


def to_unit(a):
    return np.array([(getattr(a, k) - ARTICULATION_RANGES[k][0]) /
                     (ARTICULATION_RANGES[k][1] - ARTICULATION_RANGES[k][0]) for k in KEYS])


def from_unit(u, like):
    return E.voiced(like.with_(**{k: _from_unit(k, float(np.clip(x, 0, 1))) for k, x in zip(KEYS, u)}))


def random_word(rng, k):
    if k <= 0:                                          # variable length (E3v)
        k = int(rng.integers(1, LMAX + 1))
    return [E.voiced(Articulation.random(rng)) for _ in range(k)]


def mutate(word, rng, step=STEP):
    '''Variable-length local-search move (E3v): with equal probability nudge a
    target, insert a copy of a neighbouring target (nudged), or delete a
    target. Insert/delete are skipped at the length limits (then nudge).'''
    move = int(rng.integers(3))
    if move == 1 and len(word) < LMAX:
        w = list(word)
        i = int(rng.integers(len(w) + 1))
        src = w[min(i, len(w) - 1)]
        d = rng.normal(size=len(KEYS))
        w.insert(i, from_unit(to_unit(src) + step * d / np.linalg.norm(d), src))
        return w
    if move == 2 and len(word) > 1:
        w = list(word)
        del w[int(rng.integers(len(w)))]
        return w
    return nudge(word, rng, step)


def nudge(word, rng, step=STEP):
    '''Copy of word with one random target moved by a random step.'''
    w = list(word)
    i = int(rng.integers(len(w)))
    d = rng.normal(size=len(KEYS))
    w[i] = from_unit(to_unit(w[i]) + step * d / np.linalg.norm(d), w[i])
    return w


def produce(word, rng, psd):
    '''Audio (16 kHz) of one production of word, as it arrives at a listener.'''
    n = len(word)
    sd = np.sqrt(np.log(1 + TIMING_CV ** 2))
    segs = (SEG_S if SEG_S else WORD_S / n) * np.exp(rng.normal(-sd ** 2 / 2, sd, n))
    prod = [E.voiced(a.jittered(rng, scale=JITTER)) for a in word]
    x = to_ear_rate(render_sequence(prod, segment=segs, seed=int(rng.integers(2 ** 31))),
                    SAMPLE_RATE, EAR_SR)
    return add_noise(x, SNR, rng, psd=psd)


class Ear:
    '''One agent's ear: metric learned from its own babble, then fixed.'''

    def __init__(self, params, babble_seqs, babble_labels):
        self.p = params
        self.mu, self.W = ED.whitener(babble_seqs, babble_labels)

    def raw(self, audio, rng):
        '''Noisy percept (sensory noise), before whitening.'''
        return ED.perceive(ED.sequence(audio, EAR_SR), rng, self.p['sigma_s'])

    def feat(self, raw, rng=None, memory=False):
        '''Whitened + delta features; memory=True adds memory noise first.'''
        if memory:
            raw = ED.perceive(raw, rng, self.p['sigma_m'])
        x = np.ascontiguousarray((raw - self.mu) @ self.W)
        return ED.add_deltas(x, self.p['delta_w'])

    def dist(self, x, exemplars):
        '''Mean of the K_NEAREST smallest DTW distances from x to exemplars.'''
        if not exemplars:
            return np.inf
        d = np.sort([ED.dtw(x, e, self.p['kappa']) for e in exemplars])
        return float(d[:ED.K_NEAREST].mean())


def babble(rng, k, psd, params, n=None):
    '''Babble repertoire: BABBLE random k-target words, each heard
    SELF_HEARINGS times through the channel. Returns (words, ear,
    per-item list of feature percepts).'''
    words = [random_word(rng, k) for _ in range(n or BABBLE)]
    raws = [[ED.perceive(ED.sequence(produce(w, rng, psd), EAR_SR), rng, params['sigma_s'])
             for _ in range(SELF_HEARINGS)] for w in words]
    ear = Ear(params, [r for rs in raws for r in rs],
              [i for i, rs in enumerate(raws) for _ in rs])
    feats = [[ear.feat(r) for r in rs] for rs in raws]
    return words, ear, feats


def imitate(target, rng, psd, ear, words, feats, steps, repel=(), start=None, n_percepts=1, n_judge=1,
            var=False):
    '''Choose a word whose own productions sound like the exemplars in
    `target` (list of feature percepts), optionally away from competitors:
    objective J = D(c, target) - sum(b * D(c, other)) for (b, other) in repel.
    Start: `start` if given, else the babble item with the best J on its first
    self-percept. Then `steps` accept-if-better local-search steps, each
    candidate judged on one fresh self-heard production.
    E3e: n_percepts > 1 scores each babble item by its mean J over its first
    n_percepts stored self-percepts; n_judge > 1 judges a word by its mean J
    over n_judge fresh productions. Defaults reproduce the original.'''
    def J_feat(x):
        return ear.dist(x, target) - sum(b * ear.dist(x, o) for b, o in repel if o)

    def J_word(w):
        return float(np.mean([J_feat(ear.feat(ear.raw(produce(w, rng, psd), rng)))
                              for _ in range(n_judge)]))

    if start is None:
        scores = ([J_feat(f[0]) for f in feats] if n_percepts == 1 else
                  [float(np.mean([J_feat(x) for x in f[:n_percepts]])) for f in feats])
        i = int(np.argmin(scores))
        cur, cur_j = words[i], scores[i]
    else:
        cur = start
        cur_j = J_feat(ear.feat(ear.raw(produce(cur, rng, psd), rng))) if n_judge == 1 else J_word(cur)
    for _ in range(steps):
        cand = mutate(cur, rng) if var else nudge(cur, rng)
        j = J_feat(ear.feat(ear.raw(produce(cand, rng, psd), rng))) if n_judge == 1 else J_word(cand)
        if j < cur_j:
            cur, cur_j = cand, j
    return cur


def path_length(word):
    u = np.array([to_unit(a) for a in word])
    return float(np.sum(np.linalg.norm(np.diff(u, axis=0), axis=1))) if len(u) > 1 else 0.0
