"""
E7: words find their own length (see EXPERIMENTS.md, E7).

The E6-R2 naming game (same social rules, ear, imitation) with:
  - variable-length words: 1..LMAX targets x SEQ_SEG_S s (E3v); invented
    words are random babble items, so they start at mixed lengths;
  - uneven object frequency: object r (0-based) is chosen with p ~ 1/(r+1);
  - effort: every word choice (imitation's babble pick, its local search,
    the shift away after a misunderstanding) adds lam * (number of targets)
    to the objective. Nothing else shortens or lengthens words: local search
    nudges, inserts or deletes a target with equal probability.
Conditions: lam values, paired on seed.

Run:  SEQ_SEG_S=0.15 python -u -m experiments.e7_effort --effort 0 0.9 [0.3 3] [--quick]
"""
import experiments  # noqa: F401

import argparse
from collections import deque
import json
import os
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from experiments import e6_moving_naming as E6
from experiments.lib import seq_agent as A
from experiments.lib.noise import speech_ltas

PRIMARY = (0.0, 0.9)          # registered contrast; other lam values are context
NONINF = 0.10                 # H7c margin
RESULTS_DIR = Path('experiments/results/e7')


def imitate_eff(lam, target, rng, psd, ear, words, feats, steps, repel=(), start=None, n_percepts=1, n_judge=1):
    '''seq_agent.imitate with lam * len(word) added to every candidate's J.'''
    def J_feat(x):
        return ear.dist(x, target) - sum(b * ear.dist(x, o) for b, o in repel if o)

    def J_word(w):
        return float(np.mean([J_feat(ear.feat(ear.raw(A.produce(w, rng, psd), rng)))
                              for _ in range(n_judge)])) + lam * len(w)

    if start is None:
        scores = [float(np.mean([J_feat(x) for x in f[:n_percepts]])) + lam * len(w)
                  for w, f in zip(words, feats)]
        i = int(np.argmin(scores))
        cur, cur_j = words[i], scores[i]
    else:
        cur, cur_j = start, J_word(start)
    for _ in range(steps):
        cand = A.mutate(cur, rng)
        j = J_word(cand)
        if j < cur_j:
            cur, cur_j = cand, j
    return cur


class Agent(E6.Agent):
    def __init__(self, rng, psd, ear_p, imit, lam, single_source=False):
        super().__init__(rng, 0, psd, ear_p, 'babble', imit)
        self.lam = lam
        self.single_source = single_source              # E7b: imitate from the last speaker's tokens only
        self.src = [deque(maxlen=E6.MEMORY) for _ in range(E6.OBJECTS)]

    def _target(self, o, rng):
        if not (self.single_source and self.mem[o]):
            return super()._target(o, rng)
        mem, src = list(self.mem[o]), list(self.src[o])
        return [m for m, sp in zip(mem, src) if sp == src[-1]][-E6.TARGET_LAST:]

    noshift = False                                     # E11a: after a misunderstanding, plain re-copy (no shift away)

    def failed(self, o, guess, rng):
        if guess == o or self.word[o] is None:
            return
        if self.noshift:
            self.word[o] = imitate_eff(self.lam, self._target(o, rng), rng, self.psd, self.ear, self.bwords,
                                       self.bfeats, 0, (), n_percepts=self.n_perc, n_judge=self.n_judge)
            return
        self.b[(o, guess)] = min(self.b.get((o, guess), 0.0) + E6.B_STEP, E6.B_CAP)
        self.word[o] = imitate_eff(self.lam, self._target(o, rng), rng, self.psd, self.ear, self.bwords,
                                   self.bfeats, E6.FAIL_STEPS, self._repel(o), start=self.word[o],
                                   n_percepts=self.n_perc, n_judge=self.n_judge)

    def store(self, o, raw, rng, speaker=-1):
        self.mem[o].append(self.ear.feat(raw, rng, memory=True))
        self.src[o].append(speaker)
        self.stores[o] += 1
        if self.stores[o] % E6.REFRESH_EVERY == 1:
            self.word[o] = imitate_eff(self.lam, self._target(o, rng), rng, self.psd, self.ear, self.bwords,
                                       self.bfeats, 0, self._repel(o), n_percepts=self.n_perc,
                                       n_judge=self.n_judge)


def run(job):
    seed, lam, psd, ear_p, games, objects, imit = job[:7]
    uniform = job[7] if len(job) > 7 else False
    single = job[8] if len(job) > 8 else False
    noshift = job[9] if len(job) > 9 else False
    quiet_speaker = job[10] if len(job) > 10 else False
    report = job[11] if len(job) > 11 else 0
    if quiet_speaker:                                   # E14: no speaker-side noise (timing, articulation)
        A.JITTER, A.TIMING_CV = 0.0, 0.0
    E6.OBJECTS = objects                                # set per worker (spawned processes)
    p_obj = np.ones(objects) if uniform else 1 / np.arange(1, objects + 1)
    p_rank = 1 / np.arange(1, objects + 1)              # rank used for rho (= p_obj unless uniform)
    p_obj /= p_obj.sum()
    rng = np.random.default_rng([seed, 70])             # same world events for every lam
    t0 = time.time()
    agents = [Agent(np.random.default_rng([seed, 71, i]), psd, ear_p, imit, lam, single) for i in range(E6.AGENTS)]
    for ag in agents:
        ag.noshift = noshift
    success = np.zeros(games, bool)
    lens = []                                           # mean word length over agents, every 1,000 games
    for g in range(games):
        s, h = rng.choice(E6.AGENTS, 2, replace=False)
        o = int(rng.choice(objects, p=p_obj))
        raw = agents[h].ear.raw(agents[s].speak(o, rng), rng)
        guess = agents[h].recognize(agents[h].ear.feat(raw), rng)
        success[g] = guess == o
        if not success[g]:
            agents[s].failed(o, guess, rng)
        agents[h].store(o, raw, rng, int(s))
        if (g + 1) % 1000 == 0:
            lens.append(float(np.mean([len(w) for ag in agents for w in ag.word if w is not None])))
        if report and (g + 1) % report == 0:              # E14: progress line only (no rng use)
            Lp = np.array([[np.nan if w is None else len(w) for w in ag.word] for ag in agents], float)
            rp = np.nanmean([spearmanr(p_rank[~np.isnan(l)], l[~np.isnan(l)])[0] for l in Lp])
            print(f'  seed {seed} quiet={quiet_speaker} game {g + 1}: last {report} understood '
                  f'{success[g + 1 - report:g + 1].mean():.0%}, mean length {np.nanmean(Lp):.2f}, '
                  f'rho(freq, length) {rp:+.2f}', flush=True)
    succ = np.full((E6.AGENTS, E6.AGENTS, objects), np.nan)
    for si, sp in enumerate(agents):
        for o in range(objects):
            toks = [sp.speak(o, rng) for _ in range(E6.TEST_TOKENS)]
            for hi, hr in enumerate(agents):
                if hi != si:
                    succ[si, hi, o] = np.mean([hr.recognize(hr.ear.feat(hr.ear.raw(a, rng)), rng) == o
                                               for a in toks])
    per_obj = np.nanmean(succ, axis=(0, 1))
    L = np.array([[np.nan if w is None else len(w) for w in ag.word] for ag in agents], float)
    rhos = [spearmanr(p_rank[~np.isnan(l)], l[~np.isnan(l)])[0] for l in L]
    return dict(seed=seed, lam=lam, success=success.tolist(),
                test_success=float(np.nanmean(succ)),
                test_success_weighted=float(per_obj @ p_obj), per_object=per_obj.tolist(),
                n_communicable=int(np.sum(per_obj >= E6.SUCCESS_BAR)),
                lengths=L.tolist(), mean_length=float(np.nanmean(L)),
                length_sd_between_objects=float(np.nanmean(np.nanstd(L, axis=1))),
                rho_freq_length=float(np.nanmean(rhos)), length_curve=lens,
                words=[[None if w is None else [A.to_unit(a).tolist() for a in w] for w in ag.word]
                       for ag in agents],
                minutes=(time.time() - t0) / 60)


def paired(by, a, b, key):
    d = np.array([by[a][s][key] - by[b][s][key] for s in sorted(by[a])])
    se = d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else float('nan')
    return float(d.mean()), float(se)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--effort', type=float, nargs='+', required=True)
    ap.add_argument('--objects', type=int, default=20)
    ap.add_argument('--games', type=int, default=E6.GAMES)
    ap.add_argument('--seeds', type=int, default=5)
    ap.add_argument('--babble', type=int, default=1000)
    ap.add_argument('--percepts', type=int, default=5)
    ap.add_argument('--judge', type=int, default=3)
    ap.add_argument('--procs', type=int, default=None)
    ap.add_argument('--quick', action='store_true')
    ap.add_argument('--tag', default='')
    ap.add_argument('--uniform', action='store_true', help='E7u: all objects equally frequent')
    ap.add_argument('--single-source', action='store_true', help='E7b: imitate from the last speaker only')
    ap.add_argument('--no-shift', action='store_true', help='E11a: plain re-copy after a misunderstanding')
    ap.add_argument('--quiet-speaker', action='store_true', help='E14: no speaker-side timing/articulation noise')
    ap.add_argument('--report', type=int, default=0, help='print progress every N games (0: off)')
    args = ap.parse_args()
    assert A.SEG_S, 'set SEQ_SEG_S (variable-length words)'
    t0 = time.time()
    psd, ear_p = speech_ltas(), A.load_ear()
    games = 300 if args.quick else args.games
    seeds = range(1) if args.quick else range(args.seeds)
    imit = (args.babble, args.percepts, args.judge)
    jobs = [(s, lam, psd, ear_p, games, args.objects, imit, args.uniform, args.single_source, args.no_shift, args.quiet_speaker, args.report) for s in seeds for lam in args.effort]
    res = []
    with Pool(args.procs or len(jobs)) as p:
        for r in p.imap_unordered(run, jobs):
            res.append(r)
            print(f'  [{len(res)}/{len(jobs)}] seed {r["seed"]} lam={r["lam"]} finished ({r["minutes"]:.0f} min)',
                  flush=True)
    note = '  [QUICK: NOT A RESULT]' if args.quick else ''
    by = {lam: {r['seed']: r for r in res if r['lam'] == lam} for lam in args.effort}
    for lam in args.effort:
        rs = [by[lam][s] for s in sorted(by[lam])]
        print(f'lam={lam}: test {np.mean([r["test_success"] for r in rs]):.1%} '
              f'(freq-weighted {np.mean([r["test_success_weighted"] for r in rs]):.1%})  '
              f'communicable {np.mean([r["n_communicable"] for r in rs]):.1f}/{args.objects}  '
              f'length {np.mean([r["mean_length"] for r in rs]):.2f} '
              f'(SD across objects {np.mean([r["length_sd_between_objects"] for r in rs]):.2f})  '
              f'rho(freq,len) {np.mean([r["rho_freq_length"] for r in rs]):+.2f}{note}')
    out = dict(design='e7', effort=args.effort, objects=args.objects, games=games, ear=ear_p, imitation=imit,
               seg_s=A.SEG_S, lmax=A.LMAX, runs=res, quick=args.quick, host=os.uname().nodename)
    if all(l in by for l in PRIMARY) and len(seeds) > 1:
        lo, hi = PRIMARY
        m, se = paired(by, hi, lo, 'mean_length')
        out['h7a'] = dict(diff=m, se=se, supported=bool(m < -2 * se))
        print(f'H7a (lam {hi} words shorter than lam {lo} by > 2 SE): {m:+.2f} ± {se:.2f} targets -> '
              f'{"SUPPORTED" if out["h7a"]["supported"] else "FALSIFIED"}')
        m, se = paired(by, hi, lo, 'rho_freq_length')
        rho_hi = np.mean([by[hi][s]['rho_freq_length'] for s in by[hi]])
        out['h7b'] = dict(diff=m, se=se, rho=float(rho_hi), supported=bool(rho_hi < 0 and m < -2 * se))
        print(f'H7b (rho(freq,len) < 0 at lam {hi}, and below lam {lo} by > 2 SE): rho {rho_hi:+.2f}, '
              f'diff {m:+.2f} ± {se:.2f} -> {"SUPPORTED" if out["h7b"]["supported"] else "FALSIFIED"}')
        m, se = paired(by, hi, lo, 'test_success')
        out['h7c'] = dict(diff=m, se=se, supported=bool(m - 2 * se > -NONINF))
        print(f'H7c (lam {hi} test success no more than {NONINF:.0%} below lam {lo}): {m:+.1%} ± {se:.1%} -> '
              f'{"SUPPORTED" if out["h7c"]["supported"] else "FALSIFIED"}')
    out['elapsed_s'] = time.time() - t0
    dd = RESULTS_DIR / f'{time.strftime("%Y%m%d-%H%M%S")}{args.tag}{"-quick" if args.quick else ""}'
    dd.mkdir(parents=True, exist_ok=True)
    (dd / 'results.json').write_text(json.dumps(out, default=float))
    print(f'done in {(time.time() - t0) / 60:.1f} min; outputs in {dd}')


if __name__ == '__main__':
    main()
