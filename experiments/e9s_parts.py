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

E9c (--copiers): the same, with other copiers (lib/copier.py): 'babble'
(default, as E9s), 'refineN' and 'reuseN' (N local-search steps). Non-babble
copiers copy each set's words in a random order (the same order for every
non-babble copier); 'reuse' treats the words it has already copied in that set
as known words.

Run:  SEQ_SEG_S=0.15 python -u -m experiments.e9s_parts [--copiers babble refine40 reuse40 refine120]
"""
import experiments  # noqa: F401

import argparse
import json
import os
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments.e9_features import topsim, word_dist
from experiments.lib import copier as CP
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
    seed, cond, psd, ear_p = args[:4]
    cop = args[4] if len(args) > 4 else 'babble'
    mode = cop.rstrip('0123456789')
    steps = int(cop[len(mode):] or 0)
    rng = np.random.default_rng([seed, 111, CONDS.index(cond)])
    sets = [word_sets(seed, k)[cond] for k in range(SETS)]
    out = [dict(gen=0, topsim=[topsim([units(ws)], S) for ws in sets],
                length=float(np.mean([len(w) for ws in sets for w in ws])))]
    for g in range(1, GENS + 1):
        words, ear, feats = A.babble(np.random.default_rng([seed, 112, g]), 0, psd, ear_p, n=1000)
        new = []
        for k, ws in enumerate(sets):
            cs = [None] * len(ws)
            order = (range(len(ws)) if mode == 'babble' else
                     np.random.default_rng([seed, 113, g, k, CONDS.index(cond)]).permutation(len(ws)))
            for o in order:
                mem = [ear.feat(ear.raw(A.produce(ws[o], rng, psd), rng), rng, memory=True) for _ in range(TOKENS)]
                cs[o] = CP.copy_word(mem, rng, psd, ear, words, feats, mode, steps,
                                     lexicon=[c for c in cs if c is not None])
            new.append(cs)
        prev, sets = sets, new
        out.append(dict(gen=g, topsim=[topsim([units(ws)], S) for ws in sets],
                        length=float(np.mean([len(w) for ws in sets for w in ws])),
                        fidelity=float(np.mean([word_dist(units([a])[0], units([b])[0])
                                                for ws0, ws1 in zip(prev, sets) for a, b in zip(ws0, ws1)])),
                        words=[[[A.to_unit(a).tolist() for a in w] for w in ws] for ws in sets]))
        print(f'seed {seed} {cond} {cop} gen {g} done', flush=True)
    return dict(seed=seed, cond=cond, copier=cop, gens=out,
                final_words=[[[A.to_unit(a).tolist() for a in w] for w in ws] for ws in sets])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seeds', type=int, default=5)
    ap.add_argument('--copiers', nargs='+', default=['babble'])
    ap.add_argument('--procs', type=int, default=None)
    ap.add_argument('--tag', default='')
    args = ap.parse_args()
    assert A.SEG_S, 'set SEQ_SEG_S'
    t0 = time.time()
    psd, ear_p = speech_ltas(), A.load_ear()
    cops = args.copiers
    jobs = [(s, c, psd, ear_p, cp) for cp in cops for s in range(args.seeds) for c in CONDS]
    with Pool(args.procs or len(jobs)) as p:
        res = p.map(job, jobs, chunksize=1)
    by = {(r['copier'], r['seed'], r['cond']): r for r in res}
    seeds = range(args.seeds)
    ts = {(cp, c, g): np.array([np.mean(by[(cp, s, c)]['gens'][g]['topsim']) for s in seeds])
          for cp in cops for c in CONDS for g in range(GENS + 1)}
    for cp in cops:
        for c in CONDS:
            print(f'{cp:10s} {c:10s} topsim by gen: ' + '  '.join(f'{ts[(cp, c, g)].mean():+.3f}' for g in range(GENS + 1))
                  + '   length: ' + '  '.join(f'{np.mean([by[(cp, s, c)]["gens"][g]["length"] for s in seeds]):.2f}'
                                              for g in range(GENS + 1))
                  + f'   gen-1 fidelity (unit DTW to source) '
                    f'{np.mean([by[(cp, s, c)]["gens"][1]["fidelity"] for s in seeds]):.3f}')
    out = dict(design='e9s' if cops == ['babble'] else 'e9c', copiers=cops, ear=ear_p, runs=res,
               host=os.uname().nodename)
    H = {}

    def paired(x):
        x = np.asarray(x, float)
        return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))

    def rep(name, x, rule, label):
        m, se = paired(x)
        H[name] = dict(diff=m, se=se, supported=bool(rule(m, se)))
        print(f'{name} {label}: {m:+.3f} ± {se:.3f} -> {"SUPPORTED" if H[name]["supported"] else "NOT SUPPORTED"}')
    gt = lambda m, se: m > 2 * se          # noqa: E731
    for cp in cops:                                             # per copier: E9s's H9s-a / H9s-b, and the control
        rep(f'{cp} parts survive (H9s-a form)', ts[(cp, 'structured', 1)] - ts[(cp, 'holistic', 1)], gt,
            'copy-1 structured - holistic > 2 SE')
        ratio = float(ts[(cp, 'structured', 1)].mean() / ts[(cp, 'structured', 0)].mean())
        H[f'{cp} ratio'] = dict(ratio=ratio, supported=bool(ratio >= 0.5),
                                ratio_copy3=float(ts[(cp, 'structured', 3)].mean() / ts[(cp, 'structured', 0)].mean()))
        print(f'{cp} copy-1 / source structured TopSim: {ratio:.2f} (copy 3: {H[f"{cp} ratio"]["ratio_copy3"]:.2f}) '
              f'-> {">= 0.5" if ratio >= 0.5 else "< 0.5"}')
        if cp != 'babble':
            inv = float((ts[(cp, 'holistic', 1)] - ts[(cp, 'holistic', 0)]).mean())
            ok = bool(inv < 0.10 and H[f'{cp} parts survive (H9s-a form)']['supported'])
            H[f'{cp} control'] = dict(holistic_gain=inv, passed=ok)
            print(f'{cp} CONTROL (holistic copy-1 - source < 0.10: {inv:+.3f}; and structured > holistic): '
                  f'{"PASSED" if ok else "FAILED: does not read as preserving structure"}')
    if 'babble' in cops:
        for cp in [c for c in cops if c != 'babble']:
            rep(f'H9c-c {cp} - babble', ts[(cp, 'structured', 1)] - ts[('babble', 'structured', 1)], gt,
                'copy-1 structured TopSim > 2 SE')
    if {'refine40', 'reuse40'} <= set(cops):
        print(f'H9c-a refine40 keeps >= half: {"SUPPORTED" if H["refine40 ratio"]["supported"] else "NOT SUPPORTED"}')
        rep('H9c-b reuse40 - refine40', ts[('reuse40', 'structured', 1)] - ts[('refine40', 'structured', 1)], gt,
            'copy-1 structured TopSim > 2 SE')
    out['hypotheses'] = H
    out['elapsed_s'] = time.time() - t0
    dd = RESULTS_DIR / (time.strftime('%Y%m%d-%H%M%S') + args.tag)
    dd.mkdir(parents=True, exist_ok=True)
    (dd / 'results.json').write_text(json.dumps(out, default=float))
    print(f'done in {(time.time() - t0) / 60:.1f} min; outputs in {dd}')


if __name__ == '__main__':
    main()
