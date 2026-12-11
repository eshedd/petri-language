"""
E4 exploratory: how common are competing variants and replacements?

From a saved E4 run (no new simulation). For every run, object and generation,
agents' words (F1/F2 bark; misreads excluded) are grouped into variants by
single-linkage clustering at THRESH bark. Variants are followed across
generations by matching centroids (nearest, within THRESH).

  polymorphism   share of object-generations with >= 2 variants
  majority flip  the majority variant at generation g+1 is not the
                 continuation of the majority variant at g
  replacement    the generation-0 majority variant has no continuation
                 holding a majority at generation 6
  gradual drift  per-generation step of the majority variant's centroid
                 when it does not flip (the part of drift that is not
                 replacement)

Sensitivity: thresholds 1.0, 1.5 (main), 2.0 bark.

Run:  arch -arm64 .venv/bin/python -u -m experiments.e4_variants [RESULTS_JSON]
"""
import json
import sys
from pathlib import Path

import numpy as np

THRESHOLDS = (1.0, 1.5, 2.0)


def clusters(pts, th):
    n = len(pts)
    lab = list(range(n))

    def find(i):
        while lab[i] != i:
            lab[i] = lab[lab[i]]
            i = lab[i]
        return i
    for i in range(n):
        for j in range(i + 1, n):
            if np.hypot(*(pts[i] - pts[j])) <= th:
                lab[find(i)] = find(j)
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    out = [dict(c=pts[g].mean(0), n=len(g)) for g in groups.values()]
    return sorted(out, key=lambda v: -v['n'])


def analyse_run(r, th):
    poly, flips, steps, repl, objs = 0, 0, [], 0, 0
    trans = 0
    for o in range(len(r['generations'][0]['pop'])):
        V = []
        for g in r['generations']:
            pts = np.array([[w[o]['f1'], w[o]['f2']] for w in g['words']
                            if w[o] is not None and w[o]['f1'] is not None
                            and np.isfinite(w[o]['f1'])])
            V.append(clusters(pts, th) if len(pts) else [])
        if not all(V):
            continue
        objs += 1
        poly += sum(len(v) >= 2 for v in V)
        # follow the gen-0 majority lineage; count flips of the majority
        lineage = V[0][0]['c']
        alive = True
        for a, b in zip(V[:-1], V[1:]):
            trans += 1
            maj_a, maj_b = a[0]['c'], b[0]['c']
            d = np.hypot(*(maj_b - maj_a))
            if d <= th:
                steps.append(d)
            else:
                flips += 1
            if alive:      # continuation of the gen-0 majority variant
                cont = min(b, key=lambda v: np.hypot(*(v['c'] - lineage)))
                if np.hypot(*(cont['c'] - lineage)) <= th:
                    lineage = cont['c']
                else:
                    alive = False
        if not (alive and np.hypot(*(V[-1][0]['c'] - lineage)) <= 1e-9):
            repl += 1
    gens = len(r['generations'])
    return dict(objects=objs, polymorphism=poly / (objs * gens) if objs else np.nan,
                flips=flips, transitions=trans, replacements=repl, steps=steps)


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else max(
        Path('experiments/results/e4').glob('*-registered/results.json'))
    runs = sorted(json.load(open(path))['runs'], key=lambda r: r['seed'])
    conds = ['bottleneck', 'full', 'none']
    summary = {}
    for th in THRESHOLDS:
        print(f'\nvariants = single-linkage clusters at {th} bark' + ('  (main)' if th == 1.5 else ''))
        print(f'{"condition":11s} | object-generations with ≥2 variants | majority flips per object-generation step '
              f'| gen-0 majority replaced by gen 6 | gradual drift of majority (median step)')
        for c in conds:
            rs = [analyse_run(r, th) for r in runs if r['cond'] == c]
            objs = sum(x['objects'] for x in rs)
            poly = np.mean([x['polymorphism'] for x in rs])
            fl = sum(x['flips'] for x in rs) / sum(x['transitions'] for x in rs)
            rp = sum(x['replacements'] for x in rs)
            st = np.median([s for x in rs for s in x['steps']])
            per_seed = [x['replacements'] for x in rs]
            summary[f'{th}-{c}'] = dict(polymorphism=poly, flip_rate=fl, replaced=rp, objects=objs,
                                        replaced_per_seed=per_seed, gradual_step=float(st))
            print(f'{c:11s} | {poly:34.0%} | {fl:39.1%} | {rp:2d} of {objs} ({rp / objs:.0%}; per seed {per_seed}) '
                  f'| {st:.2f} bark')
    out = path.parent / 'variants.json'
    out.write_text(json.dumps(summary, indent=1, default=float))
    print(f'\nsaved {out}')


if __name__ == '__main__':
    main()
