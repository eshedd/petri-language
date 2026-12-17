"""
Copiers: how a learner turns a memory of heard tokens into its own word
(E9c; see EXPERIMENTS.md). All judge a candidate word by its own productions
heard through its ear: J(w) = mean over N_JUDGE fresh productions of the ear
distance (K-nearest DTW) to the memory. Lower is better.

  babble  (today, every game since E6): the babble item whose stored
          self-percepts best match the memory. No further steps.
  refine  start as babble, then STEPS accept-if-better local-search moves
          (seq_agent.mutate: nudge a target, insert one, or delete one).
          Motor practice toward what was heard.
  reuse   refine, plus words the copier already knows: they are also
          start candidates, and a third of the moves splice a run of
          1-3 targets from a known word into the candidate (replacing a
          run of the same length, or inserted). Reusing parts of known
          words.
"""
import numpy as np

from experiments.lib import seq_agent as A

N_PERCEPTS, N_JUDGE, SPLICE_P, MAX_RUN = 5, 3, 1 / 3, 3


def splice(cur, lexicon, rng):
    src = lexicon[int(rng.integers(len(lexicon)))]
    r = int(rng.integers(1, min(MAX_RUN, len(src)) + 1))
    i = int(rng.integers(len(src) - r + 1))
    part = list(src[i:i + r])
    w = list(cur)
    if len(w) >= r and rng.random() < 0.5:                      # replace a run of the same length
        j = int(rng.integers(len(w) - r + 1))
        w[j:j + r] = part
    else:                                                       # insert
        if len(w) + r > A.LMAX:
            return None
        j = int(rng.integers(len(w) + 1))
        w[j:j] = part
    return w


def copy_word(mem, rng, psd, ear, bwords, bfeats, mode, steps=0, lexicon=()):
    if mode == 'babble':
        return A.imitate(mem, rng, psd, ear, bwords, bfeats, 0, n_percepts=N_PERCEPTS, n_judge=N_JUDGE)

    def J(w):
        return float(np.mean([ear.dist(ear.feat(ear.raw(A.produce(w, rng, psd), rng)), mem)
                              for _ in range(N_JUDGE)]))
    cur = A.imitate(mem, rng, psd, ear, bwords, bfeats, 0, n_percepts=N_PERCEPTS, n_judge=N_JUDGE)
    cur_j = J(cur)
    lex = list(lexicon) if mode == 'reuse' else []
    for w in lex:
        j = J(w)
        if j < cur_j:
            cur, cur_j = list(w), j
    for _ in range(steps):
        cand = splice(cur, lex, rng) if lex and rng.random() < SPLICE_P else None
        if cand is None:
            cand = A.mutate(cur, rng)
        j = J(cand)
        if j < cur_j:
            cur, cur_j = cand, j
    return cur
