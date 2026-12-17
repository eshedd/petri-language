"""
E9: objects with features, across generations (see EXPERIMENTS.md, E9).

World: OBJECTS = C colours x S shapes (object o has colour o // S, shape o % S),
equally frequent. Agents: E7's (variable-length words 1..LMAX x SEQ_SEG_S,
babble imitation 1,000 x 5, judge 3, lam = 0). Generations as E8: founding,
frozen ancestors, then the oldest agent is replaced every EVERY games by a
newborn that only listens for QUIET games.

Naming an object never heard named (--invent):
  random   (E9-1, baseline): a random babble item, as in all earlier runs.
  analogy  (E9-2): build it from words for known objects that share a feature.
    For each feature (colour, shape) with known related objects, the part is
    the longest run of targets two related words share (DTW-aligned, unit
    distance < SHARE_THETA); with one related word, or no shared run, a whole
    related word. Parts are joined in the agent's own order (fixed at birth,
    random), trimmed to LMAX. With one feature only, its part plus one random
    target. With none, a random babble item.

Measured at the end of founding and after each full turnover: test success,
ancestor intelligibility, and topographic similarity (TopSim): per agent,
Spearman rho between meaning distance (number of differing features) and
word distance (DTW over unit articulatory targets), averaged over agents.

Run:  SEQ_SEG_S=0.15 python -u -m experiments.e9_features [--quick]
"""
import experiments  # noqa: F401

import argparse
import json
import os
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from experiments import e6_moving_naming as E6
from experiments import e7_effort as E7
from experiments.e8_generations import freeze, test, words
from experiments.lib import seq_agent as A
from experiments.lib.noise import speech_ltas

RESULTS_DIR = Path('experiments/results/e9')
SHARE_THETA = 0.15


def word_dist(u, v):
    '''DTW over unit articulatory targets, normalised by len(u) + len(v).'''
    u, v = np.asarray(u), np.asarray(v)
    D = np.full((len(u) + 1, len(v) + 1), np.inf)
    D[0, 0] = 0
    for i in range(1, len(u) + 1):
        for j in range(1, len(v) + 1):
            D[i, j] = np.linalg.norm(u[i - 1] - v[j - 1]) + min(D[i - 1, j], D[i, j - 1], D[i - 1, j - 1])
    return D[-1, -1] / (len(u) + len(v))


def topsim(agent_words, shapes):
    '''Mean over agents of Spearman(meaning distance, word distance) over object pairs.'''
    out = []
    for ws in agent_words:
        known = [o for o, w in enumerate(ws) if w is not None]
        md, wd = [], []
        for a in range(len(known)):
            for b in range(a + 1, len(known)):
                o1, o2 = known[a], known[b]
                md.append(int(o1 // shapes != o2 // shapes) + int(o1 % shapes != o2 % shapes))
                wd.append(word_dist(ws[o1], ws[o2]))
        if len(set(md)) > 1:
            out.append(spearmanr(md, wd)[0])
    return float(np.nanmean(out)) if out else float('nan')


def shared_part(w1, w2):
    '''Longest run of targets of w1 aligned (DTW) with targets of w2 within SHARE_THETA.'''
    u, v = [A.to_unit(a) for a in w1], [A.to_unit(a) for a in w2]
    D = np.full((len(u) + 1, len(v) + 1), np.inf)
    D[0, 0] = 0
    for i in range(1, len(u) + 1):
        for j in range(1, len(v) + 1):
            D[i, j] = np.linalg.norm(u[i - 1] - v[j - 1]) + min(D[i - 1, j], D[i, j - 1], D[i - 1, j - 1])
    i, j, match = len(u), len(v), [False] * len(u)
    while i > 0 and j > 0:
        if np.linalg.norm(u[i - 1] - v[j - 1]) < SHARE_THETA:
            match[i - 1] = True
        k = int(np.argmin([D[i - 1, j - 1], D[i - 1, j], D[i, j - 1]]))
        i, j = (i - 1, j - 1) if k == 0 else (i - 1, j) if k == 1 else (i, j - 1)
    best, cur = (0, 0), 0
    for t, m in enumerate(match):
        cur = cur + 1 if m else 0
        if cur > best[1] - best[0]:
            best = (t - cur + 1, t + 1)
    return list(w1[best[0]:best[1]])


class Agent(E7.Agent):
    '''E7 agent; with invent='analogy', names unheard objects from related words.'''
    def __init__(self, rng, psd, ear_p, imit, invent, shapes):
        super().__init__(rng, psd, ear_p, imit, 0.0)
        self.invent, self.shapes = invent, shapes
        self.order = int(rng.integers(2))               # 0: colour part first, 1: shape part first
        self.n_analogy = 0

    def part(self, rel, rng):
        ws = [self.word[o] for o in rel]
        if len(ws) >= 2:
            i, j = rng.choice(len(ws), 2, replace=False)
            p = shared_part(ws[i], ws[j])
            if p:
                return p
        return list(ws[int(rng.integers(len(ws)))])

    def say(self, o, rng):
        if self.word[o] is None and self.invent == 'analogy':
            S = self.shapes
            known = [x for x in range(E6.OBJECTS) if x != o and self.word[x] is not None]
            col = [x for x in known if x // S == o // S]
            shp = [x for x in known if x % S == o % S]
            parts = [self.part(r, rng) for r in (col, shp) if r]
            if parts:
                if len(parts) == 2 and self.order:
                    parts = parts[::-1]
                w = [a for p in parts for a in p]
                if len(parts) == 1:
                    w = w + A.random_word(rng, 1)
                self.word[o] = w[:A.LMAX]
                self.n_analogy += 1
        return super().say(o, rng)


def common_run(a, b):
    '''E12: longest run of categories shared exactly by strings a and b.'''
    best = ()
    for i in range(len(a)):
        for j in range(len(b)):
            k = 0
            while i + k < len(a) and j + k < len(b) and a[i + k] == b[j + k]:
                k += 1
            if k > len(best):
                best = tuple(a[i:i + k])
    return best


def topsim_str(agents, shapes):
    '''E12: TopSim with normalised edit distance between category strings.'''
    from experiments.lib.pieces import edit
    out = []
    for ag in agents:
        known = [o for o, w in enumerate(ag.word) if w is not None]
        md, wd = [], []
        for a in range(len(known)):
            for b in range(a + 1, len(known)):
                o1, o2 = known[a], known[b]
                md.append(int(o1 // shapes != o2 // shapes) + int(o1 % shapes != o2 % shapes))
                wd.append(edit(ag.word[o1], ag.word[o2]))
        if len(set(md)) > 1 and len(set(wd)) > 1:
            out.append(spearmanr(md, wd)[0])
    return float(np.nanmean(out)) if out else float('nan')


def piece_agent(rng, psd, ear_p, K, invent, shapes):
    '''E12: a pieces agent (lib/pieces.py) with E9's naming rule for unheard objects, on strings.'''
    from experiments.lib.pieces import PieceAgent

    class PieceE9(PieceAgent):
        def part(self, rel, rng):
            ws = [self.word[o] for o in rel]
            if len(ws) >= 2:
                i, j = rng.choice(len(ws), 2, replace=False)
                p = common_run(ws[i], ws[j])
                if p:
                    return p
            return tuple(ws[int(rng.integers(len(ws)))])

        def say(self, o, rng):
            if self.word[o] is None and self.invent == 'analogy':
                S = self.shapes
                known = [x for x in range(E6.OBJECTS) if x != o and self.word[x] is not None]
                col = [x for x in known if x // S == o // S]
                shp = [x for x in known if x % S == o % S]
                parts = [self.part(r, rng) for r in (col, shp) if r]
                if parts:
                    if len(parts) == 2 and self.order:
                        parts = parts[::-1]
                    w = tuple(k for p in parts for k in p)
                    if len(parts) == 1:
                        w = w + (int(rng.integers(self.K)),)
                    self.word[o] = w[:A.LMAX]
                    self.n_analogy += 1
            return super().say(o, rng)
    ag = PieceE9(rng, psd, ear_p, K)
    ag.invent, ag.shapes, ag.order, ag.n_analogy = invent, shapes, int(rng.integers(2)), 0
    return ag


def run(job):
    seed, cond, psd, ear_p, colours, shapes, found, every, quiet, turnovers, imit, n_agents, invent = job[:13]
    pieces_k = job[13] if len(job) > 13 else None
    objects = colours * shapes
    E6.OBJECTS, E6.AGENTS = objects, n_agents
    rng = np.random.default_rng([seed, 100])
    trng = np.random.default_rng([seed, 102])
    t0 = time.time()
    n = n_agents

    def newborn(i):
        if pieces_k:                                    # E12
            return piece_agent(np.random.default_rng([seed, 101, i]), psd, ear_p, pieces_k, invent, shapes)
        return Agent(np.random.default_rng([seed, 101, i]), psd, ear_p, imit, invent, shapes)
    agents = [newborn(i) for i in range(n)]
    born = [0] * n
    nb = n
    success, checks = [], []
    ancestors = None
    total = found + turnovers * n * every
    for g in range(total + 1):
        if g == found:
            ancestors = [freeze(a) for a in agents]
        if g >= found and (g - found) % (n * every) == 0:
            W = words(agents)
            checks.append(dict(turnover=(g - found) // (n * every), game=g,
                               test=test(agents, agents, objects, trng, True),
                               ancestor=test(agents, ancestors, objects, trng, False),
                               topsim=topsim(W, shapes), words=W,
                               mean_length=float(np.mean([len(w) for ag in W for w in ag if w is not None]))))
            if pieces_k:
                checks[-1]['topsim_str'] = topsim_str(agents, shapes)
                checks[-1]['strings'] = [[None if w is None else list(w) for w in ag.word] for ag in agents]
        if g == total:
            break
        if cond == 'turnover' and g >= found and (g - found) % every == 0:
            i = int(np.argmin(born))
            agents[i] = newborn(nb)
            born[i] = g
            nb += 1
        listening = {i for i in range(n) if born[i] > 0 and g - born[i] < quiet}
        speakers = [i for i in range(n) if i not in listening]
        s = int(rng.choice(speakers))
        h = int(rng.choice([i for i in range(n) if i != s]))
        o = int(rng.integers(objects))
        raw = agents[h].ear.raw(agents[s].speak(o, rng), rng)
        guess = agents[h].recognize(agents[h].ear.feat(raw), rng)
        success.append(bool(guess == o))
        if guess != o:
            agents[s].failed(o, guess, rng)
        agents[h].store(o, raw, rng, s)
    return dict(seed=seed, cond=cond, invent=invent, success=success, checks=checks,
                n_analogy=int(sum(a.n_analogy for a in agents)), minutes=(time.time() - t0) / 60)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--colours', type=int, default=4)
    ap.add_argument('--shapes', type=int, default=4)
    ap.add_argument('--agents', type=int, default=6)
    ap.add_argument('--found', type=int, default=4800)
    ap.add_argument('--every', type=int, default=240)
    ap.add_argument('--quiet', type=int, default=160)
    ap.add_argument('--turnovers', type=int, default=4)
    ap.add_argument('--seeds', type=int, default=5)
    ap.add_argument('--conds', nargs='+', default=['turnover', 'control'])
    ap.add_argument('--invent', default='random', choices=['random', 'analogy'])
    ap.add_argument('--procs', type=int, default=None)
    ap.add_argument('--quick', action='store_true')
    ap.add_argument('--tag', default='')
    ap.add_argument('--pieces', type=int, default=None, help='E12: pieces agents with K categories')
    ap.add_argument('--seed0', type=int, default=0)
    args = ap.parse_args()
    assert A.SEG_S, 'set SEQ_SEG_S'
    t0 = time.time()
    psd, ear_p = speech_ltas(), A.load_ear()
    imit = (1000, 5, 3)
    seeds = range(1) if args.quick else range(args.seed0, args.seed0 + args.seeds)
    found, every, quiet = (200, 20, 10) if args.quick else (args.found, args.every, args.quiet)
    jobs = [(s, c, psd, ear_p, args.colours, args.shapes, found, every, quiet, args.turnovers, imit,
             args.agents, args.invent) + ((args.pieces,) if args.pieces else ()) for s in seeds for c in args.conds]
    res = []
    with Pool(args.procs or len(jobs)) as p:
        for r in p.imap_unordered(run, jobs):
            res.append(r)
            print(f'  [{len(res)}/{len(jobs)}] seed {r["seed"]} {r["cond"]} finished ({r["minutes"]:.0f} min)',
                  flush=True)
    note = '  [QUICK: NOT A RESULT]' if args.quick else ''
    for c in args.conds:
        rs = [r for r in res if r['cond'] == c]
        for t in range(args.turnovers + 1):
            ck = [r['checks'][t] for r in rs]
            ts = (f'  topsim_str {np.nanmean([x["topsim_str"] for x in ck]):+.3f}' if 'topsim_str' in ck[0] else '')
            print(f'{c} T{t}: test {np.mean([x["test"] for x in ck]):.1%}  ancestor '
                  f'{np.mean([x["ancestor"] for x in ck]):.1%}  topsim {np.nanmean([x["topsim"] for x in ck]):+.3f}{ts}  '
                  f'length {np.mean([x["mean_length"] for x in ck]):.2f}{note}')
    out = dict(design='e9', args=vars(args), ear=ear_p, imitation=imit, runs=res, host=os.uname().nodename,
               elapsed_s=time.time() - t0)
    dd = RESULTS_DIR / f'{time.strftime("%Y%m%d-%H%M%S")}-{args.invent}{args.tag}{"-quick" if args.quick else ""}'
    dd.mkdir(parents=True, exist_ok=True)
    (dd / 'results.json').write_text(json.dumps(out, default=float))
    print(f'done in {(time.time() - t0) / 60:.1f} min; outputs in {dd}')


if __name__ == '__main__':
    main()
