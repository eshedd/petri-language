"""
E0e: an ear for sounds that change over time (see EXPERIMENTS.md, E0e).

Stage 1 (C1): fit sigma_frame so held Peterson & Barney vowels (10, Klatt,
  human jitter as in E0d) are identified at 90% at +5 dB SSN with L = 40,
  exactly as the A4 calibration did for the static ear (6 test tokens per
  vowel, 20 seeds, 9-step geometric bisection).
Stage 2 (C2, C3): Hillenbrand et al. 1995 men's vowels, resynthesized from
  their formant tracks (OF) or with formants flat at the steady-state values
  (FF); same duration and f0. Talker-wise 9-fold cross-validation: the
  listener learns from OF tokens of 40 talkers (as humans learn from moving
  speech) and is tested on the other 5 talkers' OF and FF tokens. Quiet and
  +5 dB SSN (LTAS of the OF tokens). 5 seeds.

Run:  arch -arm64 .venv/bin/python -u -m experiments.e0e_dynamic_ear [--quick]
"""
import experiments  # noqa: F401  (pins BLAS threads)

import argparse
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.signal import welch

from experiments.e0d_ear_benchmark import token as pb_token
from experiments.e0d_ear_benchmark import stimulus_ltas
from experiments.lib import ear_dyn as ED
from experiments.lib.ear import EAR_SR
from experiments.lib.hillenbrand import TIMES, load
from experiments.lib.klatt import PB_MALE, vowel_track
from experiments.lib.noise import LTAS_NPERSEG, add_noise

TARGET_ACC, TARGET_SNR = 0.90, 5
L, TEST_REPS, CAL_SEEDS = 40, 6, 20
FOLDS, H_SEEDS = 9, 5
HUMAN_OF_QUIET = 0.885
C3_TOL = 0.10
RESULTS_DIR = Path('experiments/results/e0e')


# ---- stage 1: held vowels
def _sig(sigma):
    '''sigma = s, or (sigma_s, sigma_m, kappa) for the E0h ear: fresh percepts get
    sigma_s, stored exemplars sqrt(sigma_s^2 + sigma_m^2).'''
    if np.ndim(sigma) == 0:
        return sigma, sigma, ED.KAPPA, ED.DELTA_W
    s_s, s_m, kappa = sigma[:3]
    return s_s, float(np.hypot(s_s, s_m)), kappa, (sigma[3] if len(sigma) > 3 else 0.0)


def pb_seed(args):
    seed, psd, sigma = args
    s_test, s_train, kappa, dw = _sig(sigma)
    rng = np.random.default_rng([seed, 1])
    names = list(PB_MALE)
    clean = [[pb_token(PB_MALE[n], rng) for _ in range(L + TEST_REPS)] for n in names]
    nrng = np.random.default_rng([seed, 2, TARGET_SNR + 50])
    seqs = [[ED.perceive(ED.sequence(add_noise(x, TARGET_SNR, nrng, psd=psd), EAR_SR), nrng,
                         s_train if k < L else s_test)
             for k, x in enumerate(row)] for row in clean]   # same RNG order as E0e
    train = [s for row in seqs for s in row[:L]]
    lab = [i for i, row in enumerate(seqs) for _ in row[:L]]
    lst = ED.Listener(train, lab, kappa, dw)
    pred = [lst.classify(s) == i for i, row in enumerate(seqs) for s in row[L:]]
    return float(np.mean(pred))


def pb_accuracy(pool, psd, sigma, seeds):
    return float(np.mean(pool.map(pb_seed, [(s, psd, sigma) for s in range(seeds)])))


# ---- stage 2: Hillenbrand OF vs FF
def synth(t, flat):
    track = np.repeat(t['steady'][None], 8, 0) if flat else t['track']
    return vowel_track(TIMES, track, f0=t['f0'], duration=t['dur_s'], sr=EAR_SR)


def hill_job(args):
    seed, fold, snr, psd, sigma, tokens, talkers = args
    s_test, s_train, kappa, dw = _sig(sigma)
    rng = np.random.default_rng([seed, fold, 7, 0 if snr is None else snr + 50])
    test_talk = set(talkers[fold::FOLDS])

    def hear(x, sig):
        x = x if snr is None else add_noise(x, snr, rng, psd=psd)
        return ED.perceive(ED.sequence(x, EAR_SR), rng, sig)
    train = [t for t in tokens if t['talker'] not in test_talk]
    test = [t for t in tokens if t['talker'] in test_talk]
    lst = ED.Listener([hear(t['of'], s_train) for t in train], [t['vowel'] for t in train], kappa, dw)
    of = [lst.classify(hear(t['of'], s_test)) == t['vowel'] for t in test]
    ff = [lst.classify(hear(t['ff'], s_test)) == t['vowel'] for t in test]
    return seed, snr, sum(of), sum(ff), len(test)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--quick', action='store_true', help='smoke test: few seeds/steps, not a result')
    ap.add_argument('--kappa', type=float, help='E0h: warping penalty (with --sigma-s)')
    ap.add_argument('--delta-w', type=float, default=0.0, help='E0i: delta-feature weight')
    ap.add_argument('--sigma-s', type=float, help='E0h: fixed sensory noise; stage 1 then fits memory noise')
    args = ap.parse_args()
    e0h = args.sigma_s is not None
    as_sigma = (lambda m: (args.sigma_s, m, args.kappa, args.delta_w)) if e0h else (lambda m: m)
    t0 = time.time()
    cal_seeds = 3 if args.quick else CAL_SEEDS
    steps = 3 if args.quick else 9
    h_seeds = 1 if args.quick else H_SEEDS
    psd = stimulus_ltas(list(PB_MALE))
    with Pool() as pool:
        lo, hi = (0.25, 200.0) if e0h else (2.0, 200.0)
        if e0h:
            a0 = pb_accuracy(pool, psd, as_sigma(0.0), cal_seeds)
            print(f'  memory noise 0 dB -> {a0:.1%} (C1 reachable only if >= {TARGET_ACC:.0%})', flush=True)
        for it in range(steps):
            mid = float(np.sqrt(lo * hi))
            acc = pb_accuracy(pool, psd, as_sigma(mid), cal_seeds)
            print(f'  sigma_frame {mid:7.2f} dB -> {acc:.1%} at +{TARGET_SNR} dB  ({time.time() - t0:.0f}s)', flush=True)
            lo, hi = (mid, hi) if acc > TARGET_ACC else (lo, mid)
        sigma = float(np.sqrt(lo * hi))
        c1 = pb_accuracy(pool, psd, as_sigma(sigma), cal_seeds)
        print(f'C1: sigma_frame = {sigma:.2f} dB -> {c1:.1%} (target 90 ± 3%): '
              f'{"MET" if abs(c1 - TARGET_ACC) <= 0.03 else "NOT MET"}', flush=True)

        tokens = load('m')
        for t in tokens:
            t['of'], t['ff'] = synth(t, False), synth(t, True)
        hpsd = np.mean([welch(t['of'], fs=EAR_SR, nperseg=LTAS_NPERSEG)[1] for t in tokens], 0)
        talkers = sorted({t['talker'] for t in tokens})
        slim = [dict(talker=t['talker'], vowel=t['vowel'], of=t['of'], ff=t['ff']) for t in tokens]
        jobs = [(s, f, snr, hpsd, as_sigma(sigma), slim, talkers)
                for s in range(h_seeds) for f in range(FOLDS) for snr in (None, TARGET_SNR)]
        res = pool.map(hill_job, jobs, chunksize=1)

    out = {}
    print(f'\nStage 2: Hillenbrand men, {len(tokens)} tokens, {len(talkers)} talkers, '
          f'{FOLDS}-fold by talker, {h_seeds} seeds')
    for snr in (None, TARGET_SNR):
        per = {}
        for s, sn, a, b, n in res:
            if sn == snr:
                x = per.setdefault(s, [0, 0, 0])
                x[0] += a; x[1] += b; x[2] += n
        of = np.array([v[0] / v[2] for v in per.values()])
        ff = np.array([v[1] / v[2] for v in per.values()])
        d = of - ff
        se = d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else float('nan')
        lab = 'quiet' if snr is None else f'+{snr} dB'
        out[lab] = dict(of=of.tolist(), ff=ff.tolist(), diff=float(d.mean()), se=float(se))
        print(f'  {lab:6s}: OF {of.mean():.1%}  FF {ff.mean():.1%}  OF-FF {d.mean():+.1%} ± {se:.1%}')
    c2 = bool(all(v["diff"] > 2 * v["se"] for v in out.values()))
    c3 = bool(abs(np.mean(out["quiet"]["of"]) - HUMAN_OF_QUIET) <= C3_TOL)
    note = '  [QUICK SMOKE TEST: NOT A RESULT]' if args.quick else ''
    print(f'C2 (OF > FF by > 2 SE, quiet and +5 dB): {"SUPPORTED" if c2 else "FALSIFIED"}{note}')
    print(f'C3 (OF quiet within 10 pts of human 88.5%): {"SUPPORTED" if c3 else "FALSIFIED"} (secondary){note}')
    print(f'done in {(time.time() - t0) / 60:.1f} min')
    d = RESULTS_DIR / (f'{time.strftime("%Y%m%d-%H%M%S")}{"-quick" if args.quick else ""}'
                       f'{"-e0h" if e0h else "-a1" if ED.DIAG_WEIGHT == 2.0 else ""}')
    d.mkdir(parents=True, exist_ok=True)
    (d / 'results.json').write_text(json.dumps(dict(sigma_frame=sigma, e0h=dict(sigma_s=args.sigma_s, kappa=args.kappa, delta_w=args.delta_w) if e0h else None, c1=c1, stage2=out,
                                                    c2=c2, c3=c3, quick=args.quick), indent=1))
    print(f'outputs in {d}')


if __name__ == '__main__':
    main()
