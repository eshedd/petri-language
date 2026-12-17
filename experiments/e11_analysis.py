"""
E11 analysis (registered hypotheses; see EXPERIMENTS.md, E11).

H11-com    test success, pieces (K=8) - whole (E7u), seeds 0-4 by index:
           mean - 2 SE > -0.05 (no worse by more than 5 points).
H11-agree  D1b transcription agreement between agents' versions of each
           object's word (one render per agent word), pieces K=8 - whole,
           by seed index: > 2 SE.
H11-parts  E9s copy test with a pieces copier (K=8): copy-1 structured
           TopSim / source >= 0.5 (mean over seeds), with the E9c control:
           holistic copy-1 - source < 0.10 and structured > holistic at copy 1.
Reported: the same for K=4 and 16; categories used; word length; the
inventory's share of mouth shapes inside a human vowel ellipse.

Run:  SEQ_SEG_S=0.15 python -u -m experiments.e11_analysis <game dir(s) ...> --parts <parts dir>
"""
import experiments  # noqa: F401

import argparse
import json
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments import d1b_stability as B

E7U = Path('experiments/results/e7/20261213-080918-uniform/results.json')


def _tr(a):
    return B.transcribe((a[1], a[0]))


def agreement(runs_words, tag):
    '''runs_words: {seed: words[agent][object]} -> {seed: mean over objects of pairwise agreement}.'''
    items = [((tag, s, a, o), w) for s, W in runs_words.items() for a, ag in enumerate(W)
             for o, w in enumerate(ag) if w]
    with Pool(8) as p:
        T = p.map(_tr, [([sum(map(ord, k[0])), k[1], k[2], k[3]], u) for k, u in items], chunksize=8)
    T = {k: t for (k, _), t in zip(items, T)}
    out = {}
    for s, W in runs_words.items():
        per = []
        for o in range(len(W[0])):
            ts = [T[(tag, s, a, o)] for a in range(len(W)) if (tag, s, a, o) in T]
            if len(ts) > 1:
                per.append(np.mean([B.agree(x, y) for x, y in combinations(ts, 2)]))
        out[s] = float(np.mean(per))
    return out


def paired(x):
    x = np.asarray(x, float)
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('games', nargs='*')
    ap.add_argument('--parts', default=None)
    a = ap.parse_args()
    out = {}
    games = [r for d in a.games for r in json.loads((Path(d) / 'results.json').read_text())['runs']]
    whole = {r['seed']: r for r in json.loads(E7U.read_text())['runs'] if r['lam'] == 0.0}
    if games:
        Ks = sorted({r['K'] for r in games})
        for K in Ks:
            rs = {r['seed']: r for r in games if r['K'] == K}
            print(f'K={K}: seeds {len(rs)}  test {np.mean([r["test_success"] for r in rs.values()]):.1%}  '
                  f'communicable {np.mean([r["n_communicable"] for r in rs.values()]):.1f}/20  length '
                  f'{np.mean([r["mean_length"] for r in rs.values()]):.2f}  categories used '
                  f'{np.mean([np.mean(r["categories_used"]) for r in rs.values()]):.1f}')
        print(f'whole (E7u): seeds {len(whole)}  test {np.mean([r["test_success"] for r in whole.values()]):.1%}  '
              f'communicable {np.mean([r["n_communicable"] for r in whole.values()]):.1f}/20  length '
              f'{np.mean([r["mean_length"] for r in whole.values()]):.2f}')
        agw = agreement({s: r['words'] for s, r in whole.items()}, 'whole')
        print(f'agreement whole {np.mean(list(agw.values())):.3f}')
        for K in Ks:
            rs = {r['seed']: r for r in games if r['K'] == K}
            agp = agreement({s: r['words'] for s, r in rs.items()}, f'K{K}')
            common = sorted(set(agp) & set(agw))
            print(f'agreement K={K} {np.mean(list(agp.values())):.3f} (all seeds)')
            if K == 8 and common:
                m, se = paired([rs[s]['test_success'] - whole[s]['test_success'] for s in common])
                out['H11-com'] = dict(diff=m, se=se, supported=bool(m - 2 * se > -0.05))
                print(f'H11-com test success, pieces - whole, mean - 2 SE > -5 points: {m:+.3f} ± {se:.3f} -> '
                      f'{"SUPPORTED" if out["H11-com"]["supported"] else "NOT SUPPORTED"}')
                m, se = paired([agp[s] - agw[s] for s in common])
                out['H11-agree'] = dict(diff=m, se=se, supported=bool(m > 2 * se))
                print(f'H11-agree transcription agreement, pieces - whole > 2 SE: {m:+.3f} ± {se:.3f} -> '
                      f'{"SUPPORTED" if out["H11-agree"]["supported"] else "NOT SUPPORTED"}')
    if a.parts:
        pr = json.loads((Path(a.parts) / 'results.json').read_text())['runs']
        for K in sorted({r['K'] for r in pr}):
            by = {(r['cond'], r['seed']): r for r in pr if r['K'] == K}
            seeds = sorted({s for _, s in by})
            ts = lambda c, g: np.array([np.mean(by[(c, s)]['gens'][g]['topsim']) for s in seeds])   # noqa: E731
            kept = ts('structured', 1).mean() / ts('structured', 0).mean()
            ctrl = bool(ts('holistic', 1).mean() - ts('holistic', 0).mean() < 0.10
                        and ts('structured', 1).mean() > ts('holistic', 1).mean())
            print(f'parts K={K}: structured TopSim by gen ' + ' '.join(f'{ts("structured", g).mean():+.3f}' for g in range(4))
                  + '  holistic ' + ' '.join(f'{ts("holistic", g).mean():+.3f}' for g in range(4))
                  + f'  kept at copy 1 {kept:.2f}, copy 3 {ts("structured", 3).mean() / ts("structured", 0).mean():.2f}'
                  + f'  control {"PASSED" if ctrl else "FAILED"}')
            if K == 8:
                out['H11-parts'] = dict(kept=float(kept), control=ctrl, supported=bool(kept >= 0.5 and ctrl))
                print(f'H11-parts copy 1 keeps >= half (babble 0.25, best E9c 0.31), control passed: '
                      f'{"SUPPORTED" if out["H11-parts"]["supported"] else "NOT SUPPORTED"}')
    Path('experiments/results/e11').mkdir(parents=True, exist_ok=True)
    Path('experiments/results/e11/analysis.json').write_text(json.dumps(out))


if __name__ == '__main__':
    main()
