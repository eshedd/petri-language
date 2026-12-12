"""
E0i: does adding spectral-change (delta) features make the ear predict a
human's ABX responses better than knowing only his per-category rates?
(see EXPERIMENTS.md, E0i)

Family: E0h ear (warping penalty kappa, sensory noise sigma_s, lapse) plus
delta weight w (w = 0 is the E0h revised ear). Fitted to Ethan's E0g
responses; stratified 5-fold cross-validation (same folds as E0h).
Writes the chosen ear to experiments/results/e0g/chosen_ear.json.

Run:  arch -arm64 .venv/bin/python -u -m experiments.e0i_delta_fit
"""
import experiments  # noqa: F401

import json
import pickle
import time
from itertools import product
from multiprocessing import Pool

import numpy as np

from experiments import e0g_abx as G
from experiments.e0h_ear_fit import _calib, loglik
from experiments.lib import ear_dyn as ED
from experiments.lib.noise import speech_ltas

KAPPAS = [0.0, 0.25, 0.5, 1.0, 2.0, 4.0]
DELTAS = [0.0, 0.5, 1.0, 2.0, 4.0]
SIGMAS = list(np.arange(0.0, 6.01, 0.5))
LAPSES = list(np.arange(0.0, 0.401, 0.05))
FOLDS, DRAWS, MARGIN = 5, 200, 2.0


def _pred(args):
    tr, whs = args
    A, B, X = tr['seqs']
    out = {}
    for s in SIGMAS:
        mu, W = whs[s]
        rng = np.random.default_rng([98, tr['t'], int(s * 10)])
        base = [[np.ascontiguousarray((ED.perceive(z, rng, s) - mu) @ W) for z in (A, B, X)]
                for _ in range(DRAWS)]
        for w in DELTAS:
            draws = [[ED.add_deltas(z, w) for z in d] for d in base]
            for k in KAPPAS:
                ok = sum((ED.dtw(px, pa, k) < ED.dtw(px, pb, k)) == tr['x_is_a'] for pa, pb, px in draws)
                out[(k, w, s)] = ok / DRAWS
    return tr['t'], out


def fit(y, P, deltas):
    best = None
    for k, w, s, l in product(KAPPAS, deltas, SIGMAS, LAPSES):
        ll = loglik(y, P[(k, w, s)], l)
        if best is None or ll > best[0]:
            best = (ll, k, w, s, l)
    return best


def main():
    t0 = time.time()
    S = pickle.load(open(G.DIR / 'stimuli' / 'trials.pkl', 'rb'))
    resp = {r['id']: r for r in map(json.loads, (G.DIR / 'responses.jsonl').open()) if r['kind'] == 'test'}
    test = [c for c in S['test'] if c['id'] in resp]
    y = np.array([resp[c['id']]['correct'] for c in test])
    cats = np.array([c['cat'] for c in test])
    psd = speech_ltas()
    with Pool() as p:
        cal = dict(p.map(_calib, [(i, psd) for i in range(60)]))
        whs = {}
        for s in SIGMAS:
            r = np.random.default_rng(96)
            toks = [ED.perceive(z, r, s) for i in cal for z in cal[i]]
            whs[s] = ED.whitener(toks, [i for i in cal for _ in cal[i]])
        preds = dict(p.map(_pred, [(c, whs) for c in test], chunksize=1))
    print(f'predictions on the grid done ({time.time() - t0:.0f}s)', flush=True)
    P = {key: np.array([preds[c['t']][key] for c in test]) for key in product(KAPPAS, DELTAS, SIGMAS)}

    rng = np.random.default_rng(97)                 # same folds as E0h
    fold = np.zeros(len(test), int)
    for cat in G.CATS:
        idx = [i for i, c in enumerate(test) if c['cat'] == cat]
        fold[rng.permutation(idx)] = np.arange(len(idx)) % FOLDS

    res = {}
    for name, ds in (('delta ear', DELTAS), ('E0h revised (w = 0)', [0.0])):
        held = 0.0
        for f in range(FOLDS):
            tr, te = fold != f, fold == f
            _, k, w, s, l = fit(y[tr], {key: v[tr] for key, v in P.items()}, ds)
            held += loglik(y[te], P[(k, w, s)][te], l)
        full = fit(y, P, ds)
        res[name] = dict(heldout_loglik=held, kappa=full[1], delta_w=full[2], sigma_s=full[3],
                         lapse=full[4], full_loglik=full[0])
        print(f'{name:20s} held-out {held:8.2f}   full fit: kappa {full[1]:g}, w {full[2]:g}, '
              f'sigma_s {full[3]:g} dB, lapse {full[4]:.2f}', flush=True)
    const = sum(loglik(y[fold == f], np.full((fold == f).sum(), y[fold != f].mean()), 0)
                for f in range(FOLDS))
    percat = 0.0
    for f in range(FOLDS):
        tr, te = fold != f, fold == f
        q = np.array([y[tr & (cats == c)].mean() for c in cats[te]])
        percat += loglik(y[te], q, 0)
    print(f'baselines: constant rate {const:.2f}; per-category rates {percat:.2f}')
    passed = bool(res['delta ear']['heldout_loglik'] > percat + MARGIN)
    print(f'E0i (delta ear beats per-category baseline by > {MARGIN:g}): {"PASSED" if passed else "FAILED"}')
    # registered rule: chosen ear = delta ear if passed, else the better held-out of the two ears
    pick = 'delta ear' if passed else max(res, key=lambda n: res[n]['heldout_loglik'])
    chosen = dict(name=pick, validated=passed, **{k: res[pick][k] for k in ('kappa', 'delta_w', 'sigma_s')})
    print(f'chosen ear: {chosen}')
    out = dict(models=res, baselines=dict(constant=const, per_category=percat), passed=passed,
               chosen=chosen, elapsed_s=time.time() - t0)
    (G.DIR / 'e0i_fit.json').write_text(json.dumps(out, indent=1, default=float))
    (G.DIR / 'chosen_ear.json').write_text(json.dumps(chosen, indent=1, default=float))
    print(f'done ({(time.time() - t0) / 60:.1f} min)')


if __name__ == '__main__':
    main()
