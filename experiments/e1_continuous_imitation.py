"""
E1 exploratory check: can small shifts away from a competitor accumulate
across imitations, with discrete vs continuous imitation?

48 pairs of close words (A, B); B is fixed. Word A is passed down a chain of
GENERATIONS imitations. Each generation the speaker produces TOKENS tokens of A,
optionally screening them (E1-A3 rule with the competitor marked as trouble:
up to 3 re-productions while the speaker itself hears the token as B), and the
next agent imitates the centroid of the tokens it received:

  discrete:    nearest of its 200 babble sounds (as in E1)
  continuous:  start there, then hill-climb the tract articulation by small
               trial adjustments, keeping a trial if it sounds closer
               (each trial: one jittered production heard 4x in the channel)

Reported: cross-validated d' between A and B at generations 0, 5, 10.
Screening "works" only if it increases d' more than the same imitation
without screening (which controls for random drift).

Run:  arch -arm64 .venv/bin/python -u -m experiments.e1_continuous_imitation
"""
import experiments  # noqa: F401  (pins BLAS threads)

import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import experiments.e1_naming_game as E
from experiments.lib.noise import speech_ltas
from experiments.lib.synth import Articulation

N_PAIRS, GENERATIONS, TOKENS = 48, 10, 10
N_AGENTS = 4
REFINE_STEPS, REFINE_SCALE, REFINE_HEARINGS = 8, 0.04, 4
EVAL_TOKENS = 20
CONDITIONS = [('discrete', False), ('discrete', True),
              ('continuous', False), ('continuous', True)]


def build_agent(args):
    seed, psd = args
    E.DESIGN = 'a3'
    a = E.Agent(np.random.default_rng([seed, 61]), 1, E.Channel(psd))
    return a.rep, a.rep_percepts


def hear_n(ch, art, rng, n):
    return np.array([ch.hear(ch.produce(art, rng), rng) for _ in range(n)])


def cv_dist(X, Y, W):
    h = len(X) // 2
    a = (X[:h].mean(0) - Y[:h].mean(0)) @ W
    b = (X[h:].mean(0) - Y[h:].mean(0)) @ W
    x = float(a @ b)
    return float(np.sign(x) * np.sqrt(abs(x)))


def imitate(target, rep, P, W, mode, ch, rng):
    cur = rep[int(np.argmin(np.linalg.norm((P - target) @ W, axis=1)))]
    if mode == 'discrete':
        return cur
    d_cur = np.linalg.norm((hear_n(ch, cur, rng, REFINE_HEARINGS).mean(0) - target) @ W)
    for _ in range(REFINE_STEPS):
        cand = E.voiced(cur.jittered(rng, scale=REFINE_SCALE))
        d = np.linalg.norm((hear_n(ch, cand, rng, REFINE_HEARINGS).mean(0) - target) @ W)
        if d < d_cur:
            cur, d_cur = cand, d
    return cur


def chain(job):
    pair, A0, B, mode, screen, agents, W, psd = job
    rng = np.random.default_rng([pair, 62, int(screen), mode == 'continuous'])
    ch = E.Channel(psd)
    memB = hear_n(ch, B, rng, TOKENS)
    memA = hear_n(ch, A0, rng, TOKENS)
    A, out, redraws = A0, {}, 0
    for gen in range(GENERATIONS + 1):
        if gen in (0, 5, GENERATIONS):
            # evaluation noise is shared across conditions (common random
            # numbers), so generation 0 is identical for every condition
            erng = np.random.default_rng([pair, 64, gen])
            out[gen] = cv_dist(hear_n(ch, A, erng, EVAL_TOKENS),
                               hear_n(ch, B, erng, EVAL_TOKENS), W)
        if gen == GENERATIONS:
            break
        cA, cB = memA.mean(0) @ W, memB.mean(0) @ W
        received = []
        for _ in range(TOKENS):
            audio = ch.produce(A, rng)
            if screen:
                for _ in range(3):
                    z = ch.hear(audio, rng) @ W
                    if np.linalg.norm(z - cA) <= np.linalg.norm(z - cB):
                        break
                    redraws += 1
                    audio = ch.produce(A, rng)
            received.append(ch.hear(audio, rng))
        memA = np.array(received)                  # next agent's memory of A
        rep, P = agents[(gen + 1) % N_AGENTS]
        A = imitate(memA.mean(0), rep, P, W, mode, ch, rng)
    return pair, mode, screen, out, redraws / (GENERATIONS * TOKENS)


def main():
    t0 = time.time()
    psd = speech_ltas()
    rng = np.random.default_rng(63)
    ch = E.Channel(psd)
    with Pool() as pool:
        agents = pool.map(build_agent, [(i, psd) for i in range(N_AGENTS)])
    # reference metric from token variability of random words
    cal = [hear_n(ch, E.voiced(Articulation.random(rng)), rng, 10) for _ in range(30)]
    F = cal[0].shape[1]
    prior = np.diag([E.SIGMA_DB ** 2] * (F - 1) + [E.SIGMA_ST ** 2])
    X = np.concatenate([c - c.mean(0) for c in cal])
    cov = (X.T @ X + 32 * prior) / (len(X) - len(cal) + 32)
    v, V = np.linalg.eigh(cov)
    W = V @ np.diag(v ** -0.5) @ V.T
    # close pairs: A is a small articulation perturbation of B
    pairs = []
    for _ in range(N_PAIRS):
        B = E.voiced(Articulation.random(rng))
        pairs.append((E.voiced(B.jittered(rng, scale=0.08)), B))
    jobs = [(i, A, B, mode, screen, agents, W, psd)
            for i, (A, B) in enumerate(pairs) for mode, screen in CONDITIONS]
    with Pool() as pool:
        res = pool.map(chain, jobs, chunksize=1)
    print(f"d' between A and B (median over {N_PAIRS} pairs; cross-validated)")
    print(f"{'imitation':11s} {'screening':9s} | gen 0 | gen 5 | gen 10 | change (mean ± se) | re-productions/token")
    summary = {}
    for mode, screen in CONDITIONS:
        rs = [r for r in res if r[1] == mode and r[2] == screen]
        g = {k: [r[3][k] for r in rs] for k in (0, 5, GENERATIONS)}
        ch_ = np.array(g[GENERATIONS]) - np.array(g[0])
        rd = np.mean([r[4] for r in rs])
        summary[f'{mode}-{"screen" if screen else "none"}'] = dict(
            gen={k: v for k, v in g.items()}, change=ch_.tolist(), redraws=rd)
        print(f"{mode:11s} {'on' if screen else 'off':9s} | {np.median(g[0]):5.1f} | "
              f"{np.median(g[5]):5.1f} | {np.median(g[GENERATIONS]):6.1f} | "
              f"{ch_.mean():+5.2f} ± {ch_.std(ddof=1) / np.sqrt(len(ch_)):.2f}       | {rd:.2f}")
    out = Path('experiments/results/e1') / f'continuous-imitation-{time.strftime("%Y%m%d-%H%M%S")}'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'results.json').write_text(json.dumps(dict(summary=summary,
                                                      elapsed_s=time.time() - t0), indent=1))
    print(f'done in {time.time() - t0:.0f}s; outputs in {out}')


if __name__ == '__main__':
    main()
