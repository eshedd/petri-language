"""
E1 diagnosis (exploratory): game-by-game trace of the first games of one run.

Replays a saved E1-A2 H1b run exactly and logs every game: speaker, hearer,
object, the speaker's babble item (and whether it was just invented), the
hearer's guess, and the hearer's word for the object after imitating.
Summaries track, per agent, how many distinct babble items its words use
and how far apart its words are in articulation space (tract dims).

Run:  arch -arm64 .venv/bin/python -u -m experiments.e1_trace --seed 16
"""
import experiments  # noqa: F401  (pins BLAS threads)

import argparse

import numpy as np

import experiments.e1_naming_game as E
from experiments.lib.synth import Articulation
from experiments.lib.noise import speech_ltas

TRACT = slice(0, 4)   # tongue index, tongue diameter, lips, velum


def art_vec(agent, item):
    return agent.rep[item].as_unit_vector()[TRACT]


def perceptual(agents, W, true_st):
    '''Words vs random babble items, using each agent's own self-model
    percepts (same noise level for both groups, so the comparison is fair).'''
    word_d, rand_d, word_clean, all_clean = [], [], [], []
    rng = np.random.default_rng(0)
    for a in agents:
        items = sorted({w for w in a.word if w is not None})
        Z = a.rep_percepts @ W
        clean = np.abs(a.rep_percepts[:, -1] - true_st) < 0.1
        word_clean += list(clean[items]); all_clean += list(clean)
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                word_d.append(np.linalg.norm(Z[items[i]] - Z[items[j]]))
        for _ in range(50):
            i, j = rng.choice(len(Z), 2, replace=False)
            rand_d.append(np.linalg.norm(Z[i] - Z[j]))
    return (f'    perceptual distance between an agent\'s words: median {np.median(word_d):.1f} '
            f'vs random babble pairs {np.median(rand_d):.1f}; clean-pitch sounds: '
            f'{np.mean(word_clean):.0%} of words vs {np.mean(all_clean):.0%} of babble')


def summary(agents, g):
    distinct, dists = [], []
    for a in agents:
        items = [w for w in a.word if w is not None]
        distinct.append(len(set(items)))
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                dists.append(np.linalg.norm(art_vec(a, items[i]) - art_vec(a, items[j])))
    n_words = [sum(w is not None for w in a.word) for a in agents]
    return (f'game {g:4d}: words per agent {np.mean(n_words):.1f}, distinct items per agent '
            f'{np.mean(distinct):.1f}, articulation distance between an agent\'s words '
            f'median {np.median(dists) if dists else float("nan"):.2f} (random pairs ≈ 0.79)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, default=16)
    ap.add_argument('--games', type=int, default=300)
    ap.add_argument('--log', type=int, default=60, help='games to print in full')
    args = ap.parse_args()
    E.DESIGN, E.P_REINVENT, E.FAST = 'a2', 0.2, False
    n_agents, n_objects, _ = E.CONDITIONS['H1b']
    rng = np.random.default_rng([args.seed, 0, n_agents, n_objects])
    psd = speech_ltas()
    channel = E.Channel(psd)
    agents = [E.Agent(rng, n_objects, channel) for _ in range(n_agents)]
    # reference listener: whitening by token variability of babble (pooled over
    # agents' self-models is not token-level, so use the internal-noise prior
    # rescaled by a learned token covariance from a separate calibration set)
    cal_rng = np.random.default_rng([args.seed, 99])
    cal = [np.array([channel.hear(channel.produce(E.voiced(Articulation.random(cal_rng)), cal_rng),
                                  cal_rng) for _ in range(10)]) for _ in range(20)]
    X = np.concatenate([c - c.mean(0) for c in cal])
    cov = (X.T @ X + 32 * agents[0].prior) / (len(X) - len(cal) + 32)
    v, V = np.linalg.eigh(cov)
    W_ref = V @ np.diag(v ** -0.5) @ V.T
    true_st = 12 * np.log2(E.PITCH / 100)
    print(' game  spk→hrn obj | spoken item      | guess ok | hearer word: before → after (dist moved)')
    for g in range(args.games):
        s, h = rng.choice(n_agents, 2, replace=False)
        obj = int(rng.integers(n_objects))
        invented = agents[s].word[obj] is None
        item = agents[s].say(obj, rng)
        p = channel.hear(agents[s].token(item, rng), rng)
        guess = agents[h].recognize(p, rng)
        ok = guess == obj
        if not ok:
            before_fail = agents[s].word[obj]
            agents[s].failed(obj, rng)
            dropped = before_fail is not None and agents[s].word[obj] is None
        else:
            dropped = False
        before = agents[h].word[obj]
        agents[h].store(obj, p)
        after = agents[h].word[obj]
        if g < args.log:
            moved = '' if before is None else \
                f'({np.linalg.norm(art_vec(agents[h], before) - art_vec(agents[h], after)):.2f})'
            # does the hearer's new word coincide with one of its words for another object?
            same_as = [o for o in range(n_objects) if o != obj and agents[h].word[o] == after]
            print(f' {g + 1:4d}  {s}→{h}  {obj + 1}   | #{item:3d}{" new" if invented else "    "}'
                  f'{" dropped" if dropped else "        "} | {guess + 1}  {"✓" if ok else "✗"}  | '
                  f'{"–" if before is None else "#" + str(before):>5} → #{after:<3d} {moved}'
                  + (f'  = its word for obj {",".join(str(o + 1) for o in same_as)}' if same_as else ''))
        if g + 1 in (10, 25, 50, 100, 200, 300):
            print('  ' + summary(agents, g + 1))
            if g + 1 >= 50:
                print(perceptual(agents, W_ref, true_st))


if __name__ == '__main__':
    main()
