"""E16a analysis: changed words and shared-drift regularity (see EXPERIMENTS.md, E16a)."""
import json
import sys
from collections import Counter

import numpy as np


def ps(x):
    x = np.array(x, float)
    return x.mean(), x.std(ddof=1) / np.sqrt(len(x))


def cos(u, v):
    return float(u @ v / (np.linalg.norm(u) * np.linalg.norm(v)))


def regularity(snaps):
    '''Mean cosine of drift vectors of matched categories across agents, minus unmatched pairs.'''
    same, other = [], []
    for s1, s2 in zip(snaps, snaps[1:]):
        a1 = {a['uid']: np.array(a['motor']) for a in s1['agents']}
        a2 = {a['uid']: np.array(a['motor']) for a in s2['agents']}
        both = [u for u in a1 if u in a2]
        drift = {u: a2[u] - a1[u] for u in both}
        for i, ua in enumerate(both):
            for ub in both[i + 1:]:
                for k in range(len(a1[ua])):
                    da = drift[ua][k]
                    if not np.any(da):
                        continue
                    m = int(np.argmin(((a1[ub] - a1[ua][k]) ** 2).sum(1)))
                    for j in range(len(a1[ub])):
                        db = drift[ub][j]
                        if np.any(db):
                            (same if j == m else other).append(cos(da, db))
    return (float(np.mean(same)) - float(np.mean(other)) if same and other else float('nan'),
            len(same), float(np.mean(same)) if same else float('nan'), float(np.mean(other)) if other else float('nan'))


def main(path):
    runs = sorted(json.load(open(path))['runs'], key=lambda r: r['seed'])
    for r in runs:
        print(f'seed {r["seed"]}: changed words by turnover',
              [round(p['changed'], 2) for p in r['progress']], ' understood',
              [round(p['success'], 2) for p in r['progress']])
        print('   word changes by cause', dict(Counter(e[5] for e in r['events'])))
    fin = [r['progress'][-1]['changed'] for r in runs]
    print(f'H16-change: changed words at T{runs[0]["progress"][-1]["turnover"]} {np.mean(fin):.2f} '
          f'(per seed {np.round(fin, 2).tolist()}) -> {"SUPPORTED" if np.mean(fin) >= 0.20 else "NOT SUPPORTED"}')
    regs = [regularity(r['snapshots']) for r in runs]
    for r, g in zip(runs, regs):
        print(f'   seed {r["seed"]}: regularity {g[0]:+.3f} (matched cos {g[2]:+.3f} over {g[1]} pairs, '
              f'unmatched {g[3]:+.3f})')
    m, se = ps([g[0] for g in regs])
    print(f'H16-reg: regularity index {m:+.3f} +- {se:.3f} -> {"SUPPORTED" if m > 2 * se else "NOT SUPPORTED"}')


if __name__ == '__main__':
    main(sys.argv[1])
