"""
E9e: is E9's "no structure" partly the measure? (see EXPERIMENTS.md, E9e)

Re-analysis only, no new games. TopSim as E9 (per agent, Spearman between
meaning distance and word distance over object pairs, mean over agents),
but word distance is measured in sound: mean DTW between renders of the two
words heard by a reference agent ear (lib/sound_dist; L listeners x R
renders per word; the same listeners for every word set).

1. Calibration on E9s word sets (regenerated with e9s_parts.word_sets;
   no agents involved): structured sources must score high, holistic ones
   near zero (registered thresholds below). If not, nothing else is read.
2. E9 words at every check (experiments/results/e9/20261214-*).
Reported alongside: the articulatory (E9) TopSim of the same words, and how
well articulatory distance predicts sound distance.

Run:  SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m experiments.e9e_sound_topsim
"""
import experiments  # noqa: F401

import argparse
import glob
import json
import os
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from experiments import e9s_parts as S9
from experiments.e9_features import topsim as unit_topsim, word_dist
from experiments.lib import seq_agent as A
from experiments.lib import sound_dist as SD
from experiments.lib.noise import speech_ltas

LISTENERS, RENDERS, SHAPES = 3, 3, 4
CAL_STRUCT_MIN, CAL_HOLI_MAX = 0.30, 0.15
RESULTS_DIR = Path('experiments/results/e9e')
_EARS = None


def _init(psd, ear_p):
    global _EARS, _PSD
    _PSD = psd
    _EARS = [SD.listener(li, 0, psd, ear_p) for li in range(LISTENERS)]


def set_scores(args):
    '''Sound TopSim for one word set (list of 16 unit-space words, None = unknown), per listener,
    plus Spearman(unit distance, sound distance) over pairs.'''
    key, ws, seedkey = args
    known = [o for o, w in enumerate(ws) if w is not None]
    md = [int(a // SHAPES != b // SHAPES) + int(a % SHAPES != b % SHAPES)
          for i, a in enumerate(known) for b in known[i + 1:]]
    ud = [word_dist(ws[a], ws[b]) for i, a in enumerate(known) for b in known[i + 1:]]
    ts, agree = [], []
    for li, ear in enumerate(_EARS):
        D = SD.dmatrix([ws[o] for o in known], ear, _PSD, np.random.default_rng([*seedkey, li]), RENDERS)
        sd = [D[i, j] for i in range(len(known)) for j in range(i + 1, len(known))]
        ts.append(spearmanr(md, sd)[0] if len(set(md)) > 1 else np.nan)
        agree.append(spearmanr(ud, sd)[0])
    return key, dict(sound=float(np.nanmean(ts)), per_listener=[float(t) for t in ts],
                     unit=unit_topsim([ws], SHAPES), unit_sound_rho=float(np.mean(agree)))


def paired(x):
    x = np.asarray(x, float)
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--procs', type=int, default=8)
    ap.add_argument('--e9', default='experiments/results/e9/20261214-*')
    ap.add_argument('--e9s', default='experiments/results/e9s/20261214-080221')
    ap.add_argument('--smoke', action='store_true', help='a few sets only, for errors (not a result)')
    args = ap.parse_args()
    assert A.SEG_S == 0.15, 'set SEQ_SEG_S=0.15'
    t0 = time.time()
    psd, ear_p = speech_ltas(), A.load_ear()

    jobs = []
    for s in range(5):                                           # calibration: E9s sources
        for k in range(S9.SETS):
            for cond, ws in S9.word_sets(s, k).items():
                jobs.append((('cal-source', cond, s, k), S9.units(ws), (s, 1, k, cond == 'holistic')))
    e9s = json.loads((Path(args.e9s) / 'results.json').read_text())
    for r in e9s['runs']:                                        # reported: E9s gen-3 copies
        for k, ws in enumerate(r['final_words']):
            jobs.append((('cal-copy3', r['cond'], r['seed'], k), ws, (r['seed'], 2, k, r['cond'] == 'holistic')))
    runs = {}
    for f in sorted(glob.glob(args.e9 + '/results.json')):
        d = json.loads(Path(f).read_text())
        name = Path(f).parent.name.split('-', 2)[2]               # random, analogy, random-tight, analogy-tight
        for r in d['runs']:
            arm = f'{r["invent"]}/{r["cond"]}' + ('120' if 'tight' in name else ('240' if r['cond'] == 'turnover' else ''))
            runs[(arm, r['seed'])] = r
            for c in r['checks']:
                for ai, ws in enumerate(c['words']):
                    jobs.append((('e9', arm, r['seed'], c['turnover'], ai), ws,
                                 (r['seed'], 3, c['turnover'], ai, len(arm))))
    if args.smoke:
        jobs = jobs[:4] + [j for j in jobs if j[0][0] == 'e9'][:4]
    print(f'{len(jobs)} word sets, {LISTENERS} listeners x {RENDERS} renders', flush=True)
    with Pool(args.procs, initializer=_init, initargs=(psd, ear_p)) as p:
        res = dict(p.imap_unordered(set_scores, jobs, chunksize=4))
    out = dict(design='e9e', listeners=LISTENERS, renders=RENDERS, ear=ear_p, smoke=args.smoke,
               scores={'|'.join(map(str, k)): v for k, v in res.items()})
    if args.smoke:
        print('smoke: ran without errors (numbers not read)')
    else:
        def cal(kind, cond, s, m='sound'):
            return np.mean([res[(kind, cond, s, k)][m] for k in range(S9.SETS)])
        st = [cal('cal-source', 'structured', s) for s in range(5)]
        ho = [cal('cal-source', 'holistic', s) for s in range(5)]
        dm, dse = paired(np.array(st) - np.array(ho))
        ok = bool(np.mean(st) >= CAL_STRUCT_MIN and abs(np.mean(ho)) <= CAL_HOLI_MAX and dm > 2 * dse)
        out['calibration'] = dict(structured=float(np.mean(st)), holistic=float(np.mean(ho)), diff=dm, se=dse,
                                  passed=ok,
                                  unit_structured=float(np.mean([cal('cal-source', 'structured', s, 'unit')
                                                                 for s in range(5)])),
                                  unit_holistic=float(np.mean([cal('cal-source', 'holistic', s, 'unit')
                                                               for s in range(5)])))
        print(f'CALIBRATION (E9s sources): structured {np.mean(st):+.3f}, holistic {np.mean(ho):+.3f}, '
              f'diff {dm:+.3f} ± {dse:.3f} -> {"PASSED" if ok else "FAILED: sound measure not read"}')
        for cond in ('structured', 'holistic'):
            c3 = [cal('cal-copy3', cond, s) for s in range(5)]
            out['calibration'][f'copy3_{cond}'] = float(np.mean(c3))
            print(f'  reported: E9s copy-3 {cond}: sound {np.mean(c3):+.3f}, unit '
                  f'{np.mean([cal("cal-copy3", cond, s, "unit") for s in range(5)]):+.3f}')
        arms = sorted({a for a, _ in runs})
        cells = {}
        for arm in arms:
            seeds = sorted(s for a, s in runs if a == arm)
            nck = len(runs[(arm, seeds[0])]['checks'])
            for ci in range(nck):
                for m in ('sound', 'unit', 'unit_sound_rho'):
                    v = [np.mean([res[('e9', arm, s, runs[(arm, s)]['checks'][ci]['turnover'], ai)][m]
                                  for ai in range(len(runs[(arm, s)]['checks'][ci]['words']))]) for s in seeds]
                    cells[(arm, ci, m)] = v
            print(f'{arm:20s} sound TopSim by check: ' +
                  ' '.join(f'{np.mean(cells[(arm, ci, "sound")]):+.3f}' for ci in range(nck)) +
                  f'   (unit, final {np.mean(cells[(arm, nck - 1, "unit")]):+.3f}; '
                  f'unit~sound distance rho {np.mean(cells[(arm, nck - 1, "unit_sound_rho")]):+.2f})')
            out.setdefault('cells', {})[arm] = {m: [list(map(float, cells[(arm, ci, m)])) for ci in range(nck)]
                                                for m in ('sound', 'unit', 'unit_sound_rho')}
        fa = cells[('analogy/turnover240', 4, 'sound')]
        fr = cells[('random/turnover240', 4, 'sound')]
        m, se = paired(np.array(fa) - np.array(fr))
        out['H9e'] = dict(diff=m, se=se, supported=bool(ok and m > 2 * se))
        print(f'H9e (final sound TopSim, analogy - random, every 240 > 2 SE): {m:+.3f} ± {se:.3f} -> '
              f'{"SUPPORTED" if m > 2 * se else "NOT SUPPORTED"}' + ('' if ok else '  [calibration failed: not read]'))
    out['elapsed_s'] = time.time() - t0
    dd = RESULTS_DIR / (time.strftime('%Y%m%d-%H%M%S') + ('-smoke' if args.smoke else ''))
    dd.mkdir(parents=True, exist_ok=True)
    (dd / 'results.json').write_text(json.dumps(out, default=float))
    print(f'done in {(time.time() - t0) / 60:.1f} min; outputs in {dd}')


if __name__ == '__main__':
    main()
