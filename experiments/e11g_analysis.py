"""
E11g analysis (registered): H11g-b, D1b transcription agreement at T4,
pieces turnover - whole turnover (paired by seed index), > 2 SE; agreement
at every check reported.

Run:  SEQ_SEG_S=0.15 python -u -m experiments.e11g_analysis <pieces dir> <whole dir>
"""
import experiments  # noqa: F401

import json
import sys
from pathlib import Path

import numpy as np

from experiments.e11_analysis import agreement, paired


def main():
    runs = {nm: [r for r in json.loads((Path(d) / 'results.json').read_text())['runs']]
            for nm, d in zip(('pieces', 'whole'), sys.argv[1:3])}
    A = {}
    for nm, rs in runs.items():
        for cond in ('turnover', 'control'):
            for t in range(5):
                ws = {r['seed']: r['checks'][t]['words'] for r in rs if r['cond'] == cond}
                A[(nm, cond, t)] = agreement(ws, f'{nm}{cond}{t}')
            print(f'{nm:6s} {cond:8s} agreement by check ' +
                  ' '.join(f'{np.mean(list(A[(nm, cond, t)].values())):.2f}' for t in range(5)))
    seeds = sorted(A[('pieces', 'turnover', 4)])
    m, se = paired([A[('pieces', 'turnover', 4)][s] - A[('whole', 'turnover', 4)][s] for s in seeds])
    print(f'H11g-b agreement at T4, pieces - whole (turnover) > 2 SE: {m:+.3f} ± {se:.3f} -> '
          f'{"SUPPORTED" if m > 2 * se else "NOT SUPPORTED"}')
    Path(sys.argv[1], 'e11g_analysis.json').write_text(json.dumps(dict(diff=m, se=se)))


if __name__ == '__main__':
    main()
