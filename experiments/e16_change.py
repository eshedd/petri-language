"""
E16a: how does an invented spoken language change over generations? (see EXPERIMENTS.md, E16a)

Population: AGENTS pieces agents (lib/pieces.py, K = 8 learned sound categories,
built in; logged assumption after E13-E15). OBJECTS equally frequent objects.
Founding FOUND games, then every EVERY games the oldest agent is replaced by a
newborn (fresh categories from its own babble) that only listens for QUIET games.
TURNOVERS full turnovers.

Logged (for the etymology and the analysis, e16_analysis.py):
  events     every change of any agent's word: (game, agent uid, object, old, new, cause)
             cause: 'invent' (said an object it had no word for) or 'copy' (re-copy
             from memory: refresh or after a misunderstanding)
  snapshots  every SNAP games: each agent's uid, birth game, words (category strings),
             and each category's mouth shape (unit 4D target)
Progress every turnover: recent success; drift = mean over agents and objects of the
DTW distance (unit mouth shapes) between the agent's word now and the founders' words
for the same object (mean over founders), as E8f's drift.
"""
import experiments  # noqa: F401

import argparse
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments import e6_moving_naming as E6
from experiments.e9_features import word_dist
from experiments.lib import pieces as P
from experiments.lib import seq_agent as A
from experiments.lib.noise import speech_ltas

AGENTS, OBJECTS, K = 6, 12, 8
FOUND, EVERY, QUIET, TURNOVERS, SNAP = 3000, 300, 100, 10, 600
RESULTS_DIR = Path('experiments/results/e16')


class LogAgent(P.PieceAgent):
    def __init__(self, rng, psd, ear_p, uid, born, log, clock):
        super().__init__(rng, psd, ear_p, K)
        self.uid, self.born, self.log, self.clock = uid, born, log, clock

    def _set(self, o, new, cause):
        old = self.word[o]
        if new != old:
            self.log.append((self.clock[0], self.uid, o, None if old is None else list(old), list(new), cause))
        self.word[o] = new

    def say(self, o, rng):
        if self.word[o] is None:
            self._set(o, tuple(int(k) for k in rng.integers(self.K, size=int(rng.integers(1, A.LMAX + 1)))), 'invent')
        return self.articulate(o)

    def _copy(self, o):
        if self.mem[o]:
            self._set(o, P.medoid(list(self.mem[o])[-E6.TARGET_LAST:]), 'copy')


def snapshot(agents, g):
    return dict(game=g, agents=[dict(uid=a.uid, born=a.born,
                                     words=[None if w is None else list(w) for w in a.word],
                                     motor=[A.to_unit(m).tolist() for m in a.motor]) for a in agents])


def run(job):
    seed, psd, ear_p, found, every, quiet, turnovers = job
    E6.OBJECTS, E6.AGENTS = OBJECTS, AGENTS
    t0 = time.time()
    rng = np.random.default_rng([seed, 170])
    log, clock = [], [0]

    def newborn(uid, born):
        return LogAgent(np.random.default_rng([seed, 171, uid]), psd, ear_p, uid, born, log, clock)
    agents = [newborn(i, 0) for i in range(AGENTS)]
    nb = AGENTS
    snaps, ok, prog = [], [], []
    founders = None
    total = found + turnovers * AGENTS * every
    for g in range(total + 1):
        clock[0] = g
        if g % SNAP == 0 or g == total:
            snaps.append(snapshot(agents, g))
        if g == found:
            founders = [[a.units(o) for o in range(OBJECTS)] for a in agents]
            ref = []                                    # per object: median distance between founders' versions
            for o in range(OBJECTS):
                fs = [f[o] for f in founders if f[o]]
                ref.append(float(np.median([word_dist(fs[i], fs[j]) for i in range(len(fs))
                                            for j in range(i + 1, len(fs))])) if len(fs) > 1 else 0.0)
        if g >= found and (g - found) % (AGENTS * every) == 0:
            T = (g - found) // (AGENTS * every)
            dr, ch = [], []
            for a in agents:
                for o in range(OBJECTS):
                    u = a.units(o)
                    fs = [f[o] for f in founders if f[o]]
                    if u and fs:
                        d = [word_dist(u, f) for f in fs]
                        dr.append(np.mean(d))
                        ch.append(min(d) > ref[o])          # changed: farther from every founder than founders differ
            prog.append(dict(turnover=T, game=g, success=float(np.mean(ok[-2000:])), drift=float(np.mean(dr)),
                             changed=float(np.mean(ch)), changes=len(log)))
            print(f'  seed {seed} turnover {T} (game {g}): understood {prog[-1]["success"]:.0%}, '
                  f'drift from founders {prog[-1]["drift"]:.3f}, changed words {prog[-1]["changed"]:.0%}, '
                  f'word changes logged {len(log)}', flush=True)
        if g == total:
            break
        if g >= found and (g - found) % every == 0 and g > found:
            i = int(np.argmin([a.born for a in agents]))
            agents[i] = newborn(nb, g)
            nb += 1
        listening = {i for i in range(AGENTS) if agents[i].born > 0 and g - agents[i].born < quiet}
        speakers = [i for i in range(AGENTS) if i not in listening]
        s = int(rng.choice(speakers))
        h = int(rng.choice([i for i in range(AGENTS) if i != s]))
        o = int(rng.integers(OBJECTS))
        raw = agents[h].ear.raw(agents[s].speak(o, rng), rng)
        guess = agents[h].recognize(agents[h].ear.feat(raw), rng)
        ok.append(guess == o)
        if guess != o:
            agents[s].failed(o, guess, rng)
        agents[h].store(o, raw, rng, s)
    return dict(seed=seed, progress=prog, events=log, founder_ref=ref, snapshots=snaps, minutes=(time.time() - t0) / 60)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seeds', type=int, default=4)
    ap.add_argument('--turnovers', type=int, default=TURNOVERS)
    ap.add_argument('--procs', type=int, default=4)
    ap.add_argument('--quick', action='store_true')
    ap.add_argument('--tag', default='')
    args = ap.parse_args()
    assert A.SEG_S == 0.15
    psd, ear_p = speech_ltas(), A.load_ear()
    found, every, quiet = (200, 20, 10) if args.quick else (FOUND, EVERY, QUIET)
    jobs = [(s, psd, ear_p, found, every, quiet, 1 if args.quick else args.turnovers) for s in range(args.seeds)]
    dd = RESULTS_DIR / f'{time.strftime("%Y%m%d-%H%M%S")}{args.tag}{"-quick" if args.quick else ""}'
    dd.mkdir(parents=True, exist_ok=True)
    runs = []
    with Pool(args.procs) as p:
        for r in p.imap_unordered(run, jobs):
            runs.append(r)
            print(f'seed {r["seed"]} finished ({r["minutes"]:.0f} min)', flush=True)
            (dd / 'results.json').write_text(json.dumps(dict(args=vars(args), runs=runs), default=float))
    print(f'done; outputs in {dd}', flush=True)


if __name__ == '__main__':
    main()
