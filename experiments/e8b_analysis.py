"""
E8b analysis (registered with E8b): ancestor intelligibility and test success
after 1,800 post-founding games, by lifespan (replacement interval), seeds 0-7.
Uses the E8p/E8p2 runs for every=150 and the control.

Run:  python -m experiments.e8b_analysis
"""
import glob
import json

import numpy as np
from scipy.stats import spearmanr


def load(pattern, every):
    out = {}
    for f in sorted(glob.glob(pattern)):
        for r in json.load(open(f))['runs']:
            out[(r['cond'] if r['cond'] == 'control' else every, r['seed'])] = r
    return out


R = {}
R.update(load('experiments/results/e8/20261212-220803/results.json', 150))
R.update(load('experiments/results/e8/20261212-231055-s4-7/results.json', 150))
for e in (75, 50, 25):
    R.update(load(f'experiments/results/e8/*-life{e}/results.json', e))
S = range(8)
conds = ['control', 150, 75, 50, 25]


def fin(c, s, key):
    return R[(c, s)]['checks'][-1][key]


def t0(c, s):
    return R[(c, s)]['checks'][0]['test']


def pse(d):
    d = np.asarray(d)
    return d.mean(), d.std(ddof=1) / np.sqrt(len(d))


print('condition  final test  final ancestor  test-T0')
for c in conds:
    print(f'{str(c):8s}  {np.mean([fin(c, s, "test") for s in S]):.1%}  '
          f'{np.mean([fin(c, s, "ancestor") for s in S]):.1%}  '
          f'{np.mean([fin(c, s, "test") - t0(c, s) for s in S]):+.1%}')
m, se = pse([fin(25, s, 'ancestor') - fin('control', s, 'ancestor') for s in S])
print(f'H8c (every 25 ancestor below control by > 2 SE): {m:+.1%} ± {se:.1%} -> '
      f'{"SUPPORTED" if m < -2 * se else "FALSIFIED"}')
rho = [spearmanr([150, 75, 50, 25], [fin(c, s, 'ancestor') for c in (150, 75, 50, 25)])[0] for s in S]
m, se = pse(rho)
print(f'H8d (shorter lives, less ancestor intelligibility: per-seed rho(interval, ancestor) > 0 by > 2 SE): '
      f'{m:+.2f} ± {se:.2f} -> {"SUPPORTED" if m > 2 * se else "FALSIFIED"}')
for c in (75, 50, 25):
    m, se = pse([fin(c, s, 'test') - t0(c, s) for s in S])
    print(f'H8e every {c}: survives (final test - T0, - 2 SE > -10 points): {m:+.1%} ± {se:.1%} -> '
          f'{"yes" if m - 2 * se > -0.10 else "no"}')
