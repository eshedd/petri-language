"""
Amendment A4: fit the listener's internal noise (sigma_db) so that E0d vowel
identification at +5 dB SSN is 90% (Parikh & Loizou 2005), with the
listener learning each category from L examples. Then report out-of-fit
checks (clean, 0 dB) and the fitted ear's JNDs, and run H0c'' through E0.

Run:  arch -arm64 .venv/bin/python -u -m experiments.e0d_calibrate
"""
import experiments  # noqa: F401  (pins BLAS threads)

import argparse
import json
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments.e0c_ear import CONDITIONS, distance_curves, ear_jnds
from experiments.e0d_ear_benchmark import (HUMAN, SIGMA_ST, run_seed,
                                           stimulus_ltas)
from experiments.lib.klatt import PB_MALE

TARGET_ACC, TARGET_SNR = 0.90, 5
TEST_REPS = 6
NAMES = list(PB_MALE)
RESULTS_DIR = Path('experiments/results/e0d-cal')


def _job(a):
    seed, psd, sigma_db, L, snrs = a
    return run_seed(seed, NAMES, psd, sigma_db, L, TEST_REPS, snrs=snrs)


def accuracy(pool, psd, sigma_db, L, seeds, snrs):
    runs = pool.map(_job, [(s, psd, sigma_db, L, snrs) for s in range(seeds)])
    return {snr: (float(np.mean([r[snr]['acc'] for r in runs])),
                  float(np.std([r[snr]['acc'] for r in runs])),
                  float(np.mean([r[snr]['control'] for r in runs])))
            for snr in snrs}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--learn', type=int, default=40,
                    help='examples per category the listener learns from (L)')
    ap.add_argument('--seeds', type=int, default=20)
    ap.add_argument('--no-e0', action='store_true')
    args = ap.parse_args()
    exploratory = args.learn != 40
    t0 = time.time()
    psd = stimulus_ltas(NAMES)
    with Pool() as pool:
        lo, hi = 1.0, 10.0      # accuracy falls as sigma_db rises
        for it in range(9):
            mid = np.sqrt(lo * hi)
            acc = accuracy(pool, psd, mid, args.learn, args.seeds,
                           [TARGET_SNR])[TARGET_SNR][0]
            print(f'  sigma_db {mid:6.3f} -> {acc:.1%} at +{TARGET_SNR} dB')
            lo, hi = (mid, hi) if acc > TARGET_ACC else (lo, mid)
        sigma_db = float(np.sqrt(lo * hi))
        checks = accuracy(pool, psd, sigma_db, args.learn, args.seeds,
                          [None, 10, 5, 0, -5])
    print(f'\nFitted sigma_db = {sigma_db:.3f} dB  (L = {args.learn})'
          + ('  [EXPLORATORY]' if exploratory else ''))
    for snr, (m, sd, c) in checks.items():
        lab = 'clean' if snr is None else f'{snr:+d} dB'
        hum = HUMAN.get(snr)
        tag = ' (fit)' if snr == TARGET_SNR else ''
        print(f'  {lab:>6}: {m:6.1%} ± {sd:.1%}  control {c:.1%}'
              + (f'   human ≈ {hum:.1%}{tag}' if hum else ''))
    curves = distance_curves()
    jnds = {k: ear_jnds(curves, sigma_db, SIGMA_ST, t)
            for k, t in CONDITIONS.items()}
    print('  fitted ear JNDs: '
          f"F1 {jnds['ordinary']['F1']:.3f} bark ({jnds['trained']['F1']:.1f} Hz), "
          f"F2 {jnds['ordinary']['F2']:.3f} bark ({jnds['trained']['F2']:.2f} %), "
          f"F0 {jnds['ordinary']['F0']:.3f} %")
    print('  (human: ordinary 0.28 bark; trained 14 Hz / 1.5 %; F0 0.25 %)')
    print(f'  [{time.time() - t0:.0f}s]')

    out = RESULTS_DIR / time.strftime('%Y%m%d-%H%M%S')
    out.mkdir(parents=True, exist_ok=True)
    result = dict(learn=args.learn, seeds=args.seeds, sigma_db=sigma_db,
                  sigma_st=SIGMA_ST, exploratory=exploratory,
                  accuracy={('clean' if k is None else f'{k:+d} dB'): v
                            for k, v in checks.items()},
                  jnds=jnds)
    if not args.no_e0:
        cmd = [sys.executable, '-u', '-m', 'experiments.e0_channel_capacity',
               '--protocol', 'v3', '--fix-voice', '--jitter', '0.039',
               '--k-max', '100', '--ear-noise-db', f'{sigma_db:.4f}',
               '--ear-noise-st', str(SIGMA_ST), '--noise', 'ssn',
               '--snrs', 'clean,20,10,5,0,-5', '--confirm-snr', '5',
               '--cal-reps', str(args.learn), '--h0-min', '6']
        print('\nStage 2 (H0c\'\'):', ' '.join(cmd[3:]))
        proc = subprocess.run(cmd, capture_output=True, text=True)
        print('\n'.join(l for l in proc.stdout.splitlines()
                        if 'K* =' in l or 'Outputs' in l or 'H0' in l))
        if proc.returncode:
            print(proc.stderr[-2000:])
        result['e0_stdout_tail'] = proc.stdout[-3000:]
    (out / 'results.json').write_text(json.dumps(result, indent=2))
    print(f'Outputs in {out}')


if __name__ == '__main__':
    main()
