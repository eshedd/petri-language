"""
E6: naming game with moving words vs held words (see EXPERIMENTS.md, E6).

E1-A4 social rules carried over to sequence words, chosen ear (E0i):
  - hearer stores each token (FIFO 40 exemplars per object, memory noise)
    and adopts a word that sounds like its memory (imitation, every 10th
    store of that object, from its own babble [+ local search]);
  - speaker self-monitors and re-produces a token it would itself
    misrecognize (E1-A3: 1 redraw, 3 after a misunderstanding with that
    competitor);
  - after a misunderstanding (o heard as o'), the speaker raises a repulsion
    weight b(o, o') by 0.1 (cap 0.5) and takes 5 local-search steps on its
    word for o, minimizing D(word, memory o) - sum b * D(word, memory o')
    (sequence version of E1-A4's shift away).
Conditions: k targets per word (moving) vs 1 (held), same code, paired seeds.

Run:  arch -arm64 .venv/bin/python -u -m experiments.e6_moving_naming --k K --method babble|search [--quick]
"""
import experiments  # noqa: F401

import argparse
import json
import time
from collections import deque
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments.lib import seq_agent as A
from experiments.lib.noise import speech_ltas

AGENTS, OBJECTS, GAMES = 10, 20, 20_000
MEMORY, TARGET_LAST = 40, 10
REFRESH_EVERY, SEARCH_STEPS, FAIL_STEPS = 10, 10, 5
B_STEP, B_CAP, MAX_REPEL = 0.1, 0.5, 2
REDRAW_BASE, REDRAW_TROUBLE = 1, 3
TEST_TOKENS, SUCCESS_BAR, WINDOW = 5, 0.80, 1000
SEEDS = range(5)
CLUSTER_THETA = 0.10
RESULTS_DIR = Path('experiments/results/e6')


class Agent:
    def __init__(self, rng, k, psd, ear_p, method, imit=(None, 1, 1)):
        self.psd, self.method = psd, method
        n_babble, self.n_perc, self.n_judge = imit       # E3e/E3f imitation settings
        self.bwords, self.ear, self.bfeats = A.babble(rng, k, psd, ear_p, n=n_babble)
        self.word = [None] * OBJECTS
        self.mem = [deque(maxlen=MEMORY) for _ in range(OBJECTS)]
        self.stores = np.zeros(OBJECTS, int)
        self.b = {}                                     # (o, o') -> repulsion weight

    def recognize(self, x, rng):
        known = [o for o in range(OBJECTS) if self.mem[o]]
        if not known:
            return int(rng.integers(OBJECTS))
        return known[int(np.argmin([self.ear.dist(x, list(self.mem[o])) for o in known]))]

    def _repel(self, o):
        pairs = sorted(((b, o2) for (o1, o2), b in self.b.items() if o1 == o and self.mem[o2]), reverse=True)
        return [(b, list(self.mem[o2])[-TARGET_LAST:]) for b, o2 in pairs[:MAX_REPEL]]

    def _target(self, o, rng):
        if self.mem[o]:
            return list(self.mem[o])[-TARGET_LAST:]
        return [self.ear.feat(self.ear.raw(A.produce(self.word[o], rng, self.psd), rng))]

    def say(self, o, rng):
        if self.word[o] is None:                        # invent: a random babble item
            self.word[o] = list(self.bwords[int(rng.integers(len(self.bwords)))])
        return self.word[o]

    def speak(self, o, rng):
        audio = A.produce(self.say(o, rng), rng, self.psd)
        if not self.mem[o]:
            return audio
        heard = self.recognize(self.ear.feat(self.ear.raw(audio, rng)), rng)
        if heard == o:
            return audio
        for _ in range(REDRAW_TROUBLE if (o, heard) in self.b else REDRAW_BASE):
            audio = A.produce(self.word[o], rng, self.psd)
            if self.recognize(self.ear.feat(self.ear.raw(audio, rng)), rng) == o:
                break
        return audio

    def failed(self, o, guess, rng):
        if guess == o or self.word[o] is None:
            return
        self.b[(o, guess)] = min(self.b.get((o, guess), 0.0) + B_STEP, B_CAP)
        self.word[o] = A.imitate(self._target(o, rng), rng, self.psd, self.ear, self.bwords,
                                 self.bfeats, FAIL_STEPS, self._repel(o), start=self.word[o],
                                 n_percepts=self.n_perc, n_judge=self.n_judge)

    def store(self, o, raw, rng):
        self.mem[o].append(self.ear.feat(raw, rng, memory=True))
        self.stores[o] += 1
        if self.stores[o] % REFRESH_EVERY == 1:
            self.word[o] = A.imitate(self._target(o, rng), rng, self.psd, self.ear, self.bwords,
                                     self.bfeats, SEARCH_STEPS if self.method == 'search' else 0,
                                     self._repel(o), n_percepts=self.n_perc, n_judge=self.n_judge)


def reuse_ratio(words):
    '''Targets per cluster: single-linkage clusters of all targets (unit
    articulation space) at CLUSTER_THETA.'''
    U = np.array([A.to_unit(a) for w in words for a in w])
    n = len(U)
    parent = list(range(n))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    D = np.linalg.norm(U[:, None] - U[None], axis=-1)
    for i, j in zip(*np.where(np.triu(D < CLUSTER_THETA, 1))):
        parent[find(i)] = find(j)
    return n / len({find(i) for i in range(n)})


def run(job):
    seed, k, method, psd, ear_p, games, objects = job[:7]
    imit = job[7] if len(job) > 7 else (None, 1, 1)
    global OBJECTS
    OBJECTS = objects                                   # set per worker (spawned processes)
    rng = np.random.default_rng([seed, 60, k])
    t0 = time.time()
    agents = [Agent(np.random.default_rng([seed, 61, k, i]), k, psd, ear_p, method, imit) for i in range(AGENTS)]
    success = np.zeros(games, bool)
    for g in range(games):
        s, h = rng.choice(AGENTS, 2, replace=False)
        o = int(rng.integers(OBJECTS))
        raw = agents[h].ear.raw(agents[s].speak(o, rng), rng)
        guess = agents[h].recognize(agents[h].ear.feat(raw), rng)
        success[g] = guess == o
        if not success[g]:
            agents[s].failed(o, guess, rng)
        agents[h].store(o, raw, rng)
    succ = np.full((AGENTS, AGENTS, OBJECTS), np.nan)
    for si, sp in enumerate(agents):
        for o in range(OBJECTS):
            toks = [sp.speak(o, rng) for _ in range(TEST_TOKENS)]
            for hi, hr in enumerate(agents):
                if hi != si:
                    succ[si, hi, o] = np.mean([hr.recognize(hr.ear.feat(hr.ear.raw(a, rng)), rng) == o
                                               for a in toks])
    per_obj = np.nanmean(succ, axis=(0, 1))
    words = [[None if w is None else [A.to_unit(a).tolist() for a in w] for w in ag.word] for ag in agents]
    reuse = rand_reuse = None
    if k > 1:
        reuse = float(np.mean([reuse_ratio([w for w in ag.word if w is not None]) for ag in agents]))
        rr = np.random.default_rng([seed, 62, k])
        rand_reuse = float(np.mean([reuse_ratio([A.random_word(rr, k) for _ in range(OBJECTS)])
                                    for _ in range(AGENTS)]))
    return dict(seed=seed, k=k, method=method, success=success.tolist(),
                test_success=float(np.nanmean(succ)), per_object=per_obj.tolist(),
                n_communicable=int(np.sum(per_obj >= SUCCESS_BAR)), words=words,
                reuse=reuse, random_reuse=rand_reuse,
                path_length=float(np.mean([A.path_length(w) for ag in agents for w in ag.word if w])),
                minutes=(time.time() - t0) / 60)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--k', type=int, required=True)
    ap.add_argument('--method', choices=['babble', 'search'], required=True)
    ap.add_argument('--quick', action='store_true')
    # E6-D diagnostic: held only, smaller world, memory-noise override
    ap.add_argument('--objects', type=int, default=OBJECTS)
    ap.add_argument('--games', type=int, default=GAMES)
    ap.add_argument('--sigma-m', type=float, nargs='*', default=None)
    ap.add_argument('--tag', default='')
    ap.add_argument('--babble', type=int, default=None)
    ap.add_argument('--percepts', type=int, default=1)
    ap.add_argument('--judge', type=int, default=1)
    args = ap.parse_args()
    t0 = time.time()
    psd, ear_p = speech_ltas(), A.load_ear()
    games = 300 if args.quick else args.games
    seeds = range(1) if args.quick else SEEDS
    if args.sigma_m is not None:                        # E6-D: k=1 only, one arm per sigma_m
        jobs = [(s, 1, args.method, psd, dict(ear_p, sigma_m=sm), games, args.objects)
                for s in seeds for sm in args.sigma_m]
        return diag(jobs, args, t0)
    imit = (args.babble, args.percepts, args.judge)
    jobs = [(s, kk, args.method, psd, ear_p, games, args.objects, imit) for s in seeds for kk in (args.k, 1)]
    res = []
    with Pool(len(jobs)) as p:              # all jobs at once: no slow tail (results unaffected)
        for r in p.imap_unordered(run, jobs):
            res.append(r)
            print(f'  [{len(res)}/{len(jobs)}] seed {r["seed"]} k={r["k"]} finished ({r["minutes"]:.0f} min)', flush=True)
    note = '  [QUICK: NOT A RESULT]' if args.quick else ''
    by = {kk: {r['seed']: r for r in res if r['k'] == kk} for kk in (args.k, 1)}
    for kk in (args.k, 1):
        ts = [by[kk][s]['test_success'] for s in sorted(by[kk])]
        nc = [by[kk][s]['n_communicable'] for s in sorted(by[kk])]
        last = [np.mean(by[kk][s]['success'][-WINDOW:]) for s in sorted(by[kk])]
        print(f'k={kk}: test success {np.mean(ts):.1%} ± {np.std(ts):.1%}   communicable objects '
              f'{np.mean(nc):.1f}   last-{WINDOW}-games success {np.mean(last):.1%}{note}')
    d = np.array([by[args.k][s]['test_success'] - by[1][s]['test_success'] for s in sorted(by[1])])
    se = d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else float('nan')
    h6a = bool(d.mean() > 2 * se)
    print(f'H6a (moving > held test success by > 2 SE): {d.mean():+.1%} ± {se:.1%} -> '
          f'{"SUPPORTED" if h6a else "FALSIFIED"}{note}')
    h6b = None
    if args.k > 1:
        rd = np.array([by[args.k][s]['reuse'] - by[args.k][s]['random_reuse'] for s in sorted(by[args.k])])
        rse = rd.std(ddof=1) / np.sqrt(len(rd)) if len(rd) > 1 else float('nan')
        h6b = bool(rd.mean() > 2 * rse)
        print(f'H6b (reuse of targets beyond random by > 2 SE): agents '
              f'{np.mean([by[args.k][s]["reuse"] for s in by[args.k]]):.2f} vs random '
              f'{np.mean([by[args.k][s]["random_reuse"] for s in by[args.k]]):.2f} '
              f'(diff {rd.mean():+.2f} ± {rse:.2f}) -> {"SUPPORTED" if h6b else "FALSIFIED"}{note}')
    out = dict(k=args.k, method=args.method, ear=ear_p, imitation=imit, h6a=h6a, h6a_diff=float(d.mean()), h6a_se=float(se),
               h6b=h6b, runs=res, quick=args.quick, elapsed_s=time.time() - t0)
    dd = RESULTS_DIR / f'{time.strftime("%Y%m%d-%H%M%S")}{args.tag}{"-quick" if args.quick else ""}'
    dd.mkdir(parents=True, exist_ok=True)
    (dd / 'results.json').write_text(json.dumps(out, default=float))
    print(f'done in {(time.time() - t0) / 60:.1f} min; outputs in {dd}')


def diag(jobs, args, t0):
    '''E6-D: held-word game under several memory-noise levels.'''
    res = []
    with Pool(min(len(jobs), 8)) as p:
        for r in p.imap_unordered(diag_run, jobs):
            res.append(r)
            print(f'  [{len(res)}/{len(jobs)}] seed {r["seed"]} sigma_m={r["sigma_m"]:.2f} '
                  f'test {r["test_success"]:.1%} ({r["minutes"]:.0f} min)', flush=True)
    note = '  [QUICK: NOT A RESULT]' if args.quick else ''
    by = {}
    for r in res:
        by.setdefault(r['sigma_m'], {})[r['seed']] = r
    for sm in sorted(by):
        ts = [by[sm][s]['test_success'] for s in sorted(by[sm])]
        se = np.std(ts, ddof=1) / np.sqrt(len(ts)) if len(ts) > 1 else float('nan')
        last = [np.mean(by[sm][s]['success'][-WINDOW:]) for s in sorted(by[sm])]
        nc = [by[sm][s]['n_communicable'] for s in sorted(by[sm])]
        print(f'sigma_m={sm:.2f}: test success {np.mean(ts):.1%} ± {se:.1%} (per seed '
              f'{", ".join(f"{t:.0%}" for t in ts)})  communicable {np.mean(nc):.1f}/{args.objects}  '
              f'last-{WINDOW} {np.mean(last):.1%}{note}')
    if len(by) == 2:
        lo, hi = sorted(by)
        d = np.array([by[lo][s]['test_success'] - by[hi][s]['test_success'] for s in sorted(by[lo])])
        se = d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else float('nan')
        print(f'sigma_m {lo:.2f} minus {hi:.2f}: {d.mean():+.1%} ± {se:.1%} (paired SE){note}')
    out = dict(design='e6d', objects=args.objects, games=jobs[0][5], runs=res, quick=args.quick,
               elapsed_s=time.time() - t0)
    dd = RESULTS_DIR / f'{time.strftime("%Y%m%d-%H%M%S")}-e6d{args.tag}{"-quick" if args.quick else ""}'
    dd.mkdir(parents=True, exist_ok=True)
    (dd / 'results.json').write_text(json.dumps(out, default=float))
    print(f'done in {(time.time() - t0) / 60:.1f} min; outputs in {dd}')


def diag_run(job):
    r = run(job)
    r['sigma_m'] = job[4]['sigma_m']
    return r


if __name__ == '__main__':
    main()
