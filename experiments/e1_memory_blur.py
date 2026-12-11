"""
E1 diagnosis (exploratory): are agents' memories blurred mixtures?

Replays saved E1-A2 runs exactly (same RNG stream as run()), keeps the final
agents, and measures under a fixed reference listener:

  blur:       spread of an agent's memory for an object (mean squared d'
              of its tokens around their centroid), relative to the spread
              of repeated tokens of ONE word (= 1 means no mixing)
  centroids:  cross-validated d' between an agent's memory centroids for
              different objects (what its words get imitated from)

Run:  arch -arm64 .venv/bin/python -u -m experiments.e1_memory_blur
"""
import experiments  # noqa: F401  (pins BLAS threads)

import argparse
import json
from multiprocessing import Pool

import numpy as np

import experiments.e1_naming_game as E
from experiments.lib.noise import speech_ltas
from experiments.lib.synth import Articulation

SAVED = 'experiments/results/e1/20261211-081953-a2-p0.2/results.json'
PRIOR = 32


def replay(args):
    cond, seed, psd = args
    E.DESIGN, E.P_REINVENT, E.FAST = 'a2', 0.2, False
    n_agents, n_objects, n_games = E.CONDITIONS[cond]
    rng = np.random.default_rng([seed, 0, n_agents, n_objects])
    channel = E.Channel(psd)
    agents = [E.Agent(rng, n_objects, channel) for _ in range(n_agents)]
    for g in range(n_games):
        s, h = rng.choice(n_agents, 2, replace=False)
        obj = int(rng.integers(n_objects))
        p = channel.hear(agents[s].token(agents[s].say(obj, rng), rng), rng)
        if agents[h].recognize(p, rng) != obj:
            agents[s].failed(obj, rng)
        agents[h].store(obj, p)
    succ = E.test(agents, channel, rng, n_objects)
    return cond, seed, [[np.array(m) for m in a.mem] for a in agents], \
        np.nanmean(succ, axis=(0, 1)).tolist()


def ref_tokens(args):
    seed, psd = args
    rng = np.random.default_rng([seed, 41])
    ch = E.Channel(psd)
    art = E.voiced(Articulation.random(rng))
    return np.array([ch.hear(ch.produce(art, rng), rng) for _ in range(E.MEMORY)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--conditions', default='H1,H1b')
    args = ap.parse_args()
    psd = speech_ltas()
    saved = {(r['cond'], r['seed']): r for r in json.load(open(SAVED))['runs']
             if not r['control'] and r['p_reinvent'] == 0.2}
    conds = args.conditions.split(',')
    jobs = [(c, s, psd) for c in conds for s in range(10, 20)]
    with Pool() as pool:
        ref = pool.map(ref_tokens, [(i, psd) for i in range(40)])
        runs = pool.map(replay, jobs, chunksize=1)
    F = ref[0].shape[1]
    prior = np.diag([E.SIGMA_DB ** 2] * (F - 1) + [E.SIGMA_ST ** 2])
    X = np.concatenate([r - r.mean(0) for r in ref])
    cov = (X.T @ X + PRIOR * prior) / (len(X) - len(ref) + PRIOR)
    v, V = np.linalg.eigh(cov)
    W = V @ np.diag(v ** -0.5) @ V.T
    single = np.mean([np.mean(np.sum(((r - r.mean(0)) @ W) ** 2, 1)) for r in ref])

    ok = all(np.allclose(ps, saved[(c, s)]['per_object']) for c, s, _, ps in runs)
    print(f'replays match saved runs: {ok}')
    for c in conds:
        blur, cent = [], []
        for cc, s, mems, _ in runs:
            if cc != c:
                continue
            for agent in mems:
                halves = []
                for m in agent:
                    if len(m) < 4:
                        continue
                    z = m @ W
                    blur.append(np.mean(np.sum((z - z.mean(0)) ** 2, 1)) / single)
                    halves.append((z[0::2].mean(0), z[1::2].mean(0)))
                for i in range(len(halves)):
                    for j in range(i + 1, len(halves)):
                        x = float((halves[i][0] - halves[j][0]) @ (halves[i][1] - halves[j][1]))
                        cent.append(np.sign(x) * np.sqrt(abs(x)))
        q = lambda a: f'median {np.median(a):.2f} (25–75%: {np.percentile(a, 25):.2f}–{np.percentile(a, 75):.2f})'
        print(f'\n{c}:')
        print(f'  memory blur (1 = one word only):          {q(blur)}')
        print(f'  d\' between an agent\'s memory centroids:   {q(cent)}')
        print(f'  centroid pairs closer than 2:             {np.mean(np.array(cent) < 2):.0%}')


if __name__ == '__main__':
    main()
