"""
E15a: do shared sound categories emerge when what an agent hears reshapes what it
can say? (see EXPERIMENTS.md, E15a). Modelled on Oudeyer (2005).

No naming game: babble-and-listen only. AGENTS agents; each starts with K sound
prototypes at random pieces of its own single-target babble (not clustered).
Each exchange: a random speaker says a random word of 1..LMAX pieces drawn from
its prototypes (each prototype's mouth shape is the babble target whose
self-heard piece is nearest the prototype, as in lib/pieces.py); one random
listener hears it (real audio, the E6 ear), cuts it into 150 ms pieces, and
updates its prototypes. Update rules (arms):
  neigh-S / neigh-L   every prototype moves toward the heard piece by
                      RATE * exp(-d^2 / 2 sigma^2), sigma = 0.05 D or 0.15 D
                      (D: median distance between babble pieces)
  winner              only the nearest prototype moves (E11's rule)
  deaf                no updates (control)
Measures every REPORT exchanges:
  clusters   number of groups of an agent's prototypes after merging any closer
             than TAU = 0.05 D (single link); mean over agents. Starts near K.
  sounds     distinct mouth shapes among an agent's K prototypes.
  share      mean over agent pairs and prototypes of the distance to the other
             agent's nearest prototype, / the same at exchange 0 (1 = no change).
Run:  SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m experiments.e15_babble_hearing
"""
import experiments  # noqa: F401

import argparse
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments.lib import pieces as P
from experiments.lib import seq_agent as A
from experiments.lib.noise import speech_ltas

AGENTS, K, RATE = 6, 64, 0.05
RESULTS_DIR = Path('experiments/results/e15')


class Babbler:
    def __init__(self, rng, psd, ear_p):
        self.psd = psd
        self.bwords, self.ear, bfe = A.babble(rng, 1, psd, ear_p, n=1000)
        self.bvec = np.array([np.mean([P.pieces_of(f)[0] for f in fs], 0) for fs in bfe])
        self.proto = self.bvec[rng.choice(len(self.bvec), K, replace=False)].copy()
        self.motor = [None] * K
        for k in range(K):
            self._remap(k)

    def _remap(self, k):
        self.motor[k] = int(np.argmin(((self.bvec - self.proto[k]) ** 2).sum(1)))

    def say(self, rng):
        ks = rng.integers(K, size=int(rng.integers(1, A.LMAX + 1)))
        return A.produce([self.bwords[self.motor[k]][0] for k in ks], rng, self.psd)

    def hear(self, audio, rng, rule, sigma):
        if rule == 'deaf':
            return
        for p in P.pieces_of(self.ear.feat(self.ear.raw(audio, rng), rng, memory=True)):
            d2 = ((self.proto - p) ** 2).sum(1)
            if rule == 'winner':
                w = np.zeros(K)
                w[int(np.argmin(d2))] = RATE
            else:
                w = RATE * np.exp(-d2 / (2 * sigma ** 2))
            moved = np.flatnonzero(w > 1e-4)
            self.proto[moved] += w[moved, None] * (p - self.proto[moved])
            for k in moved:
                self._remap(k)


def clusters(X, tau):
    n = len(X)
    D = np.sqrt(((X[:, None] - X[None]) ** 2).sum(-1))
    parent = list(range(n))

    def f(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i, j in zip(*np.nonzero(np.triu(D < tau, 1))):
        parent[f(i)] = f(j)
    return len({f(i) for i in range(n)})


def cross(agents):
    v = []
    for a in agents:
        for b in agents:
            if a is not b:
                v.append(np.sqrt(((a.proto[:, None] - b.proto[None]) ** 2).sum(-1)).min(1).mean())
    return float(np.mean(v))


def run(job):
    seed, rule, scale, psd, ear_p, n_ex, report = job[:7]
    nn_scale = job[7] if len(job) > 7 else False
    t0 = time.time()
    rng = np.random.default_rng([seed, 150])
    agents = [Babbler(np.random.default_rng([seed, 151, i]), psd, ear_p) for i in range(AGENTS)]
    B = agents[0].bvec
    Dm = float(np.median(np.sqrt(((B[:300, None] - B[None, :300]) ** 2).sum(-1))))
    if nn_scale:                                        # E15b: widths relative to neighbour spacing
        a0 = agents[0]
        dnn = float(np.median(np.sqrt(((a0.bvec[:, None] - a0.proto[None]) ** 2).sum(-1)).min(1)))
        sigma, tau = scale * dnn, 0.5 * dnn
    else:
        dnn = float('nan')
        sigma, tau = scale * Dm, 0.05 * Dm
    c0 = cross(agents)
    prog = []

    def measure(t):
        m = dict(t=t, clusters=float(np.mean([clusters(a.proto, tau) for a in agents])),
                 sounds=float(np.mean([len(set(a.motor)) for a in agents])), share=cross(agents) / c0)
        prog.append(m)
        print(f'  {rule:6s} {scale:.2f} seed {seed} exchange {t}: clusters {m["clusters"]:.1f}/{K}, '
              f'mouth shapes {m["sounds"]:.1f}, share {m["share"]:.2f}', flush=True)
    measure(0)
    for t in range(1, n_ex + 1):
        s, h = rng.choice(AGENTS, 2, replace=False)
        agents[h].hear(agents[s].say(rng), rng, rule, sigma)
        if t % report == 0:
            measure(t)
    return dict(seed=seed, rule=rule, scale=scale, progress=prog, D=Dm, dnn=dnn, nn_scale=nn_scale, minutes=(time.time() - t0) / 60,
                proto=[a.proto.tolist() for a in agents], motor=[a.motor for a in agents])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seeds', type=int, default=4)
    ap.add_argument('--exchanges', type=int, default=20000)
    ap.add_argument('--report', type=int, default=2000)
    ap.add_argument('--procs', type=int, default=16)
    ap.add_argument('--tag', default='')
    ap.add_argument('--nn-scale', action='store_true', help='E15b: sigma = scale x median nearest-prototype distance')
    args = ap.parse_args()
    assert A.SEG_S == 0.15
    psd, ear_p = speech_ltas(), A.load_ear()
    arms = ([('neigh', 0.25), ('neigh', 0.5), ('neigh', 1.0), ('winner', 0.0), ('deaf', 0.0)] if args.nn_scale else
            [('neigh', 0.05), ('neigh', 0.15), ('winner', 0.0), ('deaf', 0.0)])
    jobs = [(s, r, c, psd, ear_p, args.exchanges, args.report, args.nn_scale) for r, c in arms for s in range(args.seeds)]
    dd = RESULTS_DIR / f'{time.strftime("%Y%m%d-%H%M%S")}{args.tag}'
    dd.mkdir(parents=True, exist_ok=True)
    runs = []
    with Pool(args.procs) as p:
        for r in p.imap_unordered(run, jobs):
            runs.append(r)
            (dd / 'results.json').write_text(json.dumps(dict(args=vars(args), runs=runs)))
    print(f'done; outputs in {dd}', flush=True)


if __name__ == '__main__':
    main()
