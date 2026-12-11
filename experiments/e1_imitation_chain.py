"""
E1 diagnosis (exploratory): does imitation by itself pull words together?

Independent chains of pure imitation: a word is spoken (TOKENS noisy tokens
through the E1 channel), the next agent imitates the average of what it
heard (nearest item of its own noise-matched babble self-model, as in E1-A2),
then that imitation is spoken to the next agent, and so on. No populations,
no averaging over speakers, no reinvention.

If chains that start at different random words converge on each other, the
pull is in imitation itself (e.g. toward where babble is dense), not in
population averaging.

Run:  arch -arm64 .venv/bin/python -u -m experiments.e1_imitation_chain
"""
import experiments  # noqa: F401  (pins BLAS threads)

import argparse
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import experiments.e1_naming_game as E
from experiments.lib.noise import speech_ltas
from experiments.lib.synth import Articulation

N_IMITATORS = 4          # agents, used in rotation along each chain
N_CHAINS = 24
STEPS = 30
TOKENS = 10              # tokens heard per imitation
EVAL_TOKENS = 20         # tokens per word for the reference distances
PRIOR = 32
RESULTS_DIR = Path('experiments/results/e1')


def build_agent(args):
    seed, psd = args
    E.DESIGN = 'a2'
    rng = np.random.default_rng([seed, 31])
    a = E.Agent(rng, 1, E.Channel(psd))
    return a.rep, a.rep_percepts


def hear_word(args):
    art, psd, seed, n = args
    rng = np.random.default_rng(seed)
    ch = E.Channel(psd)
    return np.array([ch.hear(ch.produce(art, rng), rng) for _ in range(n)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, default=0)
    args = ap.parse_args()
    t0 = time.time()
    psd = speech_ltas()
    F = 32
    prior = np.diag([E.SIGMA_DB ** 2] * (F - 1) + [E.SIGMA_ST ** 2])
    rng = np.random.default_rng([args.seed, 33])
    with Pool() as pool:
        agents = pool.map(build_agent, [(args.seed * 100 + i, psd) for i in range(N_IMITATORS)])
        # imitation metric: within-word token covariance, from a calibration set
        cal = pool.map(hear_word, [(E.voiced(Articulation.random(rng)), psd,
                                    [args.seed, 34, i], 10) for i in range(40)])
        X = np.concatenate([c - c.mean(0) for c in cal])
        cov = (X.T @ X + PRIOR * prior) / (len(X) - len(cal) + PRIOR)
        v, V = np.linalg.eigh(cov)
        W = V @ np.diag(v ** -0.5) @ V.T

        words = [E.voiced(Articulation.random(rng)) for _ in range(N_CHAINS)]
        history = [words]
        for step in range(STEPS):
            heard = pool.map(hear_word, [(w, psd, [args.seed, 35, step, c], TOKENS)
                                         for c, w in enumerate(words)])
            rep, P = agents[step % N_IMITATORS]
            words = [rep[int(np.argmin(np.linalg.norm((P - h.mean(0)) @ W, axis=1)))]
                     for h in heard]
            history.append(words)
            print(f'  step {step + 1}/{STEPS}', end='\r', flush=True)

        # evaluate spread among chains at selected steps, cross-validated d'
        checkpoints = [0, 1, 3, 10, 30]
        stats = {}
        for t in checkpoints:
            T = pool.map(hear_word, [(w, psd, [args.seed, 36, t, c], EVAL_TOKENS)
                                     for c, w in enumerate(history[t])])
            h = EVAL_TOKENS // 2
            m1 = [x[:h].mean(0) @ W for x in T]
            m2 = [x[h:].mean(0) @ W for x in T]
            dd = []
            for i in range(N_CHAINS):
                for j in range(i + 1, N_CHAINS):
                    x = float((m1[i] - m1[j]) @ (m2[i] - m2[j]))
                    dd.append(np.sign(x) * np.sqrt(abs(x)))
            n_distinct = len({(round(w.tongue_index, 6), round(w.tongue_diameter, 6),
                               round(w.lips, 6), round(w.velum, 6)) for w in history[t]})
            stats[t] = dict(median=float(np.median(dd)), q25=float(np.percentile(dd, 25)),
                            q75=float(np.percentile(dd, 75)),
                            frac_below_2=float(np.mean(np.array(dd) < 2)),
                            distinct_words=n_distinct)
            print(f'after {t:2d} imitations: d\' between chains median {stats[t]["median"]:.1f} '
                  f'(25–75%: {stats[t]["q25"]:.1f}–{stats[t]["q75"]:.1f}), '
                  f'pairs < 2: {stats[t]["frac_below_2"]:.0%}, '
                  f'distinct words {n_distinct}/{N_CHAINS}')
    out = RESULTS_DIR / f'imitation-chain-{time.strftime("%Y%m%d-%H%M%S")}'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'results.json').write_text(json.dumps(dict(
        seed=args.seed, chains=N_CHAINS, steps=STEPS, imitators=N_IMITATORS,
        tokens=TOKENS, stats=stats, elapsed_s=time.time() - t0), indent=1))
    print(f'done in {time.time() - t0:.0f}s; outputs in {out}')


if __name__ == '__main__':
    main()
