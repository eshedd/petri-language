"""
E0b: Calibrate motor precision to humans (tests AS1).

Pre-registered in EXPERIMENTS.md. Two stages:
  1. Calibration: find the tract jitter whose token-to-token formant
     variability (SD / mean of F1 and F2) matches human within-speaker values
     (F1 5%, F2 3%; Whalen & Chen 2019). Voice is held fixed.
  2. Capacity: run E0 (v2 protocol, tract-only, k_max 100) at that jitter,
     then test H0b-1 (mean K* >= 6 at 10 dB) and H0b-2 (<= 56).

    python -m experiments.e0b_calibrate
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments.lib.ear import EAR_SR, to_ear_rate
from experiments.lib.formants import formants
from experiments.lib.synth import SAMPLE_RATE, Articulation, render

TARGET = {'F1': 0.05, 'F2': 0.03}          # Whalen & Chen 2019 midpoints
SIGMAS = [0.0, 0.005, 0.01, 0.015, 0.02, 0.03, 0.04, 0.05, 0.075, 0.1,
          0.15, 0.2]
N_ART, N_TOK, MIN_VALID = 100, 20, 10
H0B1_MIN, H0B2_MAX = 6, 56
AS1_RANGE = (0.05, 0.10)
RESULTS_DIR = Path('experiments/results/e0b')


def _token_job(job):
    sigma, art_idx, tok, art = job
    # common random numbers across sigma: same jitter direction, scaled
    rng = np.random.default_rng([art_idx, tok])
    produced = art.jittered(rng, scale=sigma).with_(pitch=140.0, tenseness=0.6)
    audio = to_ear_rate(render(produced, seed=int(rng.integers(2**31))),
                        SAMPLE_RATE, EAR_SR)
    return (sigma, art_idx, tok), formants(audio, EAR_SR)


def variability(values):
    '''Pre-registered SD/mean, plus a robust diagnostic (1.4826 MAD / median).'''
    v = values[np.isfinite(values)]
    if len(v) < MIN_VALID:
        return np.nan, np.nan
    cv = np.std(v, ddof=1) / np.mean(v)
    rcv = 1.4826 * np.median(np.abs(v - np.median(v))) / np.median(v)
    return cv, rcv


def fit_sigma(sigmas, cv):
    '''sigma minimizing sum over F1, F2 of log(cv/target)^2, log-interpolated.'''
    s = np.array(sigmas)
    fine = np.linspace(s[s > 0].min(), s.max(), 2000)
    loss = np.zeros_like(fine)
    for f in TARGET:
        y = np.log(np.array(cv[f]))
        loss += (np.interp(fine, s, y) - np.log(TARGET[f])) ** 2
    i = int(np.argmin(loss))
    return float(fine[i]), {f: float(np.exp(np.interp(fine[i], s, np.log(cv[f]))))
                            for f in TARGET}


def plot(curves, sigma_star, path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    colors = {'F1': '#257de0', 'F2': '#f47230'}   # categorical slots 1-2 (validated)
    ink, ink_muted, grid = '#1f1f1f', '#6b6b6b', '#e7e7e7'
    fig, ax = plt.subplots(figsize=(8, 4.8), dpi=150)
    ax.axvspan(*AS1_RANGE, color='#efefef', lw=0)
    xt = ax.get_xaxis_transform()   # x in data units, y in axes fraction
    ax.text(np.sqrt(AS1_RANGE[0] * AS1_RANGE[1]), 0.04, 'AS1 claim\n5–10%',
            ha='center', fontsize=8, color=ink_muted, transform=xt)
    s = np.array(SIGMAS[1:])
    for f in ('F1', 'F2'):
        y = np.array(curves['cv'][f][1:]) * 100
        ax.plot(s, y, color=colors[f], lw=2, marker='o', ms=4)
        ax.plot(s, np.array(curves['robust'][f][1:]) * 100, color=colors[f],
                lw=1, ls=':')
        ax.axhline(TARGET[f] * 100, color=colors[f], lw=1, ls='--')
        ax.annotate(f'{f}  (human target {TARGET[f]:.0%})', (s[-1], y[-1]),
                    xytext=(6, 0), textcoords='offset points', va='center',
                    fontsize=8, color=ink)
    ax.axvline(sigma_star, color=ink, lw=1)
    ax.text(sigma_star * 0.95, 0.04, f'σ* = {sigma_star:.1%}', ha='right',
            fontsize=8, color=ink, transform=xt)
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlabel('tract motor jitter σ (fraction of each control range, log)',
                  color=ink)
    ax.set_ylabel('token-to-token formant variability, SD/mean (%, log)',
                  color=ink)
    ax.set_title('E0b: synth formant variability vs motor jitter\n'
                 'solid = pre-registered SD/mean; dotted = robust MAD diagnostic;'
                 ' dashed = human target', fontsize=10, color=ink, loc='left')
    ax.grid(color=grid, lw=0.6, which='major')
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(grid)
    ax.tick_params(colors=ink_muted, labelsize=8)
    fig.subplots_adjust(right=0.78)
    fig.savefig(path, bbox_inches='tight')


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument('--workers', type=int, default=8)
    args = ap.parse_args()
    run_dir = RESULTS_DIR / f'{datetime.now():%Y%m%d-%H%M%S}'
    run_dir.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(2026)
    arts = [Articulation.random(rng) for _ in range(N_ART)]
    jobs = [(s, a, t, arts[a]) for s in SIGMAS for a in range(N_ART)
            for t in range(N_TOK)]
    print(f'Stage 1: measuring formants for {len(jobs)} renders...')
    with Pool(args.workers) as pool:
        res = dict(pool.imap_unordered(_token_job, jobs, chunksize=64))

    curves = {'cv': {'F1': [], 'F2': []}, 'robust': {'F1': [], 'F2': []},
              'articulations_used': [], 'token_failure_rate': []}
    for s in SIGMAS:
        per = {'F1': [], 'F2': []}
        rper = {'F1': [], 'F2': []}
        fails = 0
        for a in range(N_ART):
            ff = np.array([res[(s, a, t)] for t in range(N_TOK)])
            fails += int(np.sum(~np.isfinite(ff[:, 0])))
            for i, f in enumerate(('F1', 'F2')):
                cv, rcv = variability(ff[:, i])
                per[f].append(cv)
                rper[f].append(rcv)
        for f in ('F1', 'F2'):
            curves['cv'][f].append(float(np.nanmedian(per[f])))
            curves['robust'][f].append(float(np.nanmedian(rper[f])))
        curves['articulations_used'].append(int(np.sum(np.isfinite(per['F1']))))
        curves['token_failure_rate'].append(fails / (N_ART * N_TOK))
        print(f'  σ={s:<6} F1 {curves["cv"]["F1"][-1]:.2%} '
              f'(robust {curves["robust"]["F1"][-1]:.2%})   '
              f'F2 {curves["cv"]["F2"][-1]:.2%} '
              f'(robust {curves["robust"]["F2"][-1]:.2%})')

    sigma_star, fitted = fit_sigma(SIGMAS, curves['cv'])
    sigma_robust, fitted_robust = fit_sigma(SIGMAS, curves['robust'])
    print(f'σ* (pre-registered) = {sigma_star:.2%}  -> F1 {fitted["F1"]:.2%}, '
          f'F2 {fitted["F2"]:.2%}')
    print(f'σ* (robust diagnostic) = {sigma_robust:.2%}')
    plot(curves, sigma_star, run_dir / 'calibration.png')

    print(f'\nStage 2: E0 v2 tract-only at σ* = {sigma_star:.4f}')
    out = subprocess.run(
        [sys.executable, '-m', 'experiments.e0_channel_capacity', '--fix-voice',
         '--jitter', f'{sigma_star:.4f}', '--k-max', '100'],
        capture_output=True, text=True, check=True).stdout
    print(out)
    e0_dir = Path(out.strip().splitlines()[-1].split('Outputs in ')[1])
    e0 = json.loads((e0_dir / 'results.json').read_text())
    k10 = e0['summary']['10 dB']['k_star_mean']

    h1 = k10 >= H0B1_MIN
    h2 = k10 <= H0B2_MAX
    in_range = AS1_RANGE[0] <= sigma_star <= AS1_RANGE[1]
    as1 = 'SUPPORTED' if (in_range and h1 and h2) else 'REFUTED'
    verdict = {
        'sigma_star': sigma_star, 'fitted_variability': fitted,
        'sigma_star_robust_diagnostic': sigma_robust,
        'fitted_variability_robust': fitted_robust,
        'K_star_10dB_tract_only': k10,
        'H0b-1 (K*>=6)': 'SUPPORTED' if h1 else 'FALSIFIED',
        'H0b-2 (K*<=56)': 'SUPPORTED' if h2 else 'FALSIFIED',
        'sigma_star_in_AS1_range': in_range, 'AS1': as1,
        'e0_run': str(e0_dir),
    }
    (run_dir / 'results.json').write_text(json.dumps(
        {'curves': curves, 'sigmas': SIGMAS, 'targets': TARGET,
         'verdict': verdict}, indent=2))
    print(json.dumps(verdict, indent=2))
    print(f'\nOutputs in {run_dir}')


if __name__ == '__main__':
    main()
