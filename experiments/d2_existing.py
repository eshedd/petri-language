"""
D2 (exploratory, existing data; no hypotheses): D1b's human-vowel
transcription applied to saved words.

A. Generations (E8f, k = 2 words): cross-agent transcription agreement per
   object and share of targets inside a human vowel ellipse, at T0 / T1 / T2,
   by condition (turnover, control, and their frozen versions). Paired over
   seeds: T2 - T0, and turnover - control at T2.
B. Frequency (E7 at lambda 0, Zipf object frequency; E7u uniform as control):
   Spearman rho, per seed, between object frequency rank and cross-agent
   agreement. Negative rho = frequent (low rank) words agree more.
C. EH1's 8 words: pairwise transcription agreement; Ethan's confused pairs
   (circle-triangle, triangle-cross, cross-circle) vs all other pairs.

Run:  python -u -m experiments.d2_existing
"""
import experiments  # noqa: F401

import json
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from experiments import d1b_stability as B

E8F = Path('experiments/results/e8/20261214-140823-e8f/results.json')
E7 = Path('experiments/results/e7/20261213-041549/results.json')
E7U = Path('experiments/results/e7/20261213-080918-uniform/results.json')
EH1_OBJS = [13, 15, 12, 16, 19, 11, 14, 3]
CONFUSED = [(0, 2), (2, 5), (0, 5)]


def job(args):
    key, units = args
    return key, B.transcribe((units, list(key)[-4:] if len(key) > 4 else list(key)))


def seedkey(*xs):
    return [abs(hash(x)) % (2 ** 31) if isinstance(x, str) else int(x) for x in xs]


def human_share(units_list):
    from experiments.d1_pieces import judge, init
    init()
    J = [judge(u)[1] for u in units_list]
    return float(np.mean([j is True for j in J]))


def agreement(trans):
    '''trans: list over agents of transcriptions (None = no word) -> mean pairwise agreement.'''
    t = [x for x in trans if x is not None]
    return float(np.mean([B.agree(a, b) for a, b in combinations(t, 2)])) if len(t) > 1 else np.nan


def run_pool(items):
    jobs = [(k, u) for k, u in items]
    with Pool(8) as p:
        res = p.map(_tr, [(seedkey(*k), u) for k, u in jobs], chunksize=8)
    return {k: r for (k, _), r in zip(jobs, res)}


def _tr(a):
    return B.transcribe((a[1], a[0]))


def main():
    out = {}
    # A. generations
    d = json.loads(E8F.read_text())
    items = []
    for r in d['runs']:
        for c in r['checks']:
            for ai, ag in enumerate(c['words']):
                for o, w in enumerate(ag):
                    if w:
                        items.append(((r['cond'], r['seed'], c['turnover'], ai, o), w))
    T = run_pool(items)
    print('A. Generations (E8f): cross-agent transcription agreement (same-agent re-render ~0.73, different objects ~0.14)')
    A = {}
    for r in d['runs']:
        for c in r['checks']:
            nA, nO = len(c['words']), len(c['words'][0])
            ag = np.nanmean([agreement([T.get((r['cond'], r['seed'], c['turnover'], ai, o)) for ai in range(nA)])
                             for o in range(nO)])
            A[(r['cond'], r['seed'], c['turnover'])] = ag
    seeds = sorted({r['seed'] for r in d['runs']})
    conds = ['turnover', 'control', 'turnover-frozen', 'control-frozen']
    for cd in conds:
        v = np.array([[A[(cd, s, t)] for t in range(3)] for s in seeds])
        dd = v[:, 2] - v[:, 0]
        print(f'   {cd:16s} T0 {v[:, 0].mean():.2f}  T1 {v[:, 1].mean():.2f}  T2 {v[:, 2].mean():.2f}   '
              f'T2 - T0 {dd.mean():+.3f} ± {dd.std(ddof=1) / np.sqrt(len(dd)):.3f}')
    x = np.array([A[('turnover', s, 2)] - A[('control', s, 2)] for s in seeds])
    print(f'   turnover - control at T2: {x.mean():+.3f} ± {x.std(ddof=1) / np.sqrt(len(x)):.3f}')
    out['generations'] = {f'{k[0]}|{k[1]}|{k[2]}': v for k, v in A.items()}
    # B. frequency
    print('B. Frequency: Spearman rho(frequency rank, cross-agent agreement) per seed (negative = frequent words agree more)')
    for name, path in (('E7 Zipf', E7), ('E7u uniform', E7U)):
        dd = json.loads(path.read_text())
        runs = [r for r in dd['runs'] if r['lam'] == 0.0]
        items = [((name, r['seed'], ai, o), w) for r in runs for ai, ag in enumerate(r['words'])
                 for o, w in enumerate(ag) if w]
        T = run_pool(items)
        rhos, curves = [], []
        for r in runs:
            nA, nO = len(r['words']), len(r['words'][0])
            agr = np.array([agreement([T.get((name, r['seed'], ai, o)) for ai in range(nA)]) for o in range(nO)])
            ok = ~np.isnan(agr)
            rhos.append(spearmanr(np.arange(nO)[ok], agr[ok])[0])
            curves.append(agr.tolist())
        rhos = np.array(rhos)
        top = np.nanmean([c[:5] for c in curves])
        bot = np.nanmean([c[-5:] for c in curves])
        print(f'   {name:12s} rho {rhos.mean():+.2f} ± {rhos.std(ddof=1) / np.sqrt(len(rhos)):.2f} (seeds {len(rhos)})   '
              f'agreement 5 most frequent {top:.2f}, 5 least {bot:.2f}')
        out[name] = dict(rho=rhos.tolist(), agreement=curves)
    # C. EH1
    dd = json.loads(E7U.read_text())
    from experiments.e9_features import word_dist
    run = max(dd['runs'], key=lambda r: (r['n_communicable'], r['test_success']))
    words = []
    for o in EH1_OBJS:
        ws = [ag[o] for ag in run['words'] if ag[o] is not None]
        D = np.array([[word_dist(a, b) for b in ws] for a in ws])
        words.append(ws[int(np.argmin(D.sum(1)))])
    items = [(('eh1', o, r), words[o]) for o in range(8) for r in range(5)]
    T = run_pool(items)
    names = B.D.NAMES
    print('C. EH1 words (5 renders each):')
    for o in range(8):
        print(f'   {names[o]:8s} targets {len(words[o])}  e.g. {"-".join(T[("eh1", o, 0)])} | {"-".join(T[("eh1", o, 1)])}')
    pa = {}
    for a, b in combinations(range(8), 2):
        pa[(a, b)] = np.mean([B.agree(T[('eh1', a, r)], T[('eh1', b, r2)]) for r in range(5) for r2 in range(5)])
    conf = [pa[p] for p in CONFUSED]
    rest = [v for k, v in pa.items() if k not in CONFUSED]
    print(f'   agreement between confused pairs {np.mean(conf):.2f} (each {", ".join(f"{c:.2f}" for c in conf)}); '
          f'other pairs {np.mean(rest):.2f} (max {max(rest):.2f})')
    out['eh1'] = {f'{a}-{b}': v for (a, b), v in pa.items()}
    Path('experiments/results/d1/d2.json').write_text(json.dumps(out, default=float))


if __name__ == '__main__':
    main()
