"""
E0: Can the channel carry information?

Pre-registered in EXPERIMENTS.md (protocol v2 = amendment A1 is
confirmatory; v1 is the original protocol, kept for the record).

K* is the largest set of held articulations that a fixed ear tells apart at
>= 90% accuracy on fresh renders. It is estimated across seeds and noise
levels.

Run from the repo root:
    python -m experiments.e0_channel_capacity                  # v2
    python -m experiments.e0_channel_capacity --protocol v1
    python -m experiments.e0_channel_capacity --seeds 2 --pool 30   # quick check
"""
import argparse
import json
import time
from datetime import datetime
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf

from experiments.lib.ear import hear, hear_auditory, perceive, to_ear_rate
from experiments.lib.noise import add_noise as add_env_noise, speech_ltas
from experiments.lib.synth import LOSSES, Articulation, add_noise, render

SNRS = [None, 20, 10, 5, 0]   # None = clean
CONFIRMATORY_SNR = 10
THRESHOLD = 0.90
H0_MIN_K = 8
RESULTS_DIR = Path('experiments/results/e0')

PROTOCOLS = {
    # Original pre-registration. Pitch/tenseness are random per render.
    'v1': dict(render_sr=8000, ear_sr=8000, envelope='mfcc', pitch=False,
               metric='euclidean', k_max=30, pitch_is_nuisance=True),
    # Amendment A1 (confirmatory). Pitch/tenseness are part of the articulation.
    'v2': dict(render_sr=48000, ear_sr=16000, envelope='lpc', pitch=True,
               metric='mahalanobis', k_max=40, pitch_is_nuisance=False),
    # E0c: auditory ear (ERB excitation + SIFT pitch) with internal noise.
    'v3': dict(render_sr=48000, ear_sr=16000, envelope='auditory', pitch=True,
               metric='mahalanobis', k_max=40, pitch_is_nuisance=False,
               ear_noise_db=None, ear_noise_st=None),
}
CAL, TEST = 0, 1


def _sound_job(job):
    '''
    Render one utterance and hear it at every SNR, in the same worker (no
    audio shipped between processes). Noise for each SNR has its own
    reproducible stream per (seed, phase, articulation, rep, SNR).
    '''
    seed, art_idx, rep, phase, art, proto = job
    rng = np.random.default_rng([seed, phase, art_idx, rep])
    produced = art.jittered(rng, scale=proto['jitter'])
    if proto['fix_voice']:
        produced = produced.with_(pitch=140.0, tenseness=0.6)
    elif proto['pitch_is_nuisance']:
        produced = produced.with_(pitch=rng.uniform(100, 250),
                                  tenseness=rng.uniform(0.5, 0.8))
    audio = to_ear_rate(render(produced, seed=int(rng.integers(2**31)),
                               sample_rate=proto['render_sr']),
                        proto['render_sr'], proto['ear_sr'])
    feats = {}
    for snr in proto['snrs']:
        nrng = np.random.default_rng(
            [seed, 7, phase, art_idx, rep, _snr_key(snr)])
        if proto['noise'] == 'ssn':
            heard = add_env_noise(audio, snr, nrng, psd=proto['ssn_psd'])
        else:
            heard = add_noise(audio, snr, nrng)
        if proto['envelope'] == 'auditory':
            p = hear_auditory(heard, proto['ear_sr'])
            p = perceive(p, nrng, proto['ear_noise_db'], proto['ear_noise_st'])
            feats[snr] = p if proto['pitch'] else p[:-1]
        else:
            feats[snr] = hear(heard, proto['ear_sr'],
                              envelope=proto['envelope'], pitch=proto['pitch'])
    keep = audio if (seed == 0 and rep == 0 and phase == TEST) else None
    return (seed, art_idx, rep, phase), feats, keep


def _snr_key(snr):
    '''Non-negative RNG key per SNR (unchanged for the original SNRs).'''
    if snr is None:
        return 100
    return int(snr) if snr >= 0 else 1000 - int(snr)


def greedy_nested_sets(centroids, spreads, k_max):
    '''Nested sets maximizing the minimum pairwise separability.'''
    n = len(centroids)
    d = np.linalg.norm(centroids[:, None] - centroids[None], axis=-1)
    sep = d / (spreads[:, None] + spreads[None] + 1e-12)
    np.fill_diagonal(sep, -np.inf)
    i, j = np.unravel_index(np.argmax(sep), sep.shape)
    order = [int(i), int(j)]
    min_sep = np.minimum(sep[i], sep[j])
    min_sep[order] = -np.inf
    while len(order) < min(k_max, n):
        nxt = int(np.argmax(min_sep))
        order.append(nxt)
        min_sep = np.minimum(min_sep, sep[nxt])
        min_sep[order] = -np.inf
    return order


def whitener(cal, metric, shrinkage=0.1):
    '''
    Linear map so Euclidean distance after it equals the chosen metric.
    euclidean:   per-feature standardization
    mahalanobis: pooled within-class covariance, shrunk toward its diagonal
    Fit on calibration data only.
    '''
    P, R, F = cal.shape
    mu = cal.reshape(-1, F).mean(0)
    if metric == 'euclidean':
        return mu, np.diag(1 / (cal.reshape(-1, F).std(0) + 1e-9))
    resid = (cal - cal.mean(1, keepdims=True)).reshape(-1, F)
    cov = resid.T @ resid / (P * R - P)
    cov = (1 - shrinkage) * cov + shrinkage * np.diag(np.diag(cov))
    vals, vecs = np.linalg.eigh(cov)
    return mu, vecs @ np.diag(1 / np.sqrt(np.maximum(vals, 1e-12))) @ vecs.T


def evaluate(cal_feats, test_feats, k_max, metric, rng):
    '''
    cal_feats: (P, R_cal, F), test_feats: (P, R_test, F) for one seed + SNR.
    Returns accuracy and the shuffled-label control for each k = 2..k_max.
    '''
    mu, W = whitener(cal_feats, metric)
    cal = (cal_feats - mu) @ W
    test = (test_feats - mu) @ W
    F = cal.shape[-1]

    centroids = cal.mean(1)
    spreads = np.linalg.norm(cal - centroids[:, None], axis=-1).mean(1)
    order = greedy_nested_sets(centroids, spreads, k_max)

    acc, control = {}, {}
    for k in range(2, len(order) + 1):
        sel = order[:k]
        x = test[sel].reshape(-1, F)
        y = np.repeat(np.arange(k), test.shape[1])
        pred = np.argmin(
            np.linalg.norm(x[:, None] - centroids[sel][None], axis=-1), axis=1)
        acc[k] = float(np.mean(pred == y))
        control[k] = float(np.mean(pred == rng.permutation(y)))
    passing = [k for k, a in acc.items() if a >= THRESHOLD]
    k_star = max(passing) if passing else 1
    return {'k_star': k_star, 'accuracy': acc, 'control': control,
            'order': order}


def plot(summary, path, protocol, k_max):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    # Ordinal one-hue ramp: cleaner channel = darker (validated, light mode)
    # validated ordinal ramp; the blue ramp only fits 5 distinguishable steps
    ramp = ['#0f4a96', '#1b64be', '#257de0', '#519ced', '#84b9f3']
    dropped = []
    if len(summary) > len(ramp):
        dropped = [k for k in ('20 dB',) if k in summary][:len(summary) - len(ramp)]
        summary = {k: v for k, v in summary.items() if k not in dropped}
    ink, ink_muted, grid = '#1f1f1f', '#6b6b6b', '#e7e7e7'

    fig, ax = plt.subplots(figsize=(8, 4.8), dpi=150)
    for color, (snr_key, s) in zip(ramp, summary.items()):
        ks = np.array(sorted(int(k) for k in s['accuracy_mean']))
        m = np.array([s['accuracy_mean'][str(k)] for k in ks])
        sd = np.array([s['accuracy_std'][str(k)] for k in ks])
        ax.fill_between(ks, m - sd, m + sd, color=color, alpha=0.12, lw=0)
        ge = '≥' if s['k_star_capped'] else ''
        ax.plot(ks, m, color=color, lw=2,
                label=f'{snr_key:>6}   K* {ge}{s["k_star_mean"]:.1f}')
    ks_all = np.arange(2, ks[-1] + 1)
    ax.plot(ks_all, 1 / ks_all, color=ink_muted, lw=1, ls=':')
    ax.text(ks_all[len(ks_all) // 2], 1 / ks_all[len(ks_all) // 2] + 0.03,
            'chance', fontsize=8, color=ink_muted)
    ax.axhline(THRESHOLD, color=ink_muted, lw=1, ls='--')
    ax.axvline(H0_MIN_K, color=ink_muted, lw=1, ls='--')
    ax.text(H0_MIN_K + 0.3, 0.03, f'H0: K* ≥ {H0_MIN_K}', fontsize=8,
            color=ink_muted)
    ax.text(2.1, THRESHOLD + 0.015, '90% threshold', fontsize=8,
            color=ink_muted)
    ax.set_xlabel('number of articulations to tell apart (k)', color=ink)
    ax.set_ylabel('accuracy on fresh renders', color=ink)
    note = f' ({", ".join(dropped)} omitted; see results.json)' if dropped else ''
    ax.set_title(f'E0 (protocol {protocol}): how many held articulations can a '
                 f'fixed ear tell apart?\nmean ± 1 sd over seeds, by channel SNR'
                 + note,
                 fontsize=10, color=ink, loc='left')
    ax.set_ylim(0, 1.02)
    ax.set_xlim(2, k_max)
    ax.grid(axis='y', color=grid, lw=0.6)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(grid)
    ax.tick_params(colors=ink_muted, labelsize=8)
    leg = ax.legend(title='channel SNR', loc='lower left', frameon=False,
                    fontsize=8, title_fontsize=8, bbox_to_anchor=(0.18, 0.18))
    for t in leg.get_texts():
        t.set_color(ink)
    fig.savefig(path, bbox_inches='tight')


def main():
    global H0_MIN_K
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument('--protocol', choices=PROTOCOLS, default='v2')
    ap.add_argument('--seeds', type=int, default=10)
    ap.add_argument('--pool', type=int, default=150)
    ap.add_argument('--cal-reps', type=int, default=4)
    ap.add_argument('--test-reps', type=int, default=6)
    ap.add_argument('--workers', type=int, default=8)
    ex = ap.add_argument_group('exploratory overrides (not part of the '
                               'pre-registered protocol)')
    ex.add_argument('--jitter', type=float,
                    help='motor jitter, fraction of range (default 0.02)')
    ex.add_argument('--k-max', type=int, help='largest set size to try')
    ex.add_argument('--fix-voice', action='store_true',
                    help='hold pitch at 140 Hz / tenseness at 0.6 and drop the '
                         'pitch channel: tract-only capacity')
    ap.add_argument('--ear-noise-db', type=float,
                    help='v3: internal noise per excitation channel (dB)')
    ap.add_argument('--ear-noise-st', type=float,
                    help='v3: internal pitch noise (semitones)')
    ap.add_argument('--noise', choices=['white', 'ssn'], default='white',
                    help='environmental noise: white, or speech-shaped (A3)')
    ap.add_argument('--snrs', type=str, default=None,
                    help="comma-separated SNRs in dB, 'clean' for none "
                         "(default: clean,20,10,5,0)")
    ap.add_argument('--confirm-snr', type=float, default=CONFIRMATORY_SNR,
                    help='SNR at which the verdict line is evaluated')
    ap.add_argument('--h0-min', type=int, default=8,
                    help='K* needed for the verdict line (E0: 8; H0c: 6)')
    args = ap.parse_args()
    H0_MIN_K = args.h0_min
    proto = dict(PROTOCOLS[args.protocol], jitter=0.02, fix_voice=False)
    if args.protocol == 'v3':
        assert args.ear_noise_db and args.ear_noise_st, \
            'v3 needs --ear-noise-db and --ear-noise-st (from E0c calibration)'
        proto.update(ear_noise_db=args.ear_noise_db,
                     ear_noise_st=args.ear_noise_st)
    tag = args.protocol
    if args.jitter is not None:
        proto['jitter'] = args.jitter
        tag += f'-jitter{args.jitter}'
    if args.k_max is not None:
        proto['k_max'] = args.k_max
        tag += f'-kmax{args.k_max}'
    if args.fix_voice:
        proto.update(fix_voice=True, pitch=False)
        tag += '-fixvoice'
    snrs = SNRS if args.snrs is None else [
        None if v.strip() == 'clean' else float(v) for v in args.snrs.split(',')]
    proto.update(snrs=snrs, noise=args.noise, ssn_psd=None)
    if args.noise == 'ssn':
        print('computing speech-shaped noise spectrum (LTAS of agent speech)...')
        proto['ssn_psd'] = speech_ltas()
        tag += '-ssn'
    exploratory = tag != args.protocol
    k_max = proto['k_max']

    run_dir = RESULTS_DIR / f'{datetime.now():%Y%m%d-%H%M%S}-{tag}'
    run_dir.mkdir(parents=True, exist_ok=True)

    pools = {}
    for s in range(args.seeds):
        rng = np.random.default_rng([s, 999])
        pools[s] = [Articulation.random(rng) for _ in range(args.pool)]

    jobs = [(s, a, r, phase, pools[s][a], proto)
            for s in range(args.seeds) for a in range(args.pool)
            for phase, reps in ((CAL, args.cal_reps), (TEST, args.test_reps))
            for r in range(reps)]

    t0 = time.time()
    print(f'[{tag}] rendering + hearing {len(jobs)} sounds on {args.workers} workers...')
    raw, audio = {}, {}
    with Pool(args.workers) as pool:
        for key, f, keep in pool.imap_unordered(_sound_job, jobs, chunksize=32):
            raw[key] = f
            if keep is not None:
                audio[key] = keep
    feats = {}
    for s in range(args.seeds):
        for snr in snrs:
            for phase, reps in ((CAL, args.cal_reps), (TEST, args.test_reps)):
                feats[(s, snr, phase)] = np.array(
                    [[raw[(s, a, r, phase)][snr] for r in range(reps)]
                     for a in range(args.pool)])
    print(f'  done in {time.time() - t0:.0f}s')

    per_seed = {}
    for s in range(args.seeds):
        per_seed[s] = {}
        for snr in snrs:
            rng = np.random.default_rng([s, 11, _snr_key(snr)])
            per_seed[s][str(snr)] = evaluate(
                feats[(s, snr, CAL)], feats[(s, snr, TEST)], k_max,
                proto['metric'], rng)

    summary = {}
    for snr in snrs:
        label = 'clean' if snr is None else f'{snr:g} dB'
        runs = [per_seed[s][str(snr)] for s in range(args.seeds)]
        ks = sorted(runs[0]['accuracy'])
        stars = [r['k_star'] for r in runs]
        summary[label] = {
            'k_star_mean': float(np.mean(stars)),
            'k_star_std': float(np.std(stars)),
            'k_star_per_seed': stars,
            'k_star_capped': any(k >= k_max for k in stars),
            'accuracy_mean': {str(k): float(np.mean([r['accuracy'][k] for r in runs])) for k in ks},
            'accuracy_std': {str(k): float(np.std([r['accuracy'][k] for r in runs])) for k in ks},
            'control_mean': {str(k): float(np.mean([r['control'][k] for r in runs])) for k in ks},
        }

    conf = summary[f'{args.confirm_snr:g} dB']
    verdict = 'SUPPORTED' if conf['k_star_mean'] >= H0_MIN_K else 'FALSIFIED'

    # Listening sample: seed 0's selected set at the confirmatory SNR, clean audio
    conf_snr = next((x for x in snrs if x is not None
                     and float(x) == args.confirm_snr), snrs[-1])
    r0 = per_seed[0][str(conf_snr)]
    chosen = r0['order'][:max(r0['k_star'], 2)]
    gap = np.zeros(int(0.25 * proto['ear_sr']))
    clips = []
    for a in chosen:
        x = audio[(0, a, 0, TEST)]
        clips += [x / (np.abs(x).max() + 1e-9) * 0.8, gap]
    sf.write(run_dir / 'seed0_selected_set.wav', np.concatenate(clips),
             proto['ear_sr'])

    out = {
        'protocol': args.protocol, 'exploratory': exploratory,
        'synth_losses': LOSSES,
        'protocol_config': {k: (v.tolist() if isinstance(v, np.ndarray) else v)
                            for k, v in proto.items()},
        'args': vars(args), 'verdict_H0': verdict, 'summary': summary,
        'seed0_selected_articulations': [pools[0][a].__dict__ for a in chosen],
    }
    (run_dir / 'results.json').write_text(json.dumps(out, indent=2))
    plot(summary, run_dir / 'accuracy_vs_k.png', tag, k_max)

    print(f'\nH0 (mean K* >= {H0_MIN_K} at {args.confirm_snr:g} dB), '
          f'{tag}: {verdict}' + ('  [EXPLORATORY]' if exploratory else ''))
    for label, s in summary.items():
        ge = '>=' if s['k_star_capped'] else ''
        ctrl = s['control_mean'].get('8', float('nan'))
        print(f'  {label:>6}: K* = {ge}{s["k_star_mean"]:.1f} ± {s["k_star_std"]:.1f}'
              f'   per-seed {s["k_star_per_seed"]}   control acc @k=8: {ctrl:.2f}'
              f' (chance 0.12)')
    print(f'\nOutputs in {run_dir}')


if __name__ == '__main__':
    main()
