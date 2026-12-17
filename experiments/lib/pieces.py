"""
E11: an agent that hears in categories and remembers words as strings of
them (see EXPERIMENTS.md, E11). Same interface as e6_moving_naming.Agent
(word, mem, stores, speak, recognize, failed, store), so the naming-game loop
is unchanged. The old agents are not touched.

Sound categories: K prototypes in the ear's feature space, one per 150 ms
piece. They start as k-means of the agent's own single-target babble; every
piece the agent stores moves its nearest prototype by RATE toward it (online
competitive learning). Each category's mouth shape is the babble target whose
self-heard piece is nearest the prototype (re-looked-up when it moves).
Hearing: a word's frames are cut into round(duration / 150 ms) equal pieces
(known timing; logged deviation); each piece's feature is the mean of its
middle half, labelled with its nearest category -> a string.
Memory: the last MEMORY strings per object. Recognition: the object whose
K_NEAREST stored strings are nearest on average (normalised edit distance).
Speaking: the word's categories' mouth shapes in order; self-monitoring
redraws as E6. Copy (every REFRESH_EVERY-th store, and after a
misunderstanding): the medoid of the last TARGET_LAST stored strings.
Invention: a random string of 1..LMAX categories.
"""
from collections import deque

import numpy as np

from experiments import e6_moving_naming as E6
from experiments.lib import seq_agent as A

RATE = 0.05
FRAME_S = 0.010


def edit(a, b):
    n, m = len(a), len(b)
    prev = list(range(m + 1))
    for i in range(1, n + 1):
        cur = [i] + [0] * m
        ai = a[i - 1]
        for j in range(1, m + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ai != b[j - 1]))
        prev = cur
    return prev[m] / max(n, m, 1)


def medoid(strings):
    if len(strings) == 1:
        return strings[0]
    D = [[edit(a, b) for b in strings] for a in strings]
    return strings[int(np.argmin([sum(r) for r in D]))]


def pieces_of(x):
    '''Feature sequence (frames x dims) -> one vector per 150 ms piece (mean of the middle half).'''
    n = max(1, int(round(len(x) * FRAME_S / A.SEG_S)))
    L = len(x) / n
    out = []
    for i in range(n):
        a, b = int(i * L + L / 4), max(int(i * L + L / 4) + 1, int((i + 1) * L - L / 4))
        out.append(x[a:b].mean(0))
    return np.array(out)


def kmeans(X, K, rng, iters=30):
    C = X[rng.choice(len(X), K, replace=False)].copy()
    for _ in range(iters):
        lab = np.argmin(((X[:, None, :] - C[None]) ** 2).sum(-1), 1)
        for k in range(K):
            if np.any(lab == k):
                C[k] = X[lab == k].mean(0)
    return C


class PieceAgent:
    def __init__(self, rng, psd, ear_p, K, n_babble=1000):
        self.psd, self.K = psd, K
        self.bwords, self.ear, bfe = A.babble(rng, 1, psd, ear_p, n=n_babble)   # single-target babble
        self.bvec = np.array([np.mean([pieces_of(f)[0] for f in fs], 0) for fs in bfe])
        self.proto = kmeans(self.bvec, K, rng)
        self.motor = [None] * K
        for k in range(K):
            self._remap(k)
        self.word = [None] * E6.OBJECTS
        self.mem = [deque(maxlen=E6.MEMORY) for _ in range(E6.OBJECTS)]
        self.stores = np.zeros(E6.OBJECTS, int)

    def _remap(self, k):
        self.motor[k] = self.bwords[int(np.argmin(((self.bvec - self.proto[k]) ** 2).sum(1)))][0]

    def label(self, x, learn=False):
        P = pieces_of(x)
        s = []
        for p in P:
            k = int(np.argmin(((self.proto - p) ** 2).sum(1)))
            s.append(k)
            if learn:
                self.proto[k] += RATE * (p - self.proto[k])
                self._remap(k)
        return tuple(s)

    def recognize(self, x, rng):
        s = self.label(x)
        known = [o for o in range(E6.OBJECTS) if self.mem[o]]
        if not known:
            return int(rng.integers(E6.OBJECTS))
        d = [np.mean(np.sort([edit(s, m) for m in self.mem[o]])[:A.ED.K_NEAREST]) for o in known]
        d = np.array(d) + 1e-9 * rng.random(len(d))                 # random tie-break
        return known[int(np.argmin(d))]

    def articulate(self, o):
        return [self.motor[k] for k in self.word[o]]

    def say(self, o, rng):
        if self.word[o] is None:
            self.word[o] = tuple(int(k) for k in rng.integers(self.K, size=int(rng.integers(1, A.LMAX + 1))))
        return self.articulate(o)

    def speak(self, o, rng):
        audio = A.produce(self.say(o, rng), rng, self.psd)
        if not self.mem[o]:
            return audio
        heard = self.recognize(self.ear.feat(self.ear.raw(audio, rng)), rng)
        if heard == o:
            return audio
        for _ in range(E6.REDRAW_BASE):
            audio = A.produce(self.articulate(o), rng, self.psd)
            if self.recognize(self.ear.feat(self.ear.raw(audio, rng)), rng) == o:
                break
        return audio

    def _copy(self, o):
        if self.mem[o]:
            self.word[o] = medoid(list(self.mem[o])[-E6.TARGET_LAST:])

    def failed(self, o, guess, rng):
        if guess != o and self.word[o] is not None:
            self._copy(o)

    def store(self, o, raw, rng, speaker=-1):
        self.mem[o].append(self.label(self.ear.feat(raw, rng, memory=True), learn=True))
        self.stores[o] += 1
        if self.stores[o] % E6.REFRESH_EVERY == 1:
            self._copy(o)

    def units(self, o):
        return None if self.word[o] is None else [A.to_unit(a).tolist() for a in self.articulate(o)]
