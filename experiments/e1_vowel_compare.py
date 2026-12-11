"""
E1 exploratory: are the agents' 5-word vocabularies spread out more than a
human 5-vowel system?

Vocabularies: every agent's final 5 words, E1-A4 H1b (seeds 30-39) and, for
contrast, E1-A3 H1b (seeds 20-29). Human reference: Peterson & Barney male
averages for /i E a c u/ (heed, head, hod, hawed, who'd) -- English has no
pure /e o/, so this is the closest five-way corner-and-mid set in that table.

Measures per 5-word set:
  formants   F1/F2 in bark (Traunmuller 1990) from clean renders; min and
             mean pairwise distance; PT reachable space = 300 random sounds
  extremes   share of words with tongue position, tongue height or lips
             within 5% of the synthesizer's range limits
  hearing    cross-validated d' through the E1 channel (+5 dB SSN, A4 ear);
             human vowels are Klatt tokens with human jitter (E0d), so this
             comparison mixes synthesizers -- formants are the primary measure

Also writes a listening page: experiments/results/e1/vowel-compare/index.html

Run:  arch -arm64 .venv/bin/python -u -m experiments.e1_vowel_compare
"""
import experiments  # noqa: F401  (pins BLAS threads)

import base64
import io
import json
from dataclasses import asdict
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf

import experiments.e1_naming_game as E
from experiments.e0d_ear_benchmark import token as klatt_token
from experiments.lib.ear import EAR_SR, to_ear_rate
from experiments.lib.formants import formants
from experiments.lib.klatt import PB_MALE
from experiments.lib.noise import speech_ltas
from experiments.lib.synth import ARTICULATION_RANGES, SAMPLE_RATE, Articulation, render

RUNS = {'A4': 'experiments/results/e1/20261211-123533-a4-p0/results.json',
        'A3': 'experiments/results/e1/20261211-113545-a3-p0/results.json'}
HUMAN = ['i', 'E', 'a', 'c', 'u']
HUMAN_LABEL = {'i': 'i (heed)', 'E': 'ɛ (head)', 'a': 'ɑ (hod)', 'c': 'ɔ (hawed)', 'u': 'u (who\'d)'}
N_RANDOM = 300
TOKENS = 20
EDGE = 0.05
OUT = Path('experiments/results/e1/vowel-compare')


def bark(f):
    return 26.81 * f / (1960 + f) - 0.53


def clean(art, dur=0.6):
    x = to_ear_rate(render(E.voiced(art), duration=dur), SAMPLE_RATE, EAR_SR)
    return 0.1 * x / np.sqrt(np.mean(x ** 2))


def f12(art):
    f1, f2 = formants(clean(art), EAR_SR)[:2]
    return float(f1), float(f2)


def at_edge(art):
    d = asdict(art)
    for k in ('tongue_index', 'tongue_diameter', 'lips'):
        lo, hi, _ = ARTICULATION_RANGES[k]
        u = (d[k] - lo) / (hi - lo)
        if u < EDGE or u > 1 - EDGE:
            return True
    return False


def pt_tokens(job):
    art, psd, seed = job
    rng = np.random.default_rng(seed)
    ch = E.Channel(psd)
    return np.array([ch.hear(ch.produce(art, rng), rng) for _ in range(TOKENS)])


def klatt_tokens(job):
    name, psd, seed = job
    rng = np.random.default_rng(seed)
    ch = E.Channel(psd)
    return np.array([ch.hear(klatt_token(PB_MALE[name], rng), rng) for _ in range(TOKENS)])


def set_stats(pts):
    d = [np.hypot(*(np.array(a) - np.array(b))) for a, b in combinations(pts, 2)]
    return min(d), float(np.mean(d))


def cv_d(X, Y, W):
    h = len(X) // 2
    x = float(((X[:h].mean(0) - Y[:h].mean(0)) @ W) @ ((X[h:].mean(0) - Y[h:].mean(0)) @ W))
    return np.sign(x) * np.sqrt(abs(x))


def wav_b64(x):
    buf = io.BytesIO()
    sf.write(buf, x.astype(np.float32), EAR_SR, format='WAV', subtype='PCM_16')
    return base64.b64encode(buf.getvalue()).decode()


def main():
    psd = speech_ltas()
    rng = np.random.default_rng(81)
    vocabs = {}
    for k, p in RUNS.items():
        runs = json.load(open(p))['runs']
        vocabs[k] = [(r['seed'], a, [Articulation(**w) for w in row])
                     for r in runs if r['cond'] == 'H1b' and not r['control']
                     for a, row in enumerate(r['words']) if all(w is not None for w in row)]
    randoms = [Articulation.random(rng) for _ in range(N_RANDOM)]

    with Pool() as pool:
        # formants
        all_arts = randoms + [w for k in vocabs for _, _, ws in vocabs[k] for w in ws]
        F = pool.map(f12, all_arts, chunksize=8)
        rnd_f = F[:N_RANDOM]
        i = N_RANDOM
        vf = {}
        for k in vocabs:
            vf[k] = []
            for _ in vocabs[k]:
                vf[k].append(F[i:i + 5]); i += 5
        # hearing: one agent (agent 0) per seed, random 5-sets, human vowels
        pick = {k: [v for v in vocabs[k] if v[1] == 0] for k in vocabs}
        rsets = [randoms[5 * j:5 * j + 5] for j in range(10)]
        jobs = [(w, psd, [s, a, o, 82]) for k in pick for s, a, ws in pick[k]
                for o, w in enumerate(ws)]
        jobs += [(w, psd, [j, o, 83]) for j, ws in enumerate(rsets) for o, w in enumerate(ws)]
        T = pool.map(pt_tokens, jobs, chunksize=2)
        H = pool.map(klatt_tokens, [(n, psd, [o, 84]) for o, n in enumerate(HUMAN)])

    def ok(p):
        return all(np.isfinite(p))
    rb = np.array([(bark(f1), bark(f2)) for f1, f2 in rnd_f if ok((f1, f2))])
    print(f'Pink Trombone reachable space (300 random sounds): F1 {rb[:, 0].min():.1f}–'
          f'{rb[:, 0].max():.1f} bark, F2 {rb[:, 1].min():.1f}–{rb[:, 1].max():.1f} bark\n')
    human_b = [(bark(PB_MALE[n][0]), bark(PB_MALE[n][1])) for n in HUMAN]
    hmin, hmean = set_stats(human_b)
    rows = {'human /i ɛ ɑ ɔ u/': (hmin, hmean, None)}
    for k in vocabs:
        st = [set_stats([(bark(a), bark(b)) for a, b in s]) for s in vf[k] if all(ok(p) for p in s)]
        edge = np.mean([at_edge(w) for _, _, ws in vocabs[k] for w in ws])
        rows[f'agents E1-{k} ({len(st)} vocabularies)'] = (
            np.median([x[0] for x in st]), np.median([x[1] for x in st]), edge)
    rsts = []
    for j in range(len(rb) // 5):
        rsts.append(set_stats([tuple(x) for x in rb[5 * j:5 * j + 5]]))
    rows['random 5 sounds'] = (np.median([x[0] for x in rsts]), np.median([x[1] for x in rsts]),
                               np.mean([at_edge(w) for w in randoms]))
    print(f'{"5-word set":34s} | closest pair | mean pair | words at a range limit')
    print(f'{"":34s} |  (bark)      |  (bark)   |')
    for name, (a, b, e) in rows.items():
        print(f'{name:34s} |  {a:5.2f}       |  {b:5.2f}    | {"—" if e is None else f"{e:.0%}"}')

    # hearing (d')
    allT = T + H
    X = np.concatenate([t - t.mean(0) for t in allT])
    Fd = X.shape[1]
    prior = np.diag([E.SIGMA_DB ** 2] * (Fd - 1) + [E.SIGMA_ST ** 2])
    cov = (X.T @ X + 32 * prior) / (len(X) - len(allT) + 32)
    v, V = np.linalg.eigh(cov)
    W = V @ np.diag(v ** -0.5) @ V.T

    def dstats(ts):
        d = [cv_d(a, b, W) for a, b in combinations(ts, 2)]
        return min(d), float(np.median(d))
    print(f'\nheard through +5 dB noise (cross-validated d\'; human = Klatt synth, see note)')
    print(f'{"5-word set":34s} | closest pair | median pair')
    i = 0
    hear_rows = {}
    for k in pick:
        st = [dstats(T[i + 5 * j:i + 5 * j + 5]) for j in range(len(pick[k]))]
        i += 5 * len(pick[k])
        hear_rows[f'agents E1-{k}'] = st
    hear_rows['random 5 sounds'] = [dstats(T[i + 5 * j:i + 5 * j + 5]) for j in range(10)]
    hear_rows['human /i ɛ ɑ ɔ u/'] = [dstats(H)]
    for name, st in hear_rows.items():
        print(f'{name:34s} |  {np.median([x[0] for x in st]):5.1f}       |  '
              f'{np.median([x[1] for x in st]):5.1f}')

    # listening page: 3 agents' vocabularies (A4), same seeds' A3 agent, human vowels
    OUT.mkdir(parents=True, exist_ok=True)
    def entry(art):
        x = clean(art)
        f1, f2 = formants(x, EAR_SR)[:2]
        return dict(f1=bark(f1) if np.isfinite(f1) else None,
                    f2=bark(f2) if np.isfinite(f2) else None, wav=wav_b64(x))
    sets = []
    for k in ('A4', 'A3'):
        for s, a, ws in pick[k][:3]:
            sets.append(dict(name=f'{"with shift rule (E1-A4)" if k == "A4" else "screening only (E1-A3)"}'
                                  f' · seed {s}, agent {a + 1}',
                             kind=k, words=[entry(w) for w in ws]))
    hrng = np.random.default_rng(85)
    hw = []
    for n in HUMAN:
        x = klatt_token(PB_MALE[n], hrng)
        x = 0.1 * x / np.sqrt(np.mean(x ** 2))
        b1, b2 = bark(PB_MALE[n][0]), bark(PB_MALE[n][1])
        hw.append(dict(f1=b1, f2=b2, wav=wav_b64(x), label=HUMAN_LABEL[n]))
    sets.insert(0, dict(name='human vowels /i ɛ ɑ ɔ u/ (Peterson & Barney averages, Klatt synthesizer)',
                        kind='human', words=hw))
    data = dict(sets=sets, space=rb.tolist())
    page = Path('experiments/lib/vowel_compare_page.html').read_text()
    (OUT / 'index.html').write_text(page.replace('/*DATA*/null', json.dumps(data)))
    (OUT / 'summary.json').write_text(json.dumps(dict(
        formants={k: list(v[:2]) + [v[2]] for k, v in rows.items()},
        hearing={k: [list(x) for x in v] for k, v in hear_rows.items()}), indent=1, default=float))
    print(f'\nlistening page: {OUT / "index.html"}')


if __name__ == '__main__':
    main()
