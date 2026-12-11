"""
E4 word family trees: an interactive page built from the logs of a saved E4
run (no new simulation).

For every seed, condition and object:
  - drift view: the population word (median F1/F2 over agents) at every
    generation end, with each agent's word at the selected generation; the
    representative word (agent word nearest the median) is playable
  - family tree: every agent as a node in the row of the generation it joined,
    placed at its word's F2 for that object; an edge from the speaker it heard
    that word from most during its listening period

Run:  arch -arm64 .venv/bin/python -u -m experiments.e4_tree [RESULTS_JSON]
"""
import experiments  # noqa: F401  (pins BLAS threads)

import base64
import io
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf

from experiments.lib.ear import EAR_SR, to_ear_rate
from experiments.lib.synth import SAMPLE_RATE, Articulation, render

OUT = Path('experiments/results/e4/tree')
PAGE = Path('experiments/lib/e4_tree_page.html')


def num(x):
    return None if x is None or not np.isfinite(x) else round(float(x), 3)


def clip(art):
    x = to_ear_rate(render(Articulation(**art), duration=0.5), SAMPLE_RATE, EAR_SR)
    x = 0.1 * x / np.sqrt(np.mean(x ** 2))
    buf = io.BytesIO()
    sf.write(buf, x.astype(np.float32), EAR_SR, format='WAV', subtype='PCM_16')
    return base64.b64encode(buf.getvalue()).decode()


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else max(
        Path('experiments/results/e4').glob('*-registered/results.json'))
    runs = json.load(open(path))['runs']
    data, jobs = [], []
    for r in sorted(runs, key=lambda r: (r['cond'], r['seed'])):
        gens = []
        for g in r['generations']:
            words = [[None if w is None else dict(uid=w['uid'], f1=num(w['f1']), f2=num(w['f2']))
                      for w in row] for row in g['words']]
            reps = []
            for o, (m1, m2) in enumerate(g['pop']):
                best, bd = None, np.inf
                for row in g['words']:
                    w = row[o]
                    if w is None or num(w['f1']) is None or num(m1) is None:
                        continue
                    d = np.hypot(w['f1'] - m1, w['f2'] - m2)
                    if d < bd:
                        best, bd = w, d
                reps.append(None if best is None else len(jobs))
                if best is not None:
                    jobs.append(best['art'])
            gens.append(dict(pop=[[num(a), num(b)] for a, b in g['pop']], words=words,
                             test=round(g['test'], 3), rep=reps))
        lineage = [dict(gen=l['gen'], uid=l['uid'], replaced=l['replaced'],
                        teacher=[int(max(h, key=h.get)) if h else None for h in l['heard_from']],
                        heard=[{int(k): v for k, v in h.items()} for h in l['heard_from']])
                   for l in r['lineage']]
        data.append(dict(seed=r['seed'], cond=r['cond'], gens=gens, lineage=lineage))
    print(f'rendering {len(jobs)} representative words...', flush=True)
    with Pool() as pool:
        clips = pool.map(clip, jobs, chunksize=4)
    OUT.mkdir(parents=True, exist_ok=True)
    page = PAGE.read_text().replace('/*DATA*/null', json.dumps(dict(runs=data, clips=clips)))
    (OUT / 'index.html').write_text(page)
    print(f'page: {OUT / "index.html"} ({len(page) / 1e6:.1f} MB)')


if __name__ == '__main__':
    main()
