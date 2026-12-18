"""E15c analysis: registered hypotheses + reported arms (see EXPERIMENTS.md, E15c)."""
import json
import sys

import numpy as np

from experiments.e11_analysis import agreement


def ps(x):
    x = np.array(x, float)
    return x.mean(), x.std(ddof=1) / np.sqrt(len(x))


def main(path):
    R = json.load(open(path))['runs']
    keys = [('all', 1.0), ('success', 1.0), ('success', 0.7), ('pieces', 0.0)]
    A = {}
    for k in keys:
        v = {r['seed']: r for r in R if r['arm'] == k[0] and abs(r['scale'] - k[1]) < 1e-9}
        S = sorted(v)
        ag = agreement({s: v[s]['words'] for s in S}, str(k))
        A[k] = dict(test={s: v[s]['test_success'] for s in S}, used={s: v[s]['progress'][-1]['used'] for s in S},
                    clusters={s: v[s]['progress'][-1]['clusters'] for s in S},
                    share={s: v[s]['progress'][-1]['share'] for s in S}, agree={s: ag[s] for s in S})
        print(k, {m: [round(A[k][m][s], 2) for s in S] for m in ('test', 'used', 'clusters', 'share', 'agree')})
    S = sorted(A[keys[0]]['test'])
    al, s1, s7, pc = (A[k] for k in keys)
    m, se = ps([s1['used'][s] - al['used'][s] for s in S])
    mu = np.mean(list(s1['used'].values()))
    print(f'H15c-inv used success1.0 - all {m:+.2f} +- {se:.2f}; success1.0 mean {mu:.2f} -> '
          f'{"SUPPORTED" if m > 2 * se and mu >= 3 else "NOT SUPPORTED"}')
    m, se = ps(list(s1['share'].values()))
    print(f'H15c-share success1.0 share {m:.3f} +- {se:.3f} -> {"SUPPORTED" if m + 2 * se < 0.6 else "NOT SUPPORTED"}')
    m, se = ps(list(s1['test'].values()))
    print(f'H15c-com success1.0 test {m:.3f} +- {se:.3f} -> {"SUPPORTED" if m - 2 * se > 0.5 else "NOT SUPPORTED"}')
    for nm, a in (('success0.7', s7), ('pieces', pc), ('all', al)):
        print(nm, 'used %.1f clusters %.1f share %.2f agree %.2f test %.3f +- %.3f' % (
            np.mean(list(a['used'].values())), np.mean(list(a['clusters'].values())),
            np.mean(list(a['share'].values())), np.mean(list(a['agree'].values())), *ps(list(a['test'].values()))))
    for nm, a, b, key in (('success0.7 - all, used', s7, al, 'used'), ('success0.7 - all, test', s7, al, 'test'),
                          ('success0.7 - pieces, test', s7, pc, 'test'), ('success0.7 - pieces, agree', s7, pc, 'agree')):
        print(nm, '%+.3f +- %.3f' % ps([a[key][s] - b[key][s] for s in S]))


if __name__ == '__main__':
    main(sys.argv[1])
