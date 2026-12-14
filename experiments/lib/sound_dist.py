"""
Distances between saved words as they sound to an agent-like ear
(E8f drift measure, E9e sound TopSim, EH1 model listener).

Saved words are unit-space articulatory targets (seq_agent.to_unit). A
reference listener is built exactly as an agent's ear is: its own babble
(N_BABBLE random words, each self-heard 5x) sets its whitening metric
(seq_agent.babble). A word is rendered R times through the channel
(motor and timing jitter, +5 dB speech-shaped noise, sensory noise) and
two words' distance is the mean DTW (the ear's own, with its kappa) over
all pairs of their renders. Agents' own ears were not saved, so these
listeners stand in for them.

Word timing comes from seq_agent (SEQ_SEG_S set: 150 ms per target;
unset: 450 ms per word), so set the environment to match the run.
"""
import numpy as np

from experiments.lib import ear_dyn as ED
from experiments.lib import seq_agent as A

N_BABBLE = 1000
LIKE = A.random_word(np.random.default_rng(0), 1)[0]   # voice settings for from_unit (fixed by voiced())


def to_word(units):
    return [A.from_unit(np.asarray(t), LIKE) for t in units]


def listener(seed, k, psd, ear_p):
    '''A reference agent ear (seeded); k as seq_agent (<= 0: variable length).'''
    _, ear, _ = A.babble(np.random.default_rng([seed, 990]), k, psd, ear_p, n=N_BABBLE)
    return ear


def renders(units, ear, psd, rng, r):
    '''r percepts (features) of one word (unit targets) heard by ear.'''
    w = to_word(units)
    return [ear.feat(ear.raw(A.produce(w, rng, psd), rng)) for _ in range(r)]


def cross(X, Y, ear):
    '''Mean DTW over all pairs x in X, y in Y.'''
    return float(np.mean([ED.dtw(x, y, ear.p['kappa']) for x in X for y in Y]))


def within(X, ear):
    '''Mean DTW over distinct pairs within X.'''
    return float(np.mean([ED.dtw(X[i], X[j], ear.p['kappa'])
                          for i in range(len(X)) for j in range(i + 1, len(X))]))


def dmatrix(word_list, ear, psd, rng, r):
    '''Symmetric matrix of word-to-word sound distances (mean DTW over r x r renders).'''
    R = [renders(u, ear, psd, rng, r) for u in word_list]
    n = len(R)
    D = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            D[i, j] = D[j, i] = cross(R[i], R[j], ear)
    return D
