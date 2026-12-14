"""
E9s: do shared word parts survive imitation? (see EXPERIMENTS.md, E9s)

Per seed, SETS word sets of 16 words for a 4 colours x 4 shapes world:
  structured: word(o) = colour part + shape part (each part 1-3 random targets);
  holistic:   one random word per object, same length as the structured word.
Each generation, a fresh copier (variable-length babble 1,000 x 5 percepts,
judge 3; E3m settings) imitates every word from a memory of TOKENS tokens of
it (one speaker, as E3m 'single'). The next generation copies the copies.
Measure: TopSim of each set (e9_features.topsim) before copying and after
each generation; length.

Run:  SEQ_SEG_S=0.15 python -u -m experiments.e9s_parts
"""
import experiments  # noqa: F401

import argparse
import json
import os
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments.e9_features import topsim
from experiments.lib import seq_agent as A
from experiments.lib.noise import speech_ltas

SETS, TOKENS, GENS, C, S = 4, 10, 3, 4, 4
CONDS = ('structured', 'holistic')
RESULTS_DIR = Path('experiments/results/e9s')


def word_sets(seed, k):
    r = np.random.default_rng([seed, 110, k])
    col = [A.random_word(r, int(r.integers(1, 4))) for _ in range(C)]
    shp = [A.random_word(r, int(r.integers(1, 4))) for _ in range(S)]
    st = [col[o // S] + shp[o % S] for o in range(C * S)]
    return {'structured': st, 'holistic': [A.random_word(r, len(w)) for w in st]}


def units(ws):
    return [[A.to_unit(a) for a in w] for w in ws]


def job(args):
    seed, cond, psd, ear_p = args
    rng = np.random.default_rng([seed, 111, CONDS.index(cond)])
    sets = [word_sets(seed, k)[cond] for k in range(SETS)]
    out = [dict(gen=0, topsim=[topsim([units(ws)], S) for ws in sets],
                length=float(np.mean([len(w) for ws in sets for w in ws])))]
    for g in range(1, GENS + 1):
        words, ear, feats = A.babble(np.random.default_rng([seed, 112, g]), 0, psd, ear_p, n=1000)
        new = []
        for ws in sets:
            cs = []
            for w in ws:
                mem = [ear.feat(ear.raw(A.produce(w, rng, psd), rng), rng, memory=True) for _ in range(TOKENS)]
                cs.append(A.imitate(mem, rng, psd, ear, words, feats, 0, n_percepts=5, n_judge=3))
            new.append(cs)
        sets = new
        out.append(dict(gen=g, topsim=[topsim([units(ws)], S) for ws in sets],
                        length=float(np.mean([len(w) for ws in sets for w in ws]))))
        print(f'seed {seed} {cond} gen {g}: topsim {np.mean(out[-1]["topsim"]):+.3f}', flush=True)
    return dict(seed=seed, cond=cond, gens=out,
                final_words=[[[A.to_unit(a).tolist() for a in w] for w in ws] for ws in sets])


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
    seeds = range(args.seeds)
    ts = {(c, g): np.array([np.mean(by[(s, c)]['gens'][g]['topsim']) for s in seeds])
          for c in CONDS for g in range(GENS + 1)}
    for c in CONDS:
        print(f'{c:10s} topsim by gen: ' + '  '.join(f'{ts[(c, g)].mean():+.3f}' for g in range(GENS + 1)) +
              '   length: ' + '  '.join(f'{np.mean([by[(s, c)]["gens"][g]["length"] for s in seeds]):.2f}'
                                         for g in range(GENS + 1)))
    out = dict(design='e9s', ear=ear_p, runs=res, host=os.uname().nodename)
    d = ts[('structured', 1)] - ts[('holistic', 1)]
    m, se = float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d)))
    out['h_a'] = dict(diff=m, se=se, supported=bool(m > 2 * se))
    print(f'H9s-a (gen-1 copies: structured - holistic TopSim > 2 SE): {m:+.3f} ± {se:.3f} -> '
          f'{"SUPPORTED" if m > 2 * se else "NOT SUPPORTED"}')
    ratio = float(ts[('structured', 1)].mean() / ts[('structured', 0)].mean())
    out['h_b'] = dict(ratio=ratio, supported=bool(ratio >= 0.5))
    print(f'H9s-b (gen-1 structured TopSim >= half of source): ratio {ratio:.2f} -> '
          f'{"SUPPORTED" if ratio >= 0.5 else "NOT SUPPORTED"}')
    out['elapsed_s'] = time.time() - t0
    dd = RESULTS_DIR / time.strftime('%Y%m%d-%H%M%S')
    dd.mkdir(parents=True, exist_ok=True)
    (dd / 'results.json').write_text(json.dumps(out, default=float))
    print(f'done in {(time.time() - t0) / 60:.1f} min; outputs in {dd}')


if __name__ == '__main__':
    main()
