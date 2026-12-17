"""
E8n analysis (registered hypotheses; see EXPERIMENTS.md, E8n): combines the
three runs (tight, wide, plastic) and tests learnability gains paired by seed.

Run:  python -m experiments.e8n_analysis <tight dir> <wide dir> <plastic dir>
"""
import json
import sys
from pathlib import Path

import numpy as np


def load(d):
    return {r['seed']: r for r in json.loads((Path(d) / 'results.json').read_text())['runs']}


def paired(x):
    x = np.asarray(x, float)
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))


def main():
    arms = dict(zip(('tight', 'wide', 'plastic'), (load(d) for d in sys.argv[1:4])))
    seeds = sorted(set.intersection(*(set(a) for a in arms.values())))
    out = {}
    for nm, a in arms.items():
        T = len(a[seeds[0]]['checks']) - 1
        rows = []
        for k in ('test', 'ancestor', 'learn_hear', 'learn_say'):
            v = np.array([[a[s]['checks'][t][k] for t in range(T + 1)] for s in seeds])
            rows.append(f'{k} ' + ' '.join(f'{x:.1%}' for x in v.mean(0)))
        print(f'{nm:8s} ' + ' | '.join(rows))
    T = len(arms['tight'][seeds[0]]['checks']) - 1

    def gain(nm, k):
        return np.array([arms[nm][s]['checks'][T][k] - arms[nm][s]['checks'][0][k] for s in seeds])
    for name, k in (('H8n', 'learn_say'), ('H8n-hear', 'learn_hear')):
        m, se = paired(gain('tight', k) - gain('wide', k))
        out[name] = dict(diff=m, se=se, supported=bool(m > 2 * se))
        print(f'{name} {k} gain (T{T} - T0), tight - wide > 2 SE: {m:+.3f} ± {se:.3f} -> '
              f'{"SUPPORTED" if m > 2 * se else "NOT SUPPORTED"}')
    for nm in arms:
        for k in ('learn_say', 'learn_hear', 'test'):
            m, se = paired(gain(nm, k))
            print(f'   reported: {nm} {k} T{T} - T0 {m:+.3f} ± {se:.3f}')
    (Path(sys.argv[1]) / 'e8n_analysis.json').write_text(json.dumps(out))


if __name__ == '__main__':
    main()
