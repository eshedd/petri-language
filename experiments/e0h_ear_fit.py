"""
E0h: fit the revised ear's warping penalty (kappa) and sensory noise (sigma_s)
to Ethan's E0g ABX responses; validate by stratified 5-fold cross-validation
against the two earlier ears, which are members of the same family:
kappa = 0 is the E0e-A1 ear, kappa = 1 ranks alignments exactly as the
original E0e ear. Every model also gets a lapse rate (guessing on a fraction
of trials), fitted the same way.

Run:  arch -arm64 .venv/bin/python -u -m experiments.e0h_ear_fit
"""
import experiments  # noqa: F401

import json
import pickle
import time
from itertools import product
from multiprocessing import Pool

import numpy as np

from experiments import e0g_abx as G
from experiments.lib import ear_dyn as ED
from experiments.lib.noise import speech_ltas

KAPPAS = [0.0, 0.25, 0.5, 1.0, 2.0, 4.0]
SIGMAS = list(np.arange(0.0, 8.01, 0.5))
LAPSES = list(np.arange(0.0, 0.401, 0.05))
FOLDS, DRAWS = 5, 200
MODELS = {'revised': KAPPAS, 'A1 (kappa 0)': [0.0], 'v1 (kappa 1)': [1.0]}
ADOPT_MARGIN = 2.0


def _calib(args):
    return G._calib(args)


def _pred(args):
    tr, whs = args
    A, B, X = tr['seqs']
    out = {}
    for s in SIGMAS:
        mu, W = whs[s]
        rng = np.random.default_rng([95, tr['t'], int(s * 10)])
        draws = [[np.ascontiguousarray((ED.perceive(z, rng, s) - mu) @ W) for z in (A, B, X)]
                 for _ in range(DRAWS)]                 # common random numbers across kappa
        for k in KAPPAS:
            ok = sum((ED.dtw(px, pa, k) < ED.dtw(px, pb, k)) == tr['x_is_a'] for pa, pb, px in draws)
            out[(k, s)] = ok / DRAWS
    return tr['t'], out


def loglik(y, p, lapse):
    q = np.clip((1 - lapse) * p + lapse / 2, 1e-3, 1 - 1e-3)
    return float(np.sum(np.where(y, np.log(q), np.log(1 - q))))


def fit(y, P, kappas):
    best = None
    for k, s, l in product(kappas, SIGMAS, LAPSES):
        ll = loglik(y, P[(k, s)], l)
        if best is None or ll > best[0]:
            best = (ll, k, s, l)
    return best


def main():
    t0 = time.time()
    S = pickle.load(open(G.DIR / 'stimuli' / 'trials.pkl', 'rb'))
    resp = {r['id']: r for r in map(json.loads, (G.DIR / 'responses.jsonl').open()) if r['kind'] == 'test'}
    test = [c for c in S['test'] if c['id'] in resp]
    y = np.array([resp[c['id']]['correct'] for c in test])
    psd = speech_ltas()
    with Pool() as p:
        cal = dict(p.map(_calib, [(i, psd) for i in range(60)]))
        whs = {}
        for s in SIGMAS:
            r = np.random.default_rng(96)
            toks = [ED.perceive(z, r, s) for i in cal for z in cal[i]]
            whs[s] = ED.whitener(toks, [i for i in cal for _ in cal[i]])
        preds = dict(p.map(_pred, [(c, whs) for c in test], chunksize=2))
    print(f'predictions on the grid done ({time.time() - t0:.0f}s)')
    P = {key: np.array([preds[c['t']][key] for c in test]) for key in product(KAPPAS, SIGMAS)}

    # stratified folds, fixed seed
    rng = np.random.default_rng(97)
    fold = np.zeros(len(test), int)
    for cat in G.CATS:
        idx = [i for i, c in enumerate(test) if c['cat'] == cat]
        fold[rng.permutation(idx)] = np.arange(len(idx)) % FOLDS
    cv = {}
    for name, ks in MODELS.items():
        held = 0.0
        for f in range(FOLDS):
            tr, te = fold != f, fold == f
            _, k, s, l = fit(y[tr], {key: v[tr] for key, v in P.items()}, ks)
            held += loglik(y[te], P[(k, s)][te], l)
        full = fit(y, P, ks)
        cv[name] = dict(heldout_loglik=held, full_fit=dict(loglik=full[0], kappa=full[1],
                                                           sigma_s=full[2], lapse=full[3]))
        print(f'{name:14s} held-out logLik {held:8.2f}   full fit: kappa {full[1]:g}, '
              f'sigma_s {full[2]:g} dB, lapse {full[3]:.2f}, logLik {full[0]:.2f}')
    r = cv['revised']['heldout_loglik']
    margin = min(r - cv['A1 (kappa 0)']['heldout_loglik'], r - cv['v1 (kappa 1)']['heldout_loglik'])
    adopt = bool(margin > ADOPT_MARGIN)
    print(f'V1 (revised beats both by > {ADOPT_MARGIN:g} held-out logLik): margin {margin:+.2f} -> '
          f'{"ADOPT" if adopt else "NOT ADOPTED"}')
    ff = cv['revised']['full_fit']
    print('per category at the revised full fit (human vs ear, lapse included):')
    p_fit = (1 - ff['lapse']) * P[(ff['kappa'], ff['sigma_s'])] + ff['lapse'] / 2
    per_cat = {}
    for cat in G.CATS:
        m = np.array([c['cat'] == cat for c in test])
        per_cat[cat] = dict(human=float(y[m].mean()), ear=float(p_fit[m].mean()))
        print(f'  {cat:24s} human {y[m].mean():.0%}   ear {p_fit[m].mean():.0%}')
    out = dict(cv=cv, margin=margin, adopt=adopt, per_category=per_cat, kappas=KAPPAS,
               sigmas=SIGMAS, lapses=LAPSES, elapsed_s=time.time() - t0)
    (G.DIR / 'e0h_fit.json').write_text(json.dumps(out, indent=1, default=float))
    print(f'written {G.DIR / "e0h_fit.json"} ({(time.time() - t0) / 60:.1f} min)')


if __name__ == '__main__':
    main()
