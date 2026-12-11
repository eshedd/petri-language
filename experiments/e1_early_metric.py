"""
E1 diagnosis (exploratory): does the agents' starting metric collapse
imitation onto a few babble sounds?

An agent with no experience uses its prior metric (internal-noise units:
sigma_db 4.02 dB per channel, sigma_st 0.034 st for pitch), which weights the
pitch channel ~118x more than each spectral channel. With voice fixed, pitch
differences are only tracker errors. Here one agent imitates 50 different
random words (10 noisy tokens each) under (a) the prior metric and (b) a
metric learned from token variability (as after experience), and we count
how many distinct babble sounds it picks.

Run:  arch -arm64 .venv/bin/python -u -m experiments.e1_early_metric
"""
import experiments  # noqa: F401  (pins BLAS threads)

from collections import Counter
from multiprocessing import Pool

import numpy as np

import experiments.e1_naming_game as E
from experiments.lib.noise import speech_ltas
from experiments.lib.synth import Articulation

N_WORDS, TOKENS = 50, 10


def hear_word(args):
    art, psd, seed = args
    rng = np.random.default_rng(seed)
    ch = E.Channel(psd)
    return np.array([ch.hear(ch.produce(art, rng), rng) for _ in range(TOKENS)])


def build_agent(args):
    seed, psd = args
    E.DESIGN = 'a2'
    a = E.Agent(np.random.default_rng([seed, 51]), 1, E.Channel(psd))
    return a.rep_percepts, a.prior


def whiten(cov):
    v, V = np.linalg.eigh(cov)
    return V @ np.diag(v ** -0.5) @ V.T


def main():
    psd = speech_ltas()
    rng = np.random.default_rng(52)
    words = [E.voiced(Articulation.random(rng)) for _ in range(N_WORDS)]
    with Pool() as pool:
        (P, prior), = pool.map(build_agent, [(0, psd)])
        heard = pool.map(hear_word, [(w, psd, [53, i]) for i, w in enumerate(words)])
    X = np.concatenate([h - h.mean(0) for h in heard])
    learned = (X.T @ X + 32 * prior) / (len(X) - len(heard) + 32)
    true_st = 12 * np.log2(E.PITCH / 100)
    pitch_err = np.abs(P[:, -1] - true_st)
    print(f'babble self-model: {np.mean(pitch_err < 0.1):.0%} of 200 sounds have '
          f'averaged pitch within 0.1 st of the true voice pitch')
    print(f'pitch weight vs a spectral channel: prior {(E.SIGMA_DB / E.SIGMA_ST) ** 2:.0f}x, '
          f'learned {learned[0, 0] / learned[-1, -1]:.2f}x')
    for name, cov in (('prior (no experience)', prior), ('learned (experienced)', learned)):
        W = whiten(cov)
        picks = [int(np.argmin(np.linalg.norm((P - h.mean(0)) @ W, axis=1))) for h in heard]
        top = Counter(picks).most_common(3)
        print(f'{name:22s}: {len(set(picks)):2d} distinct sounds for {N_WORDS} different words; '
              f'most used: ' + ', '.join(f'#{k} x{n}' for k, n in top)
              + f'; picks with clean pitch: {np.mean(pitch_err[picks] < 0.1):.0%}')


if __name__ == '__main__':
    main()
