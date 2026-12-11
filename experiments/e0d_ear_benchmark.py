"""
E0d: ear-only benchmark (see EXPERIMENTS.md, E0c / E0d).

Human-like lab vowels (Klatt synthesis, Peterson & Barney male formants with
human within-speaker variability) in speech-shaped noise, identified by
exactly the E0 v3 listener: auditory ear + internal noise, Mahalanobis
whitener and centroids learned from calibration presentations,
nearest-centroid identification of fresh test presentations.

Compared with Parikh & Loizou (2005): ~90% at 0 and +5 dB SSN.
H-ear: ordinary-ear accuracy at +5 dB SSN >= 75%.

Run:  arch -arm64 .venv/bin/python -u -m experiments.e0d_ear_benchmark
"""
import experiments  # noqa: F401  (pins BLAS threads)

import argparse
import json
import time
from pathlib import Path

import numpy as np
from scipy.signal import welch

from experiments.e0_channel_capacity import whitener
from experiments.lib.ear import EAR_SR, hear_auditory, perceive
from experiments.lib.klatt import PB_MALE, vowel
from experiments.lib.noise import LTAS_NPERSEG, add_noise

SNRS = [None, 10, 5, 0, -5]
CONFIRM_SNR = 5
H_EAR_MIN = 0.75
EARS = {'ordinary': 8.169, 'trained': 3.601}   # sigma_db from E0c
SIGMA_ST = 0.0342
JITTER = (0.05, 0.03, 0.03)                    # F1, F2, F3 (Whalen & Chen 2019)
F0 = 120.0
HUMAN = {None: 0.985, 5: 0.90, 0: 0.90}        # Parikh & Loizou 2005 (SSN)
RESULTS_DIR = Path('experiments/results/e0d')
JITTER_SCALE = 1.0   # exploratory only (--jitter-scale)


def token(formants, rng):
    '''One production: formants jittered by human within-speaker variability.'''
    f = np.array(formants) * (1 + rng.normal(0, JITTER) * JITTER_SCALE)
    return vowel(tuple(f), f0=F0, sr=EAR_SR)


def stimulus_ltas(names, n_per=50, seed=99):
    rng = np.random.default_rng(seed)
    psd = np.zeros(LTAS_NPERSEG // 2 + 1)
    for name in names:
        for _ in range(n_per):
            psd += welch(token(PB_MALE[name], rng), fs=EAR_SR,
                         nperseg=LTAS_NPERSEG)[1]
    return psd / (len(names) * n_per)


def run_seed(seed, names, psd, sigma_db, cal_reps, test_reps, snrs=SNRS):
    '''Accuracy (and shuffled control) per SNR for one seed.'''
    rng = np.random.default_rng([seed, 1])
    reps = cal_reps + test_reps
    clean = [[token(PB_MALE[n], rng) for _ in range(reps)] for n in names]
    out = {}
    for snr in snrs:
        nrng = np.random.default_rng([seed, 2, 100 if snr is None else snr + 50])
        feats = np.array([[perceive(hear_auditory(
            add_noise(x, snr, nrng, psd=psd), EAR_SR), nrng, sigma_db, SIGMA_ST)
            for x in row] for row in clean])                 # (V, reps, F)
        cal, test = feats[:, :cal_reps], feats[:, cal_reps:]
        mu, W = whitener(cal, 'mahalanobis')
        cal, test = (cal - mu) @ W, (test - mu) @ W
        cent = cal.mean(1)
        x = test.reshape(-1, test.shape[-1])
        y = np.repeat(np.arange(len(names)), test_reps)
        pred = np.argmin(np.linalg.norm(x[:, None] - cent[None], axis=-1), 1)
        conf = np.zeros((len(names), len(names)), int)
        np.add.at(conf, (y, pred), 1)
        out[snr] = dict(acc=float(np.mean(pred == y)),
                        control=float(np.mean(pred == nrng.permutation(y))),
                        confusion=conf)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seeds', type=int, default=10)
    ap.add_argument('--cal-reps', type=int, default=4)
    ap.add_argument('--test-reps', type=int, default=6)
    ap.add_argument('--jitter-scale', type=float, default=1.0,
                    help='EXPLORATORY: scale the production jitter')
    args = ap.parse_args()
    global JITTER_SCALE
    JITTER_SCALE = args.jitter_scale
    exploratory = args.jitter_scale != 1.0 or args.cal_reps != 4

    names = list(PB_MALE)
    t0 = time.time()
    psd = stimulus_ltas(names)
    results = {}
    for ear, sigma_db in EARS.items():
        per_seed = [run_seed(s, names, psd, sigma_db, args.cal_reps,
                             args.test_reps) for s in range(args.seeds)]
        print(f'\n[{ear} ear] sigma_db = {sigma_db}')
        results[ear] = {}
        for snr in SNRS:
            label = 'clean' if snr is None else f'{snr:+d} dB'
            accs = [r[snr]['acc'] for r in per_seed]
            ctrl = np.mean([r[snr]['control'] for r in per_seed])
            conf = sum(r[snr]['confusion'] for r in per_seed)
            hum = HUMAN.get(snr)
            print(f'  {label:>6}: {np.mean(accs):6.1%} ± {np.std(accs):.1%}'
                  f'   control {ctrl:.1%}'
                  + (f'   human ≈ {hum:.1%}' if hum else ''))
            results[ear][label] = dict(
                mean=float(np.mean(accs)), sd=float(np.std(accs)),
                per_seed=accs, control=float(ctrl),
                confusion=conf.tolist())
    conf_label = f'{CONFIRM_SNR:+d} dB'
    acc = results['ordinary'][conf_label]['mean']
    verdict = 'SUPPORTED' if acc >= H_EAR_MIN else 'FALSIFIED'
    print(f'\nH-ear (ordinary ear >= {H_EAR_MIN:.0%} at {conf_label} SSN): '
          f'{verdict} ({acc:.1%})   [{time.time() - t0:.0f}s]'
          + ('  [EXPLORATORY]' if exploratory else ''))

    # most frequent confusions at the confirmatory SNR, ordinary ear
    C = np.array(results['ordinary'][conf_label]['confusion'])
    off = [(C[i, j], names[i], names[j]) for i in range(len(names))
           for j in range(len(names)) if i != j and C[i, j]]
    print('  top confusions (true -> heard, count):',
          ', '.join(f'{a}->{b} {n}' for n, a, b in sorted(off, reverse=True)[:6]))

    out = RESULTS_DIR / time.strftime('%Y%m%d-%H%M%S')
    out.mkdir(parents=True, exist_ok=True)
    (out / 'results.json').write_text(json.dumps(dict(
        vowels=names, f0=F0, jitter=JITTER, sigma_st=SIGMA_ST, ears=EARS,
        cal_reps=args.cal_reps, test_reps=args.test_reps, seeds=args.seeds,
        jitter_scale=args.jitter_scale, exploratory=exploratory,
        results=results, h_ear=verdict, human_reference=
        {('clean' if k is None else f'{k:+d} dB'): v for k, v in HUMAN.items()}),
        indent=2))
    print(f'Outputs in {out}')


if __name__ == '__main__':
    main()
