"""E16a post hoc control: regularity index between agents of DIFFERENT populations (never interacted).
If drift is shared because of communication, this should be ~0; if because of geometry, it stays positive."""
import json
import sys

import numpy as np

from experiments.e16_analysis import cos, ps


def cross(snA, snB):
    same, other = [], []
    for (a1, a2), (b1, b2) in zip(zip(snA, snA[1:]), zip(snB, snB[1:])):
        A1 = {a['uid']: np.array(a['motor']) for a in a1['agents']}
        A2 = {a['uid']: np.array(a['motor']) for a in a2['agents']}
        B1 = {a['uid']: np.array(a['motor']) for a in b1['agents']}
        B2 = {a['uid']: np.array(a['motor']) for a in b2['agents']}
        for ua in [u for u in A1 if u in A2]:
            for ub in [u for u in B1 if u in B2]:
                da_all, db_all = A2[ua] - A1[ua], B2[ub] - B1[ub]
                for k in range(len(A1[ua])):
                    if not np.any(da_all[k]):
                        continue
                    m = int(np.argmin(((B1[ub] - A1[ua][k]) ** 2).sum(1)))
                    for j in range(len(B1[ub])):
                        if np.any(db_all[j]):
                            (same if j == m else other).append(cos(da_all[k], db_all[j]))
    return float(np.mean(same)) - float(np.mean(other)), len(same)


runs = sorted(json.load(open(sys.argv[1]))['runs'], key=lambda r: r['seed'])
vals = []
for i in range(len(runs)):
    for j in range(i + 1, len(runs)):
        v, n = cross(runs[i]['snapshots'], runs[j]['snapshots'])
        vals.append(v)
        print(f'seeds {runs[i]["seed"]} x {runs[j]["seed"]}: cross-population regularity {v:+.3f} ({n} matched pairs)')
m, se = ps(vals)
print(f'cross-population mean {m:+.3f} +- {se:.3f} (pairs of populations; within-population was +0.266 +- 0.014)')
