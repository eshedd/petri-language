"""
E3m: do copies made from a blended memory come out shorter? (see EXPERIMENTS.md, E3m)

Per seed and condition, one fresh copier (variable-length babble 1,000 x 5
percepts, judge 3; E3e/E3v settings) imitates N_TRIALS memories of 10 tokens:
  single: 10 tokens of word A;
  near:   5 tokens of A + 5 of A' (A after NEAR_MUT mutate() moves);
  far:    5 tokens of A + 5 of an unrelated random word B.
A, A', B are the same across conditions within a seed.
Measure: copy length minus mean source length (A for single; mean of the two
sources otherwise).

Run:  SEQ_SEG_S=0.15 python -u -m experiments.e3m_blend
"""
import experiments  # noqa: F401

import argparse
import json
import os
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments.lib import seq_agent as A
from experiments.lib.noise import speech_ltas

N_TRIALS, TOKENS, NEAR_MUT = 60, 10, 2
CONDS = ('single', 'near', 'far')
RESULTS_DIR = Path('experiments/results/e3m')


def sources(seed):
    r = np.random.default_rng([seed, 90])
    out = []
    for _ in range(N_TRIALS):
        a = A.random_word(r, 0)
        a2 = a
        for _ in range(NEAR_MUT):
            a2 = A.mutate(a2, r)
        out.append((a, a2, A.random_word(r, 0)))
    return out


def job(args):
    seed, cond, psd, ear_p = args
    rng = np.random.default_rng([seed, 91, CONDS.index(cond)])
    words, ear, feats = A.babble(np.random.default_rng([seed, 92]), 0, psd, ear_p, n=1000)
    res = []
    for a, a2, b in sources(seed):
        src = {'single': [a] * TOKENS, 'near': [a, a2] * (TOKENS // 2), 'far': [a, b] * (TOKENS // 2)}[cond]
        mem = [ear.feat(ear.raw(A.produce(w, rng, psd), rng), rng, memory=True) for w in src]
        c = A.imitate(mem, rng, psd, ear, words, feats, 0, n_percepts=5, n_judge=3)
        res.append(dict(copy=len(c), src=float(np.mean([len(w) for w in src])), a=len(a), a2=len(a2), b=len(b)))
    return dict(seed=seed, cond=cond, trials=res)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seeds', type=int, default=5)
    args = ap.parse_args()
    assert A.SEG_S, 'set SEQ_SEG_S'
    t0 = time.time()
    psd, ear_p = speech_ltas(), A.load_ear()
    jobs = [(s, c, psd, ear_p) for s in range(args.seeds) for c in CONDS]
    with Pool(len(jobs)) as p:
        res = p.map(job, jobs, chunksize=1)
    by = {(r['seed'], r['cond']): r for r in res}
    short = {c: np.array([np.mean([t['copy'] - t['src'] for t in by[(s, c)]['trials']])
                          for s in range(args.seeds)]) for c in CONDS}
    for c in CONDS:
        print(f'{c:6s}: copy length - source length {short[c].mean():+.2f} '
              f'(per seed {", ".join(f"{x:+.2f}" for x in short[c])})')
    out = dict(design='e3m', ear=ear_p, runs=res, host=os.uname().nodename)
    for c in ('far', 'near'):
        d = short[c] - short['single']
        m, se = float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d)))
        out[f'h_{c}'] = dict(diff=m, se=se, supported=bool(m < -2 * se))
        print(f'H3m-{c} ({c} blend shorter than single, relative to sources, by > 2 SE): {m:+.2f} ± {se:.2f} -> '
              f'{"SUPPORTED" if m < -2 * se else "FALSIFIED"}')
    out['elapsed_s'] = time.time() - t0
    dd = RESULTS_DIR / time.strftime('%Y%m%d-%H%M%S')
    dd.mkdir(parents=True, exist_ok=True)
    (dd / 'results.json').write_text(json.dumps(out, default=float))
    print(f'done in {(time.time() - t0) / 60:.1f} min; outputs in {dd}')


if __name__ == '__main__':
    main()
