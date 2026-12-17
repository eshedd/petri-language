"""
E9c, reported analysis (registered as "sound TopSim of copy 1, post hoc,
labelled"): for every copier, the sound TopSim of the source sets and the
copy-1 sets (E9e's calibrated measure: 3 reference listeners x 3 renders),
and sound fidelity: mean DTW between renders of each copy and of its source,
minus the source's own render-to-render distance.

Run:  SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m experiments.e9c_sound <e9c run dir>
"""
import experiments  # noqa: F401

import argparse
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments import e9e_sound_topsim as E9E
from experiments.lib import sound_dist as SD


def fid(args):
    key, src, cop, seedkey = args
    out = []
    for li, ear in enumerate(E9E._EARS):
        rng = np.random.default_rng([*seedkey, li])
        d = []
        for a, b in zip(src, cop):
            A_ = SD.renders(a, ear, E9E._PSD, rng, 3)
            B_ = SD.renders(b, ear, E9E._PSD, rng, 3)
            d.append(SD.cross(A_, B_, ear) - SD.within(A_, ear))
        out.append(np.mean(d))
    return key, float(np.mean(out))


def work(args):
    return E9E.set_scores(args[1:]) if args[0] == 'ts' else fid(args[1:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('run')
    ap.add_argument('--procs', type=int, default=24)
    a = ap.parse_args()
    d = json.loads((Path(a.run) / 'results.json').read_text())
    jobs = []
    for r in d['runs']:
        g0, g1 = r['gens'][0], r['gens'][1]
        srcs = g0.get('words')
        for k, ws in enumerate(g1['words']):
            base = (r['copier'], r['cond'], r['seed'], k)
            jobs.append(('ts', ('copy1',) + base, ws, (r['seed'], 7, k, len(r['copier']), r['cond'] == 'holistic')))
            if srcs is None:                                    # sources are not saved at gen 0: regenerate
                from experiments import e9s_parts as S9
                src = S9.units(S9.word_sets(r['seed'], k)[r['cond']])
                src = [[u.tolist() for u in w] for w in src]
            else:
                src = srcs[k]
            jobs.append(('fid', ('fid',) + base, src, ws, (r['seed'], 8, k, len(r['copier']), r['cond'] == 'holistic')))
    from experiments.lib.noise import speech_ltas
    from experiments.lib import seq_agent as A
    with Pool(a.procs, initializer=E9E._init, initargs=(speech_ltas(), A.load_ear())) as p:
        res = dict(p.imap_unordered(work, jobs, chunksize=2))
    cops = list(dict.fromkeys(r['copier'] for r in d['runs']))
    seeds = sorted({r['seed'] for r in d['runs']})
    out = {}
    for cp in cops:
        for cond in ('structured', 'holistic'):
            ts = [np.mean([res[('copy1', cp, cond, s, k)]['sound'] for k in range(4)]) for s in seeds]
            fd = [np.mean([res[('fid', cp, cond, s, k)] for k in range(4)]) for s in seeds]
            out[f'{cp}/{cond}'] = dict(sound_topsim=ts, sound_fidelity=fd)
            print(f'{cp:10s} {cond:10s} copy-1 sound TopSim {np.mean(ts):+.3f}   sound distance copy-source '
                  f'{np.mean(fd):+.3f}  (post hoc; E9e source: structured +0.540, holistic +0.093)')
    for cp in cops[1:]:
        x = np.array(out[f'{cp}/structured']['sound_topsim']) - np.array(out[f'{cops[0]}/structured']['sound_topsim'])
        y = np.array(out[f'{cp}/structured']['sound_fidelity']) - np.array(out[f'{cops[0]}/structured']['sound_fidelity'])
        print(f'{cp} - {cops[0]}: sound TopSim {x.mean():+.3f} ± {x.std(ddof=1) / np.sqrt(len(x)):.3f}; '
              f'sound distance {y.mean():+.3f} ± {y.std(ddof=1) / np.sqrt(len(y)):.3f}')
    (Path(a.run) / 'e9c_sound.json').write_text(json.dumps(out, default=float))


if __name__ == '__main__':
    main()
