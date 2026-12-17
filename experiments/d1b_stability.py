"""
D1b (control for D1, exploratory): is the human-vowel transcription of a word
stable when the SAME agent says it again? Each target is rendered with the
synth's motor jitter (as in every production) R times; transcriptions
(nearest English vowel per target, repeats merged) are compared:
  within  agreement between two renders of the same agent's word
  across  agreement between renders of two different agents' words for the same object
  other   agreement between two different objects' words (floor)
Agreement = 1 - normalised edit distance between the two transcriptions.
If within ~ across, D1's "agents' versions transcribe differently" is noise.

Also transcribes Ethan's EM1 recordings (LPC formants per 150 ms stretch of
his voiced segment) next to the agents' modal transcription.

Run:  SEQ_SEG_S=0.15 python -u -m experiments.d1b_stability
"""
import experiments  # noqa: F401

import json
import pickle
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from experiments import d1_pieces as D
from experiments.lib import seq_agent as A
from experiments.lib import sound_dist as SD
from experiments.lib import synth as S
from experiments.lib.formants import formants

R = 5
IPA = dict(iy='ee', ih='ih', ei='ay', eh='eh', ae='a', ah='ah', aw='aw', oa='oh', oo='uu', uw='oo', uh='uh', er='er')
CATS = [(v, m, P) for v, (m, P) in zip([v for _ in ('m', 'w') for v in D.HB.VOWELS], D.CATS_LIST)]
SESSION = Path('experiments/results/mic/seq-session-20261216-213433')


def lab(f):
    if not np.all(np.isfinite(f)):
        return '-'
    x = np.log(np.array(f))
    return IPA[min(((x - m) @ P @ (x - m), v) for v, m, P in CATS)[1]]


def collapse(L):
    return [x for k, x in enumerate(L) if k == 0 or x != L[k - 1]]


def transcribe(args):
    units, seed = args
    rng = np.random.default_rng(seed)
    out = []
    for art in SD.to_word(units):
        a = art.jittered(rng)
        x = resample_poly(S.render(a, duration=0.3, fast_start=True), 1, 3)
        out.append(lab(formants(x, 16000)))
    return collapse(out)


def agree(a, b):
    n, m = len(a), len(b)
    d = np.zeros((n + 1, m + 1))
    d[:, 0], d[0, :] = np.arange(n + 1), np.arange(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (a[i - 1] != b[j - 1]))
    return 1 - d[n, m] / max(n, m, 1)


def ethan(path):
    x, sr = sf.read(path)
    if x.ndim > 1:
        x = x.mean(1)
    x = resample_poly(x, 16000, sr) if sr != 16000 else x
    hop = int(0.02 * 16000)
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    on = np.where(rms > 0.2 * rms.max())[0]
    if not len(on):
        return []
    x = x[on[0] * hop:(on[-1] + 1) * hop]
    seg = int(0.15 * 16000)
    return collapse([lab(formants(x[i:i + seg], 16000)) for i in range(0, max(len(x) - seg // 2, 1), seg)
                     if len(x[i:i + seg]) > seg // 2])


def main():
    pop = pickle.loads(Path(D.MIC).read_bytes())
    W = [[[A.to_unit(t).tolist() for t in ag.word[o]] for o in range(8)] for ag in pop['agents']]
    jobs = [(W[a][o], [a, o, r]) for a in range(len(W)) for o in range(8) for r in range(R)]
    with Pool(8) as p:
        T = p.map(transcribe, jobs, chunksize=4)
    T = {(a, o, r): t for (_, (a, o, r)), t in zip(jobs, T)}
    nA = len(W)
    print('Transcription agreement (1 = identical), mean over pairs:')
    res = {}
    for o, nm in enumerate(D.NAMES):
        within = np.mean([agree(T[(a, o, r)], T[(a, o, r2)]) for a in range(nA) for r, r2 in combinations(range(R), 2)])
        across = np.mean([agree(T[(a, o, r)], T[(b, o, r2)]) for a, b in combinations(range(nA), 2)
                          for r in range(R) for r2 in range(R)])
        other = np.mean([agree(T[(a, o, r)], T[(b, o2, r)]) for a in range(nA) for b in range(nA)
                         for o2 in range(8) if o2 != o for r in range(2)])
        res[nm] = (within, across, other)
        print(f'   {nm:8s} same agent {within:.2f}   different agents {across:.2f}   different objects {other:.2f}')
    v = np.array(list(res.values()))
    print(f'   mean     same agent {v[:, 0].mean():.2f}   different agents {v[:, 1].mean():.2f}   '
          f'different objects {v[:, 2].mean():.2f}')
    print("Ethan's EM1 recordings (untaught, after teaching), transcribed per 150 ms, vs the agents' renders:")
    log = [json.loads(l) for l in (SESSION / 'log.jsonl').read_text().splitlines()]
    sp = [(i, r) for i, r in enumerate(log) if r['mode'] == 'speak']
    last_t = max(i for i, r in sp if r['teach'])
    eth = {}
    for i, r in sp:
        if r['obj'] is not None and not r['teach']:
            eth.setdefault(r['obj'], []).append((i > last_t, ethan(SESSION / r['file'])))
    out = dict(agreement=res, ethan={})
    for o, nm in enumerate(D.NAMES):
        mine = [t for _, t in eth.get(o, [])]
        ag = [T[(a, o, 0)] for a in range(nA)]
        a_e = np.mean([agree(m, t) for m in mine for t in ag]) if mine else np.nan
        print(f'   {nm:8s} Ethan e.g. {"-".join(mine[0]) if mine else "":20s} {"-".join(mine[-1]) if mine else "":20s} '
              f'agents e.g. {"-".join(ag[0]):18s} agreement Ethan-agents {a_e:.2f}')
        out['ethan'][nm] = dict(ethan=mine, agents=ag, agree=a_e)
    Path('experiments/results/d1/d1b.json').write_text(json.dumps(out, default=float))


if __name__ == '__main__':
    main()
