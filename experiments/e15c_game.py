"""
E15c: can communication hold a sound inventory that hearing-shapes-speaking would
otherwise merge? (see EXPERIMENTS.md, E15c)

Agents: lib/pieces.PieceAgent machinery (words remembered as strings of sound
labels, edit-distance recognition, medoid copy), but with E15b's sound learning:
K = 64 prototypes started at random pieces of the agent's own babble (no k-means),
and every stored piece pulls all prototypes by RATE * exp(-d^2 / 2 sigma^2),
sigma = scale * d_nn (median distance from a babble piece to its nearest
prototype). Each prototype's mouth shape follows its sound (as E11/E15b).
Arms:
  all       prototypes learn from every stored word (E15b's rule, now in the game)
  success   prototypes learn only from words the listener understood (Tupper 2014:
            misheard tokens are discarded from sound learning; the word is still
            stored in memory)
  pieces    E11 agents (K = 8, k-means start, nearest-only update), reference
Game: E13's (6 agents, 8 equally frequent objects); the listener knows after each
game whether it understood (as the speaker does in every earlier game).
Measures every REPORT games: recent success; clusters (prototypes merged if closer
than 0.5 d_nn); sounds used in words (distinct clusters); share (as E15b).
End: test success (E13's test), clusters, sounds used, share, D1b agreement.
"""
import experiments  # noqa: F401

import argparse
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments import e6_moving_naming as E6
from experiments.e15_babble_hearing import clusters, cross
from experiments.lib import pieces as P
from experiments.lib import seq_agent as A
from experiments.lib.noise import speech_ltas

AGENTS, OBJECTS, K, RATE = 6, 8, 64, 0.05
RESULTS_DIR = Path('experiments/results/e15c')


class HearAgent(P.PieceAgent):
    def __init__(self, rng, psd, ear_p, scale, rule):
        self.psd, self.K, self.rule = psd, K, rule
        self.bwords, self.ear, bfe = A.babble(rng, 1, psd, ear_p, n=1000)
        self.bvec = np.array([np.mean([P.pieces_of(f)[0] for f in fs], 0) for fs in bfe])
        self.proto = self.bvec[rng.choice(len(self.bvec), K, replace=False)].copy()
        self.dnn = float(np.median(np.sqrt(((self.bvec[:, None] - self.proto[None]) ** 2).sum(-1)).min(1)))
        self.sigma = scale * self.dnn
        self.motor = [None] * K
        self._remap_all(np.arange(K))
        self.word = [None] * E6.OBJECTS
        self.mem = [P.deque(maxlen=E6.MEMORY) for _ in range(E6.OBJECTS)]
        self.stores = np.zeros(E6.OBJECTS, int)
        self.understood = True
        self.expect = None                              # E15d: listener's own word for the heard object

    def store(self, o, raw, rng, speaker=-1):
        self.expect = self.word[o]
        super().store(o, raw, rng, speaker)

    def _remap_all(self, ks):
        i = ((self.bvec[None] - self.proto[ks][:, None]) ** 2).sum(-1).argmin(1)
        for k, j in zip(ks, i):
            self.motor[k] = self.bwords[int(j)][0]

    def label(self, x, learn=False):
        s = []
        pcs = P.pieces_of(x)
        for i, p in enumerate(pcs):
            d2 = ((self.proto - p) ** 2).sum(1)
            s.append(int(np.argmin(d2)))
            if self.rule == 'tupper':                   # E15d: learn only sounds heard as the listener's own category
                ok = (learn and self.understood and self.expect is not None and len(self.expect) == len(pcs)
                      and self.expect[i] == s[-1])
            else:
                ok = learn and (self.rule == 'all' or self.understood)
            if ok:
                w = RATE * np.exp(-d2 / (2 * self.sigma ** 2))
                moved = np.flatnonzero(w > 1e-4)
                if len(moved):
                    self.proto[moved] += w[moved, None] * (p - self.proto[moved])
                    self._remap_all(moved)
        return tuple(s)


def make(arm, scale, r, psd, ear_p):
    if arm == 'pieces':
        ag = P.PieceAgent(r, psd, ear_p, 8)
        ag.dnn = float(np.median(np.sqrt(((ag.bvec[:, None] - ag.proto[None]) ** 2).sum(-1)).min(1)))
        return ag
    return HearAgent(r, psd, ear_p, scale, arm)


def used(ag, tau):
    '''Distinct sound clusters used in the agent's current words.'''
    ks = sorted({k for w in ag.word if w for k in w})
    if not ks:
        return 0
    return clusters(ag.proto[ks], tau)


def run(job):
    seed, arm, scale, psd, ear_p, games, report = job
    E6.OBJECTS, E6.AGENTS = OBJECTS, AGENTS
    t0 = time.time()
    rng = np.random.default_rng([seed, 160])
    agents = [make(arm, scale, np.random.default_rng([seed, 161, i]), psd, ear_p) for i in range(AGENTS)]
    tau = 0.5 * agents[0].dnn
    c0 = cross(agents)
    ok, prog = [], []

    def measure(g):
        m = dict(game=g, success=float(np.mean(ok[-report:])) if ok else float('nan'),
                 clusters=float(np.mean([clusters(a.proto, tau) for a in agents])),
                 used=float(np.mean([used(a, tau) for a in agents])), share=cross(agents) / c0)
        prog.append(m)
        print(f'  {arm:7s} {scale:.2f} seed {seed} game {g}: understood {m["success"]:.0%}, clusters '
              f'{m["clusters"]:.1f}, sounds used {m["used"]:.1f}, share {m["share"]:.2f}', flush=True)
    for g in range(1, games + 1):
        s, h = rng.choice(AGENTS, 2, replace=False)
        o = int(rng.integers(OBJECTS))
        raw = agents[h].ear.raw(agents[s].speak(o, rng), rng)
        guess = agents[h].recognize(agents[h].ear.feat(raw), rng)
        ok.append(guess == o)
        if guess != o:
            agents[s].failed(o, guess, rng)
        agents[h].understood = bool(guess == o)
        agents[h].store(o, raw, rng, int(s))
        if g % report == 0:
            measure(g)
    trng = np.random.default_rng([seed, 162])
    succ = []
    for si, sp in enumerate(agents):
        for o in range(OBJECTS):
            if sp.word[o] is None:
                continue
            toks = [sp.speak(o, trng) for _ in range(E6.TEST_TOKENS)]
            for hi, hr in enumerate(agents):
                if hi != si:
                    succ.append(np.mean([hr.recognize(hr.ear.feat(hr.ear.raw(a, trng)), trng) == o for a in toks]))
    return dict(seed=seed, arm=arm, scale=scale, test_success=float(np.mean(succ)), progress=prog,
                words=[[ag.units(o) for o in range(OBJECTS)] for ag in agents], minutes=(time.time() - t0) / 60)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seeds', type=int, default=4)
    ap.add_argument('--games', type=int, default=4000)
    ap.add_argument('--report', type=int, default=500)
    ap.add_argument('--procs', type=int, default=16)
    ap.add_argument('--tag', default='')
    ap.add_argument('--arms', nargs='+', default=None, help='E15d: e.g. success:0.7 tupper:1.0')
    args = ap.parse_args()
    assert A.SEG_S == 0.15
    psd, ear_p = speech_ltas(), A.load_ear()
    arms = ([(a.split(':')[0], float(a.split(':')[1])) for a in args.arms] if args.arms else
            [('all', 1.0), ('success', 1.0), ('success', 0.7), ('pieces', 0.0)])
    jobs = [(s, a, c, psd, ear_p, args.games, args.report) for a, c in arms for s in range(args.seeds)]
    dd = RESULTS_DIR / f'{time.strftime("%Y%m%d-%H%M%S")}{args.tag}'
    dd.mkdir(parents=True, exist_ok=True)
    runs = []
    with Pool(args.procs) as p:
        for r in p.imap_unordered(run, jobs):
            runs.append(r)
            print(f'{r["arm"]} {r["scale"]} seed {r["seed"]}: test {r["test_success"]:.1%} ({r["minutes"]:.0f} min)',
                  flush=True)
            (dd / 'results.json').write_text(json.dumps(dict(args=vars(args), runs=runs), default=float))
    print(f'done; outputs in {dd}', flush=True)


if __name__ == '__main__':
    main()
