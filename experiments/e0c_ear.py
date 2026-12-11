"""
E0c: Calibrate the ear to human discrimination thresholds (tests AS3).

Pre-registered in EXPERIMENTS.md. Two stages:
  1. Calibration: the auditory ear (ERB excitation pattern + SIFT pitch,
     with internal Gaussian noise) is given internal noise levels so its
     just-noticeable differences for F1, F2 and F0 match human values.
     Thresholds are found with the ideal-observer 2AFC rule: a difference is
     just noticeable at 75% correct, i.e. d' = 0.954, where d' is the
     noise-free percept distance measured in internal-noise units.
     Stimuli are Klatt-style synthetic vowels (as in the human studies).
  2. Capacity: E0 (tract-only, tract jitter = E0b's sigma*) with this ear,
     to test H0c.

    python -m experiments.e0c_ear
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.stats import norm

from experiments.lib.ear import hear_auditory
from experiments.lib.klatt import VOWELS, vowel

SR = 16000
F0 = 120.0
D_PRIME_75 = float(np.sqrt(2) * norm.ppf(0.75))   # 0.954 for 2AFC
REL_SHIFTS = np.geomspace(1e-3, 0.3, 60)

# Human targets, fixed in the E0c pre-registration (EXPERIMENTS.md).
# (value, unit); units: 'bark', 'Hz', or '%' of the base value.
CONDITIONS = {
    # confirmatory: Kewley-Port & Zheng 1999; F0 provisional (Klatt 1973)
    'ordinary': {'F1': (0.28, 'bark'), 'F2': (0.28, 'bark'),
                 'F0': (0.25, '%')},
    # reference: Kewley-Port & Watson 1994; Klatt 1973
    'trained': {'F1': (14.0, 'Hz'), 'F2': (1.5, '%'), 'F0': (0.25, '%')},
}
SIGMA_STAR_TRACT = 0.0423   # E0b
H0C_MIN = 6
RESULTS_DIR = Path('experiments/results/e0c')


def distance_curves():
    '''
    Noise-free percept distances for upward shifts of F1, F2 and F0 on each
    standard vowel: spectral part (dB) and pitch part (semitones).
    '''
    curves = {}
    for name, F in VOWELS.items():
        base = hear_auditory(vowel(F, f0=F0, sr=SR), SR)
        for dim in ('F1', 'F2', 'F0'):
            spec, pitch = [], []
            for r in REL_SHIFTS:
                if dim == 'F0':
                    x = vowel(F, f0=F0 * (1 + r), sr=SR)
                else:
                    G = list(F)
                    G[int(dim[1]) - 1] *= 1 + r
                    x = vowel(G, f0=F0, sr=SR)
                p = hear_auditory(x, SR)
                spec.append(float(np.linalg.norm(p[:-1] - base[:-1])))
                pitch.append(float(abs(p[-1] - base[-1])))
            curves[(name, dim)] = (np.array(spec), np.array(pitch))
    return curves


def jnd(spec, pitch, sigma_db, sigma_st):
    '''Smallest relative shift with d' >= 0.954 (log-interpolated).'''
    d = np.sqrt((spec / sigma_db) ** 2 + (pitch / sigma_st) ** 2)
    # monotone envelope so a later dip can't create a second crossing
    d = np.maximum.accumulate(d)
    above = np.nonzero(d >= D_PRIME_75)[0]
    if len(above) == 0:
        return np.nan
    i = above[0]
    if i == 0:
        return float(REL_SHIFTS[0])
    x0, x1 = np.log(REL_SHIFTS[i - 1]), np.log(REL_SHIFTS[i])
    t = (D_PRIME_75 - d[i - 1]) / (d[i] - d[i - 1])
    return float(np.exp(x0 + t * (x1 - x0)))


def bark(f):
    '''Traunmueller (1990).'''
    return 26.81 * f / (1960 + f) - 0.53


def ear_jnds(curves, sigma_db, sigma_st, targets):
    '''Median over standard vowels of the ear's JND, in each target's unit.'''
    out = {}
    for dim in ('F1', 'F2', 'F0'):
        unit = targets[dim][1]
        vals = []
        for name, F in VOWELS.items():
            rel = jnd(*curves[(name, dim)], sigma_db, sigma_st)
            base = F0 if dim == 'F0' else F[int(dim[1]) - 1]
            if unit == 'Hz':
                vals.append(rel * base)
            elif unit == '%':
                vals.append(rel * 100)
            else:
                vals.append(bark(base * (1 + rel)) - bark(base))
        out[dim] = float(np.nanmedian(vals))
    return out


def calibrate(curves, targets):
    '''
    sigma_db: fit to the F1 and F2 targets (summed squared log-ratio), with
    the pitch channel effectively off (formant shifts barely move pitch).
    sigma_st: then fit to the F0 target given sigma_db.
    '''
    off = 1e9
    grid_db = np.geomspace(0.01, 20, 400)
    loss = [sum(np.log(ear_jnds(curves, s, off, targets)[d] / targets[d][0]) ** 2
                for d in ('F1', 'F2')) for s in grid_db]
    sigma_db = float(grid_db[int(np.argmin(loss))])
    grid_st = np.geomspace(1e-3, 10, 400)
    lossp = [np.log(ear_jnds(curves, sigma_db, s, targets)['F0'] / targets['F0'][0]) ** 2
             for s in grid_st]
    sigma_st = float(grid_st[int(np.nanargmin(lossp))])
    return sigma_db, sigma_st


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument('--tract-jitter', type=float, default=SIGMA_STAR_TRACT,
                    help='speaker tract jitter (default: E0b sigma*)')
    args = ap.parse_args()
    run_dir = RESULTS_DIR / f'{datetime.now():%Y%m%d-%H%M%S}'
    run_dir.mkdir(parents=True, exist_ok=True)

    print('Stage 1: ear distance curves on synthetic vowels...')
    curves = distance_curves()
    results = {}
    for cond, targets in CONDITIONS.items():
        sigma_db, sigma_st = calibrate(curves, targets)
        fitted = ear_jnds(curves, sigma_db, sigma_st, targets)
        spec_only_f0 = ear_jnds(curves, sigma_db, 1e9, targets)['F0']
        print(f'\n[{cond}] sigma_db = {sigma_db:.3f} dB, '
              f'sigma_st = {sigma_st:.4f} st')
        for d in ('F1', 'F2', 'F0'):
            v, u = targets[d]
            print(f'  {d} JND: ear {fitted[d]:.3f} {u} vs human {v} {u}')
        print(f'  (F0 JND from spectral channel alone: {spec_only_f0:.3f}%)')

        print(f'  Stage 2: E0 tract-only, jitter {args.tract_jitter}, this ear')
        out = subprocess.run(
            [sys.executable, '-m', 'experiments.e0_channel_capacity',
             '--protocol', 'v3', '--fix-voice', '--jitter',
             str(args.tract_jitter), '--k-max', '100',
             '--ear-noise-db', f'{sigma_db:.4f}',
             '--ear-noise-st', f'{sigma_st:.4f}'],
            capture_output=True, text=True, check=True).stdout
        print('\n'.join('  ' + l for l in out.strip().splitlines()[-7:]))
        e0_dir = Path(out.strip().splitlines()[-1].split('Outputs in ')[1])
        summ = json.loads((e0_dir / 'results.json').read_text())['summary']
        results[cond] = {
            'sigma_db': sigma_db, 'sigma_st': sigma_st, 'fitted_jnds': fitted,
            'targets': targets, 'f0_jnd_spectral_only_pct': spec_only_f0,
            'K_star_mean': {k: v['k_star_mean'] for k, v in summ.items()},
            'K_star_10dB_per_seed': summ['10 dB']['k_star_per_seed'],
            'e0_run': str(e0_dir),
        }
    k10 = results['ordinary']['K_star_mean']['10 dB']
    results['H0c (ordinary ear, K* at 10 dB >= 6)'] = (
        'SUPPORTED' if k10 >= H0C_MIN else 'FALSIFIED')
    (run_dir / 'results.json').write_text(json.dumps(results, indent=2))
    print(f"\nH0c: {results['H0c (ordinary ear, K* at 10 dB >= 6)']} "
          f"(K* = {k10:.1f})")
    print(f'Outputs in {run_dir}')


if __name__ == '__main__':
    main()
