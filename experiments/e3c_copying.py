"""
E3c: can agents copy moving words, and do copies survive a chain of copiers?
(see EXPERIMENTS.md, E3c)

Per seed and condition (k targets per word; k = 1 is the held control):
  - 10 original words (random).
  - 4 generations: each generation's copier hears 5 tokens of the previous
    generation's word and imitates it, by (a) the nearest babble item only,
    (b) babble + 30 accept-if-better local-search steps. Chains for (a) and
    (b) run separately from the same originals.
  - Every copier is a fresh agent with its own babble (own metric).
  - A reference listener (own babble metric; 10 memory exemplars of each
    original) identifies 10 fresh tokens of each word at each generation.

Run:  arch -arm64 .venv/bin/python -u -m experiments.e3c_copying --k K [--quick]
"""
import experiments  # noqa: F401

import argparse
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments.lib import seq_agent as A
from experiments.lib.noise import speech_ltas

N_WORDS, GENS, HEARD, SEARCH, REF_EX, REF_TEST = 10, 4, 5, 30, 10, 10
SEEDS = range(5)
RESULTS_DIR = Path('experiments/results/e3c')
M_ID = {'babble': 0, 'search': 1}


def job(args):
    seed, k, method, psd, ear_p, quick, n_babble, n_perc, n_judge = args
    rng = np.random.default_rng([seed, 40, k, M_ID[method]])
    orig = [A.random_word(np.random.default_rng([seed, 41, k, i]), k) for i in range(N_WORDS)]
    ref_words, ref_ear, ref_feats = A.babble(np.random.default_rng([seed, 42, k]), k, psd, ear_p)
    ref_mem = [[ref_ear.feat(ref_ear.raw(A.produce(w, rng, psd), rng), rng, memory=True)
                for _ in range(REF_EX)] for w in orig]

    def identify(words):
        ok = 0
        for i, w in enumerate(words):
            for _ in range(REF_TEST):
                x = ref_ear.feat(ref_ear.raw(A.produce(w, rng, psd), rng))
                ok += int(np.argmin([ref_ear.dist(x, m) for m in ref_mem])) == i
        return ok / (len(words) * REF_TEST)

    gens = [orig]
    acc = [identify(orig)]
    for g in range(GENS):
        b_words, ear, feats = A.babble(np.random.default_rng([seed, 43, k, M_ID[method], g]), k, psd, ear_p,
                                       n=n_babble)
        nxt = []
        for w in gens[-1]:
            heard = [ear.feat(ear.raw(A.produce(w, rng, psd), rng), rng, memory=True) for _ in range(HEARD)]
            nxt.append(A.imitate(heard, rng, psd, ear, b_words, feats,
                                 steps=SEARCH if method == 'search' else 0,
                                 n_percepts=n_perc, n_judge=n_judge, var=k <= 0))
        gens.append(nxt)
        acc.append(identify(nxt))
    paths = [[A.path_length(w) for w in ws] for ws in gens]
    return dict(seed=seed, k=k, method=method, accuracy=acc, path_length=paths,
                lengths=[[len(w) for w in ws] for ws in gens])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--k', type=int, required=True, help='targets per moving word (from E0f-T rule); 0 = variable (E3v)')
    ap.add_argument('--quick', action='store_true')
    ap.add_argument('--percepts', type=int, default=1, help='E3e: self-percepts averaged per babble item')
    ap.add_argument('--judge', type=int, default=1, help='E3e: productions averaged per search judgement')
    ap.add_argument('--babble', type=int, default=None, help='copier babble size (E3d); reference listener keeps 200')
    args = ap.parse_args()
    t0 = time.time()
    psd, ear_p = speech_ltas(), A.load_ear()
    seeds = range(1) if args.quick else SEEDS
    conds = (args.k,) if args.k <= 0 else (args.k, 1)
    if args.k <= 0 and not A.SEG_S:
        raise SystemExit('variable-length words need SEQ_SEG_S set (e.g. 0.15)')
    jobs = [(s, k, m, psd, ear_p, args.quick, args.babble, args.percepts, args.judge) for s in seeds for k in conds for m in ('babble', 'search')]
    with Pool() as p:
        res = p.map(job, jobs, chunksize=1)
    note = '  [QUICK: NOT A RESULT]' if args.quick else ''
    summ = {}
    for k in conds:
        for m in ('babble', 'search'):
            R = [r for r in res if r['k'] == k and r['method'] == m]
            acc = np.array([r['accuracy'] for r in R])                 # seeds x (gens+1)
            rel = acc[:, 1:] / acc[:, :1]
            pl = np.array([[np.median(np.array(r['path_length'][g]) / np.maximum(np.array(r['path_length'][0]), 1e-9))
                            for g in range(1, GENS + 1)] for r in R]) if k != 1 else None
            summ[f'k{k}-{m}'] = dict(acc=acc.tolist(), rel=rel.tolist(),
                                     path_retained=None if pl is None else pl.tolist())
            print(f'k={k} {m:6s}: identification by generation {np.round(acc.mean(0), 2).tolist()}'
                  f'  (relative to gen 0: {np.round(rel.mean(0), 2).tolist()})'
                  + ('' if pl is None else f'  path retained {np.round(pl.mean(0), 2).tolist()}') + note)
    kb, ks = np.array(summ[f'k{args.k}-babble']['rel']), np.array(summ[f'k{args.k}-search']['rel'])
    d = ks[:, 0] - kb[:, 0]
    se = d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else float('nan')
    use_search = bool(d.mean() > 2 * se)
    method = 'search' if use_search else 'babble'
    rel1 = float(np.array(summ[f'k{args.k}-{method}']['rel'])[:, 0].mean())
    h3a = rel1 >= 2 / 3
    pl4 = float(np.array(summ[f'k{args.k}-{method}']['path_retained'])[:, -1].mean()) if args.k != 1 else float('nan')
    h3b = pl4 >= 0.5
    print(f'search - babble at gen 1 (relative id): {d.mean():+.2f} ± {se:.2f} -> E6 imitation: {method}{note}')
    print(f'H3a (gen-1 copies identified at >= 2/3 of gen-0, {method}): {rel1:.2f} -> {"SUPPORTED" if h3a else "FALSIFIED"}{note}')
    print(f'H3b (gen-4 path length retained >= 50%, {method}): {pl4:.2f} -> {"SUPPORTED" if h3b else "FALSIFIED"}{note}')
    h3l = None
    if args.k <= 0:                                     # E3v: is word length copied?
        from scipy.stats import spearmanr
        R = [r for r in res if r['method'] == method]
        rho = [spearmanr(r['lengths'][0], r['lengths'][1])[0] for r in R]
        exact = [np.mean(np.array(r['lengths'][0]) == np.array(r['lengths'][1])) for r in R]
        h3l = bool(np.nanmean(rho) >= 0.5)
        print(f'H3L (gen-1 length rank correlation >= 0.5, {method}): rho {np.nanmean(rho):.2f} '
              f'(per seed {", ".join(f"{x:.2f}" for x in rho)}), exact length {np.mean(exact):.0%} -> '
              f'{"SUPPORTED" if h3l else "FALSIFIED"}{note}')
        for m in ('babble', 'search'):
            L = np.array([r['lengths'] for r in res if r['method'] == m])      # seeds x gens+1 x words
            print(f'  {m}: mean length by generation {np.round(L.mean((0, 2)), 2).tolist()}{note}')
    out = dict(k=args.k, h3l=h3l, runs=[dict(seed=r["seed"], method=r["method"], lengths=r["lengths"]) for r in res], ear=ear_p, babble=args.babble, percepts=args.percepts, judge=args.judge, summary=summ, search_minus_babble=float(d.mean()), se=float(se),
               e6_method=method, h3a=bool(h3a), h3b=bool(h3b), quick=args.quick, elapsed_s=time.time() - t0)
    d_ = RESULTS_DIR / f'{time.strftime("%Y%m%d-%H%M%S")}{"-var" if args.k <= 0 else ""}{f"-b{args.babble}" if args.babble else ""}{f"-p{args.percepts}j{args.judge}" if args.percepts > 1 or args.judge > 1 else ""}{"-quick" if args.quick else ""}'
    d_.mkdir(parents=True, exist_ok=True)
    (d_ / 'results.json').write_text(json.dumps(out, indent=1, default=float))
    print(f'done in {(time.time() - t0) / 60:.1f} min; outputs in {d_}')


if __name__ == '__main__':
    main()
