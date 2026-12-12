"""
E0f: How many moving words can the channel carry? (see EXPERIMENTS.md, E0f)

E0 v3 / H0c'' protocol with the E0e time-aware ear, for words of 1 (held),
2 or 3 articulatory targets, all 450 ms long (42 control blocks). One job =
one seed x one condition; both SNRs (clean, +5 dB SSN) are evaluated in it.

Run:  arch -arm64 .venv/bin/python -u -m experiments.e0f_moving_capacity [--quick]
"""
import experiments  # noqa: F401  (pins BLAS threads)

import argparse
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import experiments.e1_naming_game as E
from experiments.lib import ear_dyn as ED
from experiments.lib.ear import EAR_SR, to_ear_rate
from experiments.lib.noise import add_noise, speech_ltas
from experiments.lib.synth import SAMPLE_RATE, Articulation, render_sequence

SIGMA_FRAME = 8.03            # E0e (original ear); E0e-A1 value passed via --sigma-frame
JITTER = 0.039                # E0b under A2
WORD = 0.45
CONDITIONS = (1, 2, 3)          # targets per word; 1 = held
POOL, L, TEST, SEEDS, K_MAX = 150, 40, 6, 10, 60
SEP_TOKENS = 5
THRESHOLD = 0.90
SNRS = [None, 5]
TIMING_CV = 0.0                # E0f-T: per-segment duration jitter (lognormal CV)
RESULTS_DIR = Path('experiments/results/e0f')


def item(rng, n):
    return [E.voiced(Articulation.random(rng)) for _ in range(n)]


def _pad(tokens):
    '''tokens[p][r]: (T_pr, F) -> zero-padded (P, R, Tmax, F) and lengths (P, R).'''
    P, R = len(tokens), len(tokens[0])
    lens = np.array([[len(t) for t in row] for row in tokens])
    A = np.zeros((P, R, lens.max(), tokens[0][0].shape[1]))
    for p in range(P):
        for r in range(R):
            A[p, r, :lens[p, r]] = tokens[p][r]
    return A, lens


def evaluate(cal, cl, test, tl, rng, k_max, kappa=0.0, delta_w=0.0):
    '''cal (P, L, T, F), test (P, R, T, F) zero-padded noisy percepts with
    lengths cl (P, L), tl (P, R).'''
    P = cal.shape[0]
    lab = np.repeat(np.arange(P), cal.shape[1])
    mu, W = ED.whitener([cal[p, r, :cl[p, r]] for p in range(P) for r in range(cal.shape[1])], lab)
    cal = np.ascontiguousarray((cal - mu) @ W)
    test = np.ascontiguousarray((test - mu) @ W)
    if delta_w:                          # E0i: deltas per token on its true length
        def aug(A, ln):
            out = np.zeros(A.shape[:-1] + (2 * A.shape[-1],))
            for idx in np.ndindex(*A.shape[:2]):
                out[idx][:ln[idx]] = ED.add_deltas(A[idx][:ln[idx]], delta_w)
            return out
        cal, test = aug(cal, cl), aug(test, tl)
    F = cal.shape[-1]
    # separability from SEP_TOKENS calibration tokens per item
    S = cal[:, :SEP_TOKENS].reshape(-1, cal.shape[2], F)
    sl = cl[:, :SEP_TOKENS].reshape(-1)
    D = ED.dtw_matrix_len(S, sl, S, sl, kappa).reshape(P, SEP_TOKENS, P, SEP_TOKENS)
    between = D.mean(axis=(1, 3))
    iu = np.triu_indices(SEP_TOKENS, 1)
    spread = np.array([D[p, :, p, :][iu].mean() for p in range(P)])
    sep = between / (spread[:, None] + spread[None] + 1e-12)
    np.fill_diagonal(sep, -np.inf)
    i, j = np.unravel_index(np.argmax(sep), sep.shape)
    order = [int(i), int(j)]
    min_sep = np.minimum(sep[i], sep[j])
    min_sep[order] = -np.inf
    while len(order) < min(k_max, P):
        nxt = int(np.argmax(min_sep))
        order.append(nxt)
        min_sep = np.minimum(min_sep, sep[nxt])
        min_sep[order] = -np.inf
    sel = np.array(order)
    Xt = test[sel].reshape(-1, test.shape[2], F)
    Xc = cal[sel].reshape(-1, cal.shape[2], F)
    Dt = ED.dtw_matrix_len(Xt, tl[sel].reshape(-1), Xc, cl[sel].reshape(-1), kappa).reshape(len(sel) * test.shape[1], len(sel), cal.shape[1])
    score = np.sort(Dt, axis=2)[:, :, :ED.K_NEAREST].mean(2)      # (tokens, items)
    y_all = np.repeat(np.arange(len(sel)), test.shape[1])
    acc, control = {}, {}
    for k in range(2, len(sel) + 1):
        m = y_all < k
        pred = np.argmin(score[m][:, :k], axis=1)
        y = y_all[m]
        acc[k] = float(np.mean(pred == y))
        control[k] = float(np.mean(pred == rng.permutation(y)))
    passing = [k for k, a in acc.items() if a >= THRESHOLD]
    return dict(k_star=max(passing) if passing else 1, accuracy=acc, control=control)


def job(args):
    seed, n, psd, pool, k_max, snrs, timing_cv, sigma, sigma_m, kappa, delta_w = args
    sigma_cal = float(np.hypot(sigma, sigma_m))      # E0h: stored exemplars carry memory noise
    rng = np.random.default_rng([seed, 31, n])
    items = [item(rng, n) for _ in range(pool)]
    seqs = {snr: [] for snr in snrs}
    for p, arts in enumerate(items):
        row = {snr: [] for snr in snrs}
        for r in range(L + TEST):
            trng = np.random.default_rng([seed, 32, n, p, r])
            produced = [E.voiced(a.jittered(trng, scale=JITTER)) for a in arts]
            if timing_cv > 0:
                sd = np.sqrt(np.log(1 + timing_cv ** 2))
                segs = WORD / n * np.exp(trng.normal(-sd ** 2 / 2, sd, n))
            else:
                segs = WORD / n
            audio = to_ear_rate(render_sequence(produced, segment=segs,
                                                seed=int(trng.integers(2**31))),
                                SAMPLE_RATE, EAR_SR)
            for snr in snrs:
                x = audio if snr is None else add_noise(audio, snr, trng, psd=psd)
                row[snr].append(ED.perceive(ED.sequence(x, EAR_SR), trng, sigma_cal if r < L else sigma))
        for snr in snrs:
            seqs[snr].append(row[snr])
    out = {}
    for snr in snrs:
        A, lens = _pad(seqs[snr])                              # (P, L+TEST, Tmax, F)
        erng = np.random.default_rng([seed, 33, n, 0 if snr is None else snr + 50])
        out['clean' if snr is None else f'{snr:+d} dB'] = evaluate(A[:, :L], lens[:, :L], A[:, L:], lens[:, L:], erng, k_max, kappa, delta_w)
    return seed, n, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--quick', action='store_true', help='timing/smoke test, not a result')
    ap.add_argument('--timing-cv', type=float, default=TIMING_CV,
                    help='E0f-T: per-segment duration CV (0 = E0f)')
    ap.add_argument('--sigma-frame', type=float, default=SIGMA_FRAME,
                    help='ear internal noise (dB per frame); E0e-A1 value for re-runs')
    ap.add_argument('--sigma-m', type=float, default=0.0, help='E0h memory noise on stored exemplars (dB)')
    ap.add_argument('--delta-w', type=float, default=0.0, help='E0i delta-feature weight')
    ap.add_argument('--kappa', type=float, default=0.0, help='E0h warping penalty (0 = E0e-A1 ear)')
    ap.add_argument('--tag', default='', help='suffix for the results folder')
    ap.add_argument('--noisy-only', action='store_true', help='E0f-T: +5 dB only')
    args = ap.parse_args()
    t0 = time.time()
    seeds = 2 if args.quick else SEEDS
    pool = 40 if args.quick else POOL
    k_max = 20 if args.quick else K_MAX
    psd = speech_ltas()
    snrs = [5] if args.noisy_only else SNRS
    jobs = [(s, n, psd, pool, k_max, snrs, args.timing_cv, args.sigma_frame, args.sigma_m, args.kappa, args.delta_w) for s in range(seeds) for n in CONDITIONS]
    jobs.sort(key=lambda j: -j[1])      # heavier first
    res = []
    with Pool() as p:
        for r in p.imap_unordered(job, jobs):
            res.append(r)
            print(f'  [{len(res)}/{len(jobs)}] done ({time.time() - t0:.0f}s)', flush=True)
    note = '  [QUICK SMOKE TEST: NOT A RESULT]' if args.quick else ''
    summary = {}
    K = {lab: {n: {s: o[lab]['k_star'] for s, m, o in res if m == n} for n in CONDITIONS}
         for lab in (['+5 dB'] if args.noisy_only else ['clean', '+5 dB'])}

    def paired(lab, a, b):
        d = np.array([K[lab][a][s] - K[lab][b][s] for s in sorted(K[lab][a])])
        return float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d)))
    for lab in K:
        summary[lab] = {}
        for n in CONDITIONS:
            v = [K[lab][n][s] for s in sorted(K[lab][n])]
            summary[lab][f'{n}-target'] = dict(k_star=v, mean=float(np.mean(v)), std=float(np.std(v)),
                                               capped=any(x >= k_max for x in v))
            print(f'{lab:6s} {n}-target: K* {np.mean(v):.1f} ± {np.std(v):.1f}'
                  f'{"  (some seeds hit k_max)" if any(x >= k_max for x in v) else ""}{note}')
        for a, b in ((2, 1), (3, 2), (3, 1)):
            m, se = paired(lab, a, b)
            summary[lab][f'{a}-{b}'] = dict(diff=m, se=se)
            print(f'{lab:6s} {a}-target minus {b}-target: {m:+.1f} ± {se:.1f} (paired SE){note}')
    m, se = summary['+5 dB']['2-1']['diff'], summary['+5 dB']['2-1']['se']
    h0f = bool(m > 2 * se)
    m3, se3 = summary['+5 dB']['3-2']['diff'], summary['+5 dB']['3-2']['se']
    print(f'H0f (2-target > held by > 2 SE at +5 dB): {"SUPPORTED" if h0f else "FALSIFIED"}{note}')
    print(f'secondary (3-target > 2-target by > 2 SE at +5 dB): {"yes" if m3 > 2 * se3 else "no"}{note}')
    print(f'done in {(time.time() - t0) / 60:.1f} min')
    d = RESULTS_DIR / (f'{time.strftime("%Y%m%d-%H%M%S")}{"-quick" if args.quick else ""}'
                       f'{f"-tcv{args.timing_cv:g}" if args.timing_cv else ""}'
                       f'{"-a1" if ED.DIAG_WEIGHT == 2.0 and not args.tag else ""}{args.tag}')
    d.mkdir(parents=True, exist_ok=True)
    (d / 'results.json').write_text(json.dumps(dict(
        summary=summary, h0f=h0f, quick=args.quick, timing_cv=args.timing_cv, sigma_frame=args.sigma_frame, sigma_m=args.sigma_m, kappa=args.kappa, delta_w=args.delta_w, diag_weight=ED.DIAG_WEIGHT,
        runs=[dict(seed=s, targets=n, results=o) for s, n, o in res],
        elapsed_s=time.time() - t0), indent=1, default=float))
    print(f'outputs in {d}')


if __name__ == '__main__':
    main()
