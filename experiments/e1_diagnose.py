"""
E1 diagnosis (exploratory): why do agents fail to agree on words?

For each run of a saved E1 results file, every agent's final word for every
object is rendered TOKENS times through the E1 channel (+5 dB SSN, A4 ear).
A reference listener (pooled within-word covariance of those tokens, shrunk
toward internal noise as in E1-A1) gives d' between words.

  Distances are cross-validated (split-half), so token noise does not
  inflate them (an earlier version reported a ~2.5 d' noise floor).

  disagreement: d' between different agents' words for the SAME object
  crowding:     d' between one agent's words for DIFFERENT objects
  random:       d' between random repertoire-like articulations (reference)

Run:  arch -arm64 .venv/bin/python -u -m experiments.e1_diagnose RESULTS_JSON
"""
import experiments  # noqa: F401  (pins BLAS threads)

import argparse
import json
from multiprocessing import Pool

import numpy as np
from scipy.stats import spearmanr

import experiments.e1_naming_game as E
from experiments.lib.noise import speech_ltas
from experiments.lib.synth import Articulation

N_RANDOM = 40   # random reference sounds (also define the centre)
TOKENS = 20     # split into two independent halves (cross-validated d')
PRIOR = 32


def words_percepts(job):
    words, psd, seed = job
    rng = np.random.default_rng([seed, 5])
    ch = E.Channel(psd)
    out = {}
    for key, art in words.items():
        out[key] = np.array([ch.hear(ch.produce(art, rng), rng) for _ in range(TOKENS)])
    return out


def reference_metric(P):
    X = np.concatenate([p - p.mean(0) for p in P.values()])
    F = X.shape[1]
    prior = np.diag([E.SIGMA_DB ** 2] * (F - 1) + [E.SIGMA_ST ** 2])
    dof = sum(len(p) - 1 for p in P.values())
    cov = (X.T @ X + PRIOR * prior) / (dof + PRIOR)
    vals, vecs = np.linalg.eigh(cov)
    return vecs @ np.diag(1 / np.sqrt(vals)) @ vecs.T


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('results')
    ap.add_argument('--conditions', default='H1,H1b')
    ap.add_argument('--p', type=float, default=0.2, help='p_reinvent of the runs to use')
    args = ap.parse_args()
    data = json.load(open(args.results))
    psd = speech_ltas()
    conds = args.conditions.split(',')

    jobs, meta = [], []
    for r in data['runs']:
        if r['control'] or r['cond'] not in conds or r['p_reinvent'] != args.p:
            continue
        words = {(a, o): Articulation(**w) for a, ws in enumerate(r['words'])
                 for o, w in enumerate(ws) if w is not None}
        rng = np.random.default_rng([r['seed'], 6])
        for i in range(N_RANDOM):    # random reference articulations
            words[('rand', i)] = E.voiced(Articulation.random(rng))
        jobs.append((words, psd, r['seed']))
        meta.append(r)
    with Pool() as pool:
        percepts = pool.map(words_percepts, jobs)

    for cond in conds:
        dis, crowd, rand, succ_obj, min_other, dis_obj = [], [], [], [], [], []
        cen_word, cen_rand = [], []
        for r, P in zip(meta, percepts):
            if r['cond'] != cond:
                continue
            W = reference_metric(P)
            h = TOKENS // 2
            m1 = {k: v[:h].mean(0) @ W for k, v in P.items()}
            m2 = {k: v[h:].mean(0) @ W for k, v in P.items()}

            def d(a, b):
                '''Cross-validated d': (Δ half 1)·(Δ half 2) is unbiased for
                the squared distance between word means (single-token d').'''
                x = float((m1[a] - m1[b]) @ (m2[a] - m2[b]))
                return float(np.sign(x) * np.sqrt(abs(x)))
            mu = m1
            agents = sorted({k[0] for k in mu if k[0] != 'rand'})
            objs = sorted({k[1] for k in mu if k[0] != 'rand'})
            R = [k for k in mu if k[0] == 'rand']
            rand += [d(a, b) for i, a in enumerate(R) for b in R[i + 1:]]
            for o in objs:
                ks = [(a, o) for a in agents if (a, o) in mu]
                dd = [d(a, b) for i, a in enumerate(ks) for b in ks[i + 1:]]
                dis += dd
                others = [d((a, o), (a, o2)) for a in agents for o2 in objs
                          if o2 != o and (a, o) in mu and (a, o2) in mu]
                succ_obj.append(r['per_object'][o])
                min_other.append(min(others) if others else np.nan)
                dis_obj.append(np.mean(dd) if dd else 0.0)
            for a in agents:
                ks = [(a, o) for o in objs if (a, o) in mu]
                crowd += [d(x, y) for i, x in enumerate(ks) for y in ks[i + 1:]]
            # centrality: cross-validated distance to the centre of random sounds,
            # centre estimated from the OTHER random sounds (leave-one-out for refs)
            c1 = {k: np.mean([m1[r] for r in R if r != k], 0) for k in R + [None]}
            c2 = {k: np.mean([m2[r] for r in R if r != k], 0) for k in R + [None]}

            def dc(k, ref=None):
                x = float((m1[k] - c1[ref]) @ (m2[k] - c2[ref]))
                return float(np.sign(x) * np.sqrt(abs(x)))
            cen_word += [dc(k) for k in mu if k[0] != 'rand']
            cen_rand += [dc(k, k) for k in R]
        q = lambda v: f'median {np.median(v):4.1f}  (25–75%: {np.percentile(v, 25):.1f}–{np.percentile(v, 75):.1f})'
        print(f'\n{cond}: d\' between words under the reference listener')
        print(f'  disagreement (same object, different agents): {q(dis)}')
        print(f'  crowding (same agent, different objects):     {q(crowd)}')
        print(f'  random articulations (reference):             {q(rand)}')
        print(f'  same-object pairs with d\' < 2 (agents agree; good):      {np.mean(np.array(dis) < 2):.0%}')
        print(f'  different-object pairs with d\' < 2 (confusable; bad):    {np.mean(np.array(crowd) < 2):.0%}')
        print(f'  distance to centre of sound space: words {q(cen_word)}')
        print(f'                                     random {q(cen_rand)}')
        s = np.array(succ_obj)
        r1 = spearmanr(min_other, s, nan_policy='omit').correlation
        r2 = spearmanr(dis_obj, s).correlation
        print(f'  per-object test success vs nearest other word: rho = {r1:+.2f}')
        print(f'  per-object test success vs disagreement:       rho = {r2:+.2f}')


if __name__ == '__main__':
    main()
