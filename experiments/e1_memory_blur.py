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
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import experiments.e1_naming_game as E
from experiments.lib.noise import speech_ltas
from experiments.lib.synth import Articulation

SAVED = 'experiments/results/e1/20261211-081953-a2-p0.2/results.json'
PRIOR = 32


TIMELINE = (50, 200, 500, 1000, 2000, 5000, 10_000)


def replay(args):
    cond, seed, psd = args
    E.DESIGN, E.P_REINVENT, E.FAST = 'a2', 0.2, False
    n_agents, n_objects, n_games = E.CONDITIONS[cond]
    rng = np.random.default_rng([seed, 0, n_agents, n_objects])
    channel = E.Channel(psd)
    agents = [E.Agent(rng, n_objects, channel) for _ in range(n_agents)]
    snaps, wins = {}, np.zeros(n_games, bool)
    for g in range(n_games):
        s, h = rng.choice(n_agents, 2, replace=False)
        obj = int(rng.integers(n_objects))
        p = channel.hear(agents[s].token(agents[s].say(obj, rng), rng), rng)
        wins[g] = agents[h].recognize(p, rng) == obj
        if not wins[g]:
            agents[s].failed(obj, rng)
        agents[h].store(obj, p)
        if g + 1 in TIMELINE:
            snaps[g + 1] = ([[np.array(m) for m in a.mem] for a in agents],
                            float(wins[max(0, g - 199):g + 1].mean()))
    succ = E.test(agents, channel, rng, n_objects)
    return cond, seed, snaps, np.nanmean(succ, axis=(0, 1)).tolist()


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

    def cv(a, b):
        x = float((a[0] - b[0]) @ (a[1] - b[1]))
        return np.sign(x) * np.sqrt(abs(x))

    timeline = {}
    for c in conds:
        print(f'\n{c}: medians over agents and seeds (d\' cross-validated; '
              'blur 1 = one word only)')
        print('   games | success (last 200) | crowding: d\' between objects, pairs<2 '
              '| agreement: d\' same object across agents | blur')
        for t in TIMELINE:
            blur, crowd, agree, succ = [], [], [], []
            for cc, s, snaps, _ in runs:
                if cc != c or t not in snaps:
                    continue
                mems, win = snaps[t]
                succ.append(win)
                H = {}
                for a, agent in enumerate(mems):
                    for o, m in enumerate(agent):
                        if len(m) < 4:
                            continue
                        z = m @ W
                        blur.append(np.mean(np.sum((z - z.mean(0)) ** 2, 1)) / single)
                        H[(a, o)] = (z[0::2].mean(0), z[1::2].mean(0))
                for (a1, o1) in H:
                    for (a2, o2) in H:
                        if (a1, o1) >= (a2, o2):
                            continue
                        if a1 == a2:
                            crowd.append(cv(H[(a1, o1)], H[(a2, o2)]))
                        elif o1 == o2:
                            agree.append(cv(H[(a1, o1)], H[(a2, o2)]))
            if not succ:
                continue
            row = dict(success=float(np.mean(succ)),
                       crowd=float(np.median(crowd)) if crowd else None,
                       crowd_lt2=float(np.mean(np.array(crowd) < 2)) if crowd else None,
                       agree=float(np.median(agree)) if agree else None,
                       blur=float(np.median(blur)) if blur else None)
            timeline.setdefault(c, {})[t] = row
            f = lambda v, fmt: (fmt.format(v) if v is not None else '  –')
            print(f'  {t:6,d} | {row["success"]:17.0%} | '
                  f'{f(row["crowd"], "{:5.2f}")}   {f(row["crowd_lt2"], "{:4.0%}")}'
                  f'{"":28s}| {f(row["agree"], "{:5.2f}")}{"":33s}| {f(row["blur"], "{:4.2f}")}')
    out = Path('experiments/results/e1') / f'memory-timeline-{time.strftime("%Y%m%d-%H%M%S")}'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'results.json').write_text(json.dumps(dict(
        replays_match=bool(ok), timeline=timeline), indent=1))
    print(f'\noutputs in {out}')


if __name__ == '__main__':
    main()
