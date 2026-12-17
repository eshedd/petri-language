"""
E11: words as pieces (see EXPERIMENTS.md, E11). Agents that hear in K learned
sound categories and remember words as strings (lib/pieces.py).

game   E7u's naming game (10 agents, 20 equally frequent objects, 20,000
       games), pieces agents; test success as E7 (every speaker x listener x
       object, 5 tokens); words saved as mouth-shape targets (unit space) and
       as strings; each agent's inventory (category mouth shapes).
parts  E9s's test with a pieces copier: each generation a fresh pieces agent
       hears TOKENS renders of every word of a set (its categories learn from
       all of them), then copies each word as the medoid of its strings. TopSim
       and fidelity as E9s.

Run:  SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m experiments.e11_pieces [--K 4 8 16]
"""
import experiments  # noqa: F401

import argparse
import copy
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments import e6_moving_naming as E6
from experiments import e9s_parts as S9
from experiments.e9_features import topsim, word_dist
from experiments.lib import pieces as P
from experiments.lib import seq_agent as A
from experiments.lib.noise import speech_ltas

AGENTS, OBJECTS, GAMES = 10, 20, 20000
RESULTS_DIR = Path('experiments/results/e11')


def game(job):
    _, seed, K, psd, ear_p, games = job
    E6.OBJECTS, E6.AGENTS = OBJECTS, AGENTS
    t0 = time.time()
    rng = np.random.default_rng([seed, 120, K])
    agents = [P.PieceAgent(np.random.default_rng([seed, 121, K, i]), psd, ear_p, K) for i in range(AGENTS)]
    success = np.zeros(games, bool)
    for g in range(games):
        s, h = rng.choice(AGENTS, 2, replace=False)
        o = int(rng.integers(OBJECTS))
        raw = agents[h].ear.raw(agents[s].speak(o, rng), rng)
        guess = agents[h].recognize(agents[h].ear.feat(raw), rng)
        success[g] = guess == o
        if not success[g]:
            agents[s].failed(o, guess, rng)
        agents[h].store(o, raw, rng, int(s))
    trng = np.random.default_rng([seed, 122, K])
    succ = np.full((AGENTS, AGENTS, OBJECTS), np.nan)
    for si, sp in enumerate(agents):
        for o in range(OBJECTS):
            if sp.word[o] is None:
                continue
            toks = [sp.speak(o, trng) for _ in range(E6.TEST_TOKENS)]
            for hi, hr in enumerate(agents):
                if hi != si:
                    succ[si, hi, o] = np.mean([hr.recognize(hr.ear.feat(hr.ear.raw(a, trng)), trng) == o for a in toks])
    per_obj = np.nanmean(succ, axis=(0, 1))
    used = [sorted({k for w in ag.word if w for k in w}) for ag in agents]
    return dict(mode='game', seed=seed, K=K, success=success.tolist(), test_success=float(np.nanmean(succ)),
                per_object=per_obj.tolist(), n_communicable=int(np.sum(per_obj >= E6.SUCCESS_BAR)),
                mean_length=float(np.mean([len(w) for ag in agents for w in ag.word if w])),
                strings=[[None if w is None else list(w) for w in ag.word] for ag in agents],
                words=[[ag.units(o) for o in range(OBJECTS)] for ag in agents],
                inventory=[[A.to_unit(m).tolist() for m in ag.motor] for ag in agents],
                categories_used=[len(u) for u in used], minutes=(time.time() - t0) / 60)


def parts(job):
    _, seed, K, psd, ear_p, cond = job
    E6.OBJECTS = S9.C * S9.S
    t0 = time.time()
    rng = np.random.default_rng([seed, 111, S9.CONDS.index(cond)])
    sets = [S9.word_sets(seed, k)[cond] for k in range(S9.SETS)]
    out = [dict(gen=0, topsim=[topsim([S9.units(ws)], S9.S) for ws in sets],
                length=float(np.mean([len(w) for ws in sets for w in ws])))]
    for g in range(1, S9.GENS + 1):
        new = []
        base = P.PieceAgent(np.random.default_rng([seed, 112, g, K]), psd, ear_p, K)   # one learner per generation
        for k, ws in enumerate(sets):
            ag = copy.deepcopy(base)                                  # a fresh copy of it for every set
            heard = [[ag.ear.feat(ag.ear.raw(A.produce(w, rng, psd), rng), rng, memory=True)
                      for _ in range(S9.TOKENS)] for w in ws]
            order = np.random.default_rng([seed, 113, g, k]).permutation([(o, t) for o in range(len(ws))
                                                                          for t in range(S9.TOKENS)])
            for o, t in order:                                       # categories learn from the whole set
                ag.label(heard[o][t], learn=True)
            cs = []
            for o in range(len(ws)):
                ag.word[o] = P.medoid([ag.label(x) for x in heard[o]])
                cs.append(ag.articulate(o))
            new.append(cs)
        prev, sets = sets, new
        out.append(dict(gen=g, topsim=[topsim([S9.units(ws)], S9.S) for ws in sets],
                        length=float(np.mean([len(w) for ws in sets for w in ws])),
                        fidelity=float(np.mean([word_dist(S9.units([a])[0], S9.units([b])[0])
                                                for ws0, ws1 in zip(prev, sets) for a, b in zip(ws0, ws1)])),
                        words=[[[A.to_unit(a).tolist() for a in w] for w in ws] for ws in sets]))
    return dict(mode='parts', seed=seed, K=K, cond=cond, gens=out, minutes=(time.time() - t0) / 60)


def work(job):
    return game(job) if job[0] == 'game' else parts(job)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--K', type=int, nargs='+', default=[8, 4, 16])
    ap.add_argument('--seeds', type=int, default=10)
    ap.add_argument('--seed0', type=int, default=0)
    ap.add_argument('--games', type=int, default=GAMES)
    ap.add_argument('--modes', nargs='+', default=['game', 'parts'])
    ap.add_argument('--procs', type=int, default=None)
    ap.add_argument('--tag', default='')
    args = ap.parse_args()
    assert A.SEG_S == 0.15, 'set SEQ_SEG_S=0.15'
    t0 = time.time()
    psd, ear_p = speech_ltas(), A.load_ear()
    seeds = list(range(args.seed0, args.seed0 + args.seeds))
    jobs = []
    if 'parts' in args.modes:                                          # short jobs first
        pass
    if 'game' in args.modes:
        jobs += [('game', s, K, psd, ear_p, args.games) for K in args.K for s in seeds]
    if 'parts' in args.modes:
        jobs += [('parts', s, K, psd, ear_p, c) for K in args.K for s in seeds[:5] for c in S9.CONDS]
    runs = []
    dd = RESULTS_DIR / f'{time.strftime("%Y%m%d-%H%M%S")}{args.tag}'
    dd.mkdir(parents=True, exist_ok=True)
    with Pool(args.procs) as p:
        for r in p.imap_unordered(work, jobs):
            runs.append(r)
            if r['mode'] == 'game':
                print(f"game K={r['K']} seed {r['seed']}: test {r['test_success']:.1%}, length {r['mean_length']:.1f}, "
                      f"categories used {np.mean(r['categories_used']):.1f} ({r['minutes']:.0f} min)", flush=True)
            else:
                print(f"parts K={r['K']} seed {r['seed']} {r['cond']} done ({r['minutes']:.0f} min)", flush=True)
            (dd / 'results.json').write_text(json.dumps(dict(runs=runs, args=vars(args)), default=float))
    print(f'done in {(time.time() - t0) / 60:.1f} min; outputs in {dd}')


if __name__ == '__main__':
    main()
