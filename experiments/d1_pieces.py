"""
D1 (diagnostic, exploratory; no hypotheses): before building agents that
remember words as pieces, look at the words we already have.

1. Reuse. Within one agent's lexicon, how close is each target (one held
   mouth shape: tongue index, tongue diameter, lips, velum; unit space) to
   the nearest target in the agent's OTHER words? Compared with random words
   of the same lengths (targets uniform in unit space, as babble is drawn).
   ratio < 1: targets are reused across words (an inventory of pieces);
   ratio ~ 1: every word is made of its own one-off sounds.
   Also: how many distinct sounds (clusters of targets within CLUSTER_D of
   each other, single linkage) per target, vs random.
2. Human-ness. Each target is rendered as a held vowel and its F1/F2
   measured (LPC, as E0b). A target counts as human-vowel-like if it lies
   within the 99% ellipse (log F1, log F2) of any Hillenbrand et al. (1995)
   vowel category of men or women. Also: share where no F1/F2 could be
   measured (not vowel-like). Compared with random targets.
   The microphone population's words are listed target by target.

Data: E7 (20261213-041549) and E7u (20261213-080918-uniform) runs at
lambda 0 (10 agents x 20 words), and the EM1 population (mic seed 1).

Run:  SEQ_SEG_S=0.15 python -u -m experiments.d1_pieces
"""
import experiments  # noqa: F401

import json
import pickle
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.signal import resample_poly

from experiments.lib import hillenbrand as HB
from experiments.lib import seq_agent as A
from experiments.lib import sound_dist as SD
from experiments.lib import synth as S
from experiments.lib.formants import formants

RUNS = ['experiments/results/e7/20261213-041549', 'experiments/results/e7/20261213-080918-uniform']
MIC = 'experiments/results/mic/seq-population-s1.pkl'
CLUSTER_D, N_BASE, HUMAN_AGENTS, N_RANDOM = 0.15, 50, 3, 600
NAMES = ['circle', 'square', 'triangle', 'star', 'diamond', 'cross', 'moon', 'heart']


def nn_reuse(words):
    '''Mean distance from each target to the nearest target in another word; distinct sounds per target.'''
    T = [(i, np.asarray(t)) for i, w in enumerate(words) for t in w]
    if len({i for i, _ in T}) < 2:
        return np.nan, np.nan
    d = [min(np.linalg.norm(t - u) for j, u in T if j != i) for i, t in T]
    X = np.array([t for _, t in T])
    k = len(set(fcluster(linkage(X, 'single'), CLUSTER_D, 'distance'))) if len(X) > 1 else 1
    return float(np.mean(d)), k / len(X)


def baseline(words, rng):
    lens = [len(w) for w in words]
    r = [nn_reuse([rng.random((n, 4)) for n in lens]) for _ in range(N_BASE)]
    return float(np.mean([a for a, _ in r])), float(np.mean([b for _, b in r]))


def human_model():
    cats = []
    for g in ('m', 'w'):
        toks = HB.load(g)
        for v in HB.VOWELS:
            X = np.log(np.array([t['steady'][:2] for t in toks if t['vowel'] == v]))
            cats.append((X.mean(0), np.linalg.inv(np.cov(X.T))))
    return cats


CATS = None


def f1f2(units):
    art = SD.to_word([units])[0]
    x = resample_poly(S.render(art, duration=0.3, fast_start=True), 1, 3)     # 48 -> 16 kHz (ORDER is for 16 kHz)
    return formants(x, 16000)


def human_like(f):
    if not np.all(np.isfinite(f)):
        return None
    x = np.log(np.array(f))
    return any((x - m) @ P @ (x - m) < 9.21 for m, P in CATS)


def init():
    global CATS
    CATS = human_model()


def judge(units):
    f = f1f2(units)
    return f, human_like(f)


CATS_LIST = human_model()


def main():
    rng = np.random.default_rng(7)
    lexicons, human_targets = [], []
    for d in RUNS:
        for r in json.loads((Path(d) / 'results.json').read_text())['runs']:
            if r['lam'] != 0.0:
                continue
            for ai, ag in enumerate(r['words']):
                ws = [w for w in ag if w is not None]
                lexicons.append((Path(d).name, r['seed'], ai, ws))
                if ai < HUMAN_AGENTS:
                    human_targets += [t for w in ws for t in w]
    pop = pickle.loads(Path(MIC).read_bytes())
    mic_words = [[[A.to_unit(t).tolist() for t in ag.word[o]] for o in range(len(NAMES))] for ag in pop['agents']]
    for ai, ws in enumerate(mic_words):
        lexicons.append(('mic', 1, ai, ws))
    print('1. Reuse of mouth shapes across one agent\'s words (unit space; random words of the same lengths = 1)')
    rows = {}
    for src, seed, ai, ws in lexicons:
        o, ok = nn_reuse(ws)
        b, bk = baseline(ws, rng)
        rows.setdefault(src, []).append((o / b, ok / bk, np.mean([len(w) for w in ws])))
    for src, v in rows.items():
        v = np.array(v)
        print(f'   {src:28s} agents {len(v):3d}  nearest-other-word distance ratio {v[:, 0].mean():.2f} '
              f'(range {v[:, 0].min():.2f}-{v[:, 0].max():.2f})  distinct sounds ratio {v[:, 1].mean():.2f}  '
              f'mean length {v[:, 2].mean():.1f}')
    mic_t = [t for ws in mic_words for w in ws for t in w]
    rand_t = rng.random((N_RANDOM, 4)).tolist()
    with Pool(8, initializer=init) as p:
        J_h = p.map(judge, human_targets, chunksize=20)
        J_m = p.map(judge, mic_t, chunksize=4)
        J_r = p.map(judge, rand_t, chunksize=20)

    def share(J):
        n = len(J)
        none = sum(j is None for _, j in J)
        yes = sum(j is True for _, j in J)
        return f'{yes / n:.0%} human-vowel-like, {none / n:.0%} no F1/F2 measurable (n={n})'
    print('2. Human-ness of single mouth shapes (inside the 99% ellipse of a Hillenbrand vowel, men or women)')
    print(f'   random targets      {share(J_r)}')
    print(f'   E7/E7u agent words  {share(J_h)}')
    print(f'   mic population      {share(J_m)}')
    keys = ['tongue_index', 'tongue_diameter', 'lips', 'velum']
    for nm, X in (('random', rand_t), ('agents', human_targets)):
        X = np.array(X)
        print(f'   {nm:7s} mean unit values ' + '  '.join(f'{k} {X[:, i].mean():.2f}' for i, k in enumerate(keys)))
    print('3. The microphone population\'s words (agent 0), target by target: (F1, F2) human?')
    i = 0
    for ai, ws in enumerate(mic_words):
        for o, w in enumerate(ws):
            js = J_m[i:i + len(w)]
            i += len(w)
            if ai == 0:
                print(f'   {NAMES[o]:8s} ' + '  '.join(
                    f'({f[0]:.0f},{f[1]:.0f}) {"yes" if h else ("n/a" if h is None else "NO")}'
                    if h is not None else 'no formants' for f, h in js))
    print('4. Sounds per word as a person would hear them: each target -> nearest English vowel (Hillenbrand men/women;'
          ' "?" = outside every 99% ellipse), repeats merged. Microphone population, mean over 6 agents')
    IPA = dict(iy='ee', ih='ih', ei='ay', eh='eh', ae='a', ah='ah', aw='aw', oa='oh', oo='uu', uw='oo', uh='uh', er='er')
    cats = [(v, m, P) for v, (m, P) in zip([v for _ in ('m', 'w') for v in HB.VOWELS], CATS_LIST)]

    def lab(f):
        x = np.log(np.array(f))
        d2, v = min(((x - m) @ P @ (x - m), v) for v, m, P in cats)
        return IPA[v] + ('' if d2 < 9.21 else '?')
    i, rows = 0, {}
    for ai, ws in enumerate(mic_words):
        for o, w in enumerate(ws):
            L = [lab(f) for f, _ in J_m[i:i + len(w)]]
            i += len(w)
            col = [x for k, x in enumerate(L) if k == 0 or x != L[k - 1]]
            rows.setdefault(o, []).append((len(w), len(col), '-'.join(col)))
    distinct = {}
    for o in range(len(NAMES)):
        r = rows[o]
        distinct[NAMES[o]] = r
        print(f'   {NAMES[o]:8s} targets {np.mean([a for a, _, _ in r]):.1f}  heard as {np.mean([b for _, b, _ in r]):.1f}'
              f' vowels   agents 0, 1: {r[0][2]}  |  {r[1][2]}')
    out = dict(distinct=distinct, reuse={k: np.array(v).tolist() for k, v in rows.items()},
               human=dict(random=[j for _, j in J_r], agents=[j for _, j in J_h], mic=[j for _, j in J_m]))
    Path('experiments/results/d1').mkdir(parents=True, exist_ok=True)
    Path('experiments/results/d1/results.json').write_text(json.dumps(out, default=str))


if __name__ == '__main__':
    main()
