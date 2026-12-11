"""
E1 demo: replay one saved E1 run with snapshots of every agent's words, then
write a self-contained web page (vowel chart, click a dot to hear the word).

Replays run() exactly (same RNG stream) and checks the final test success
against the saved result, so the demo is the real run, not a re-simulation.

Run:  arch -arm64 .venv/bin/python -u -m experiments.e1_demo --seed 16
"""
import experiments  # noqa: F401  (pins BLAS threads)

import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf

import experiments.e1_naming_game as E
from experiments.lib.ear import EAR_SR, to_ear_rate
from experiments.lib.formants import formants
from experiments.lib.noise import add_noise, speech_ltas
from experiments.lib.synth import SAMPLE_RATE, render

SNAPSHOTS = (50, 500, 2000, 10_000)
SAVED = 'experiments/results/e1/20261211-081953-a2-p0.2/results.json'
COLORS = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac']   # validated
MARKERS = ['o', 's', '^', 'D', 'v']


def replay(seed, cond='H1b'):
    E.DESIGN, E.P_REINVENT, E.FAST = 'a2', 0.2, False
    n_agents, n_objects, n_games = E.CONDITIONS[cond]
    rng = np.random.default_rng([seed, 0, n_agents, n_objects])
    psd = speech_ltas()
    channel = E.Channel(psd)
    agents = [E.Agent(rng, n_objects, channel) for _ in range(n_agents)]
    snaps, success = {}, np.zeros(n_games, bool)
    for g in range(n_games):
        s, h = rng.choice(n_agents, 2, replace=False)
        obj = int(rng.integers(n_objects))
        p = channel.hear(agents[s].token(agents[s].say(obj, rng), rng), rng)
        success[g] = agents[h].recognize(p, rng) == obj
        if not success[g]:
            agents[s].failed(obj, rng)
        agents[h].store(obj, p)
        if g + 1 in SNAPSHOTS:
            snaps[g + 1] = [[None if w is None else a.rep[w] for w in a.word]
                            for a in agents]
    succ = E.test(agents, channel, rng, n_objects)
    return snaps, success, np.nanmean(succ, axis=(0, 1)), psd


def clean(art, dur=0.6):
    x = to_ear_rate(render(art, duration=dur), SAMPLE_RATE, EAR_SR)
    return 0.1 * x / np.sqrt(np.mean(x ** 2))


def sequence(clips, gap=0.25):
    z = np.zeros(int(gap * EAR_SR))
    return np.concatenate([np.concatenate([c, z]) for c in clips])


def wav_b64(x):
    import base64
    import io
    buf = io.BytesIO()
    sf.write(buf, x, EAR_SR, format='WAV', subtype='PCM_16')
    return base64.b64encode(buf.getvalue()).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, default=16)
    args = ap.parse_args()
    out = Path(f'experiments/results/e1/demo-seed{args.seed}')
    out.mkdir(parents=True, exist_ok=True)

    print(f'replaying H1b seed {args.seed} (10 agents, 5 objects, 10k games)...')
    snaps, success, per_object, psd = replay(args.seed)
    saved = next(r for r in json.load(open(SAVED))['runs']
                 if r['cond'] == 'H1b' and r['seed'] == args.seed and not r['control'])
    same = bool(np.allclose(per_object, saved['per_object']))
    print(f'replay matches saved run: {same}  per-object test success '
          + ' '.join(f'{x:.0%}' for x in per_object))

    # every agent's word at every snapshot: formants + clean clip + noisy clip
    rng = np.random.default_rng(0)
    points = []
    for t, words in snaps.items():
        for a, row in enumerate(words):
            for o, art in enumerate(row):
                if art is None:
                    continue
                x = clean(art)
                f1, f2 = formants(x, EAR_SR)[:2]
                points.append(dict(
                    t=t, agent=a + 1, obj=o + 1,
                    f1=float(f1) if np.isfinite(f1) else None,
                    f2=float(f2) if np.isfinite(f2) else None,
                    clean=wav_b64(x),
                    noisy=wav_b64(add_noise(x, E.SNR_DB, rng, psd=psd))))
    print(f'rendered {len(points)} words')
    curve = [float(success[i:i + 500].mean()) for i in range(0, len(success), 500)]
    page = (Path(__file__).parent / 'lib' / 'e1_demo_page.html').read_text()
    html = page.replace('__DATA__', json.dumps(dict(
        seed=args.seed, points=points, per_object=per_object.tolist(),
        curve=curve, snapshots=list(SNAPSHOTS), replay_ok=same,
        colors_light=COLORS, colors_dark=COLORS_DARK)))
    (out / 'index.html').write_text(html)
    (out / 'summary.json').write_text(json.dumps(dict(
        seed=args.seed, replay_matches_saved=same,
        per_object_test_success=per_object.tolist(), success_per_500=curve,
        words=[{k: v for k, v in p.items() if k not in ('clean', 'noisy')}
               for p in points]), indent=1))
    print(f'open {(out / "index.html").resolve()}')


COLORS_DARK = ['#338ced', '#e76624', '#00a888', '#d28e05', '#e24d8b']   # validated


if __name__ == '__main__':
    main()
