"""
Render E8 founders' and descendants' words for listening.

For each object: the population's typical word (medoid over agents in unit
articulation space) at T0 (founders), T1 and T2, each played clean (no
noise, no jitter), 0.4 s apart, then 1.2 s before the next object.

Run:  python -m experiments.e8_listen RESULTS_DIR SEED [SEED ...] [--cond turnover]
"""
import experiments  # noqa: F401

import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf

from experiments.lib import seq_agent as A
from experiments.lib.synth import SAMPLE_RATE, render_sequence

GAP, OBJ_GAP = 0.4, 1.2


def medoid(ws):
    ws = [np.array(w) for w in ws if w is not None]
    same = [w for w in ws if len(w) == len(ws[0])] if len({len(w) for w in ws}) > 1 else ws
    X = np.array([w.ravel() for w in same])
    return same[int(np.argmin(((X[:, None] - X[None]) ** 2).sum(-1).sum(1)))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('results')
    ap.add_argument('seeds', type=int, nargs='+')
    ap.add_argument('--cond', default='turnover')
    args = ap.parse_args()
    d = json.loads((Path(args.results) / 'results.json').read_text())
    like = A.random_word(np.random.default_rng(0), 1)[0]
    for seed in args.seeds:
        r = next(r for r in d['runs'] if r['seed'] == seed and r['cond'] == args.cond)
        n_obj = len(r['checks'][0]['words'][0])
        parts, notes = [], []
        for o in range(n_obj):
            for c in r['checks']:
                u = medoid([ag[o] for ag in c['words']])
                word = [A.from_unit(t, like) for t in u]
                seg = (A.SEG_S or A.WORD_S / len(word))
                parts += [render_sequence(word, segment=[seg] * len(word), seed=0),
                          np.zeros(int(GAP * SAMPLE_RATE))]
                notes.append(f'object {o + 1}, T{c["turnover"]}')
            parts.append(np.zeros(int(OBJ_GAP * SAMPLE_RATE)))
        x = np.concatenate(parts)
        x = 0.9 * x / np.max(np.abs(x))
        out = Path(args.results) / f'listen-{args.cond}-seed{seed}.wav'
        sf.write(out, x, SAMPLE_RATE)
        print(f'{out}  ({len(x) / SAMPLE_RATE:.0f} s; order: ' + '; '.join(notes) + ')')


if __name__ == '__main__':
    main()
