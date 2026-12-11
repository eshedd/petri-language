"""
E1 exploratory ceiling check: can the E1 pipeline reach 80% when words are
well separated?

Population of 10 agents, 5 objects, +5 dB SSN, A4 ear, as in E1.
  (a) ceiling:          5 well-separated shared words, fixed (no imitation,
                        no screening); agents only learn to recognize them.
  (b) separated start:  the same 5 words as everyone's initial words, then
                        full E1-A3 dynamics (imitation + screening).
  (c) random fixed:     5 random shared words, fixed (reference).

Well-separated = greedy max-min set (cross-validated d' under a reference
listener) from 150 random articulations; a fresh set per seed.

Run:  arch -arm64 .venv/bin/python -u -m experiments.e1_ceiling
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

N_AGENTS, N_OBJECTS = 10, 5
POOL_SIZE, POOL_TOKENS = 150, 10
GAMES = {'a': 3000, 'b': 10_000, 'c': 3000}
SEEDS = range(40, 50)


def tokens(args):
    art, psd, seed = args
    rng = np.random.default_rng(seed)
    ch = E.Channel(psd)
    return np.array([ch.hear(ch.produce(art, rng), rng) for _ in range(POOL_TOKENS)])


def pick_sets(seed, psd, pool):
    '''Well-separated and random 5-word sets from one 150-word pool.'''
    rng = np.random.default_rng([seed, 71])
    cands = [E.voiced(Articulation.random(rng)) for _ in range(POOL_SIZE)]
    T = pool.map(tokens, [(a, psd, [seed, 72, i]) for i, a in enumerate(cands)])
    F = T[0].shape[1]
    prior = np.diag([E.SIGMA_DB ** 2] * (F - 1) + [E.SIGMA_ST ** 2])
    X = np.concatenate([t - t.mean(0) for t in T])
    cov = (X.T @ X + 32 * prior) / (len(X) - len(T) + 32)
    v, V = np.linalg.eigh(cov)
    W = V @ np.diag(v ** -0.5) @ V.T
    h = POOL_TOKENS // 2
    m1 = np.array([t[:h].mean(0) @ W for t in T])
    m2 = np.array([t[h:].mean(0) @ W for t in T])
    D = np.einsum('ikf,ikf->ik', m1[:, None] - m1[None], m2[:, None] - m2[None])
    D = np.sign(D) * np.sqrt(np.abs(D))
    np.fill_diagonal(D, np.inf)
    i, j = np.unravel_index(np.argmax(np.where(np.isinf(D), -np.inf, D)), D.shape)
    chosen = [int(i), int(j)]
    while len(chosen) < N_OBJECTS:
        rest = [k for k in range(POOL_SIZE) if k not in chosen]
        chosen.append(max(rest, key=lambda k: D[k, chosen].min()))
    rand = list(rng.choice(POOL_SIZE, N_OBJECTS, replace=False))
    mind = lambda S: float(min(D[a, b] for a in S for b in S if a != b))
    return [cands[k] for k in chosen], [cands[k] for k in rand], mind(chosen), mind(rand)


def run(job):
    cond, seed, words, psd = job
    E.DESIGN = 'a3' if cond == 'b' else 'a2'
    E.P_REINVENT, E.FAST = 0.0, False
    rng = np.random.default_rng([seed, 73, ord(cond)])
    ch = E.Channel(psd)
    agents = [E.Agent(rng, N_OBJECTS, ch) for _ in range(N_AGENTS)]
    for a in agents:                       # give every agent the shared words
        for o, w in enumerate(words):
            a.rep.append(w)
            a.rep_percepts = np.vstack([a.rep_percepts, np.mean(
                [ch.hear(ch.produce(w, rng), rng) for _ in range(E.SELF_HEARINGS)], 0)])
            a.bank.append([])
            a.word[o] = len(a.rep) - 1
        if cond in ('a', 'c'):             # fixed words: remember, never imitate
            def store(obj, p, a=a):
                a.mem[obj].append(p)
                x = np.array(a.mem[obj])
                a.n[obj], a.mu[obj] = len(x), x.mean(0)
                a.scatter[obj] = (x - a.mu[obj]).T @ (x - a.mu[obj])
                a._W = None
            a.store = store
    succ = np.zeros(GAMES[cond], bool)
    for g in range(GAMES[cond]):
        s, h = rng.choice(N_AGENTS, 2, replace=False)
        obj = int(rng.integers(N_OBJECTS))
        p = ch.hear(agents[s].speak(obj, rng), rng)
        guess = agents[h].recognize(p, rng)
        succ[g] = guess == obj
        if not succ[g]:
            agents[s].failed(obj, rng, guess)
        agents[h].store(obj, p)
    test = E.test(agents, ch, rng, N_OBJECTS)
    return cond, seed, float(np.nanmean(test)), float(succ[-500:].mean())


def main():
    t0 = time.time()
    psd = speech_ltas()
    sets, jobs = {}, []
    with Pool() as pool:
        for seed in SEEDS:
            sep, rnd, dsep, drnd = pick_sets(seed, psd, pool)
            sets[seed] = (dsep, drnd)
            jobs += [('a', seed, sep, psd), ('b', seed, sep, psd), ('c', seed, rnd, psd)]
        print(f'word sets chosen ({time.time() - t0:.0f}s): closest pair d\' '
              f'separated median {np.median([v[0] for v in sets.values()]):.1f}, '
              f'random median {np.median([v[1] for v in sets.values()]):.1f}', flush=True)
        jobs.sort(key=lambda j: -GAMES[j[0]])
        res = pool.map(run, jobs, chunksize=1)
    names = {'a': '(a) ceiling: separated, fixed', 'b': '(b) separated start, E1-A3 dynamics',
             'c': '(c) random, fixed'}
    summary = {}
    for c in 'abc':
        t = [r[2] for r in res if r[0] == c]
        w = [r[3] for r in res if r[0] == c]
        summary[c] = dict(test=t, last500=w)
        print(f'{names[c]:38s}: test {np.mean(t):.1%} ± {np.std(t):.1%} '
              f'(min {min(t):.0%}, seeds ≥ 80%: {sum(x >= 0.8 for x in t)}/10); '
              f'last 500 games {np.mean(w):.1%}')
    out = Path('experiments/results/e1') / f'ceiling-{time.strftime("%Y%m%d-%H%M%S")}'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'results.json').write_text(json.dumps(dict(
        summary=summary, closest_pair={s: v for s, v in sets.items()},
        elapsed_s=time.time() - t0), indent=1))
    print(f'done in {time.time() - t0:.0f}s; outputs in {out}')


if __name__ == '__main__':
    main()
