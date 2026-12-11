"""
E4: Do words drift without communication breaking? (see EXPERIMENTS.md, E4)

E1-A4 rules, 10 agents, 5 objects, +5 dB SSN, A4 ear.
  Generation 0: an E1-A4 population after 10,000 games (one per seed, shared
                by the three conditions so they are paired exactly).
  Turnover:     every R games a newborn is created. It builds its babble
                self-model, then overhears every game (stores the speaker's
                token with the revealed object, through its own ear) until it
                holds B tokens of every object. Then it joins and the oldest
                agent leaves. The next newborn is created R games after the
                previous one was (or when it joins, if later).
                10 replacements = one generation.
  Conditions:   bottleneck (B=10), full (B=40), none (no turnover; same games)
  Measures:     population word per object = median F1/F2 (bark) of agents'
                words from clean renders (F1 > 9 bark excluded as misreads);
                drift from generation 0; test success at each generation end.
  Etymology log: every agent's word per object at every generation end, and
                for every newborn the speakers whose tokens filled its memory.

Run:  arch -arm64 .venv/bin/python -u -m experiments.e4_drift
      --quick: 1 seed, 1 generation, short gen 0 (timing/smoke test)
"""
import experiments  # noqa: F401  (pins BLAS threads)

import argparse
import json
import pickle
import time
from collections import Counter
from dataclasses import asdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import experiments.e1_naming_game as E
from experiments.lib.ear import EAR_SR, to_ear_rate
from experiments.lib.formants import formants
from experiments.lib.noise import speech_ltas
from experiments.lib.synth import SAMPLE_RATE, render

N_AGENTS, N_OBJECTS = 10, 5
GEN0_GAMES = 10_000
R = 300
GENERATIONS = 6
CONDITIONS = {'bottleneck': 10, 'full': 40, 'none': None}
SEEDS = range(50, 56)
F1_MAX_BARK = 9.0
SUCCESS_BAR = 0.70
RATE_BAR = 0.6
RESULTS_DIR = Path('experiments/results/e4')


def bark(f):
    return 26.81 * f / (1960 + f) - 0.53


_fcache = {}


def word_formants(art):
    key = tuple(sorted(asdict(art).items()))
    if key not in _fcache:
        x = to_ear_rate(render(art, duration=0.6), SAMPLE_RATE, EAR_SR)
        f1, f2 = formants(0.1 * x / np.sqrt(np.mean(x ** 2)), EAR_SR)[:2]
        b = (bark(f1), bark(f2)) if np.isfinite(f1) and np.isfinite(f2) else (np.nan, np.nan)
        _fcache[key] = b if b[0] <= F1_MAX_BARK else (np.nan, np.nan)
    return _fcache[key]


def snapshot(agents):
    '''Every agent's word per object (articulation + bark) and population words.'''
    words, pop = [], []
    for a in agents:
        row = []
        for w in a.word:
            if w is None:
                row.append(None)
            else:
                f1, f2 = word_formants(a.rep[w])
                row.append(dict(uid=a.uid, art=asdict(a.rep[w]), f1=f1, f2=f2))
        words.append(row)
    for o in range(N_OBJECTS):
        pts = np.array([[r[o]['f1'], r[o]['f2']] for r in words
                        if r[o] is not None and np.isfinite(r[o]['f1'])])
        pop.append(np.median(pts, 0).tolist() if len(pts) else [np.nan, np.nan])
    return words, pop


class World:
    def __init__(self, seed, psd):
        self.rng = np.random.default_rng([seed, 90])
        self.channel = E.Channel(psd)
        self.next_uid = 0
        self.agents = [self.newborn() for _ in range(N_AGENTS)]

    def newborn(self):
        a = E.Agent(self.rng, N_OBJECTS, self.channel)
        a.uid, self.next_uid = self.next_uid, self.next_uid + 1
        a.heard_from = [Counter() for _ in range(N_OBJECTS)]
        return a

    def game(self, listener=None):
        rng, ag = self.rng, self.agents
        s, h = rng.choice(len(ag), 2, replace=False)
        obj = int(rng.integers(N_OBJECTS))
        audio = ag[s].speak(obj, rng)
        p = self.channel.hear(audio, rng)
        guess = ag[h].recognize(p, rng)
        ok = guess == obj
        if not ok:
            ag[s].failed(obj, rng, guess)
        ag[h].store(obj, p)
        if listener is not None and listener.n[obj] < listener.B:
            listener.store(obj, self.channel.hear(audio, rng))
            listener.heard_from[obj][ag[s].uid] += 1
        return ok


def build_gen0(job):
    seed, psd, games, prog_path = job
    E.DESIGN, E.P_REINVENT, E.FAST = 'a4', 0.0, False
    prog = E.Progress(prog_path, games + N_AGENTS * 100)
    w = World(seed, psd)
    prog.write(N_AGENTS * 100)
    for g in range(games):
        w.game()
        if g % 500 == 0:
            prog.write(N_AGENTS * 100 + g)
    prog.write(games + N_AGENTS * 100)
    return seed, pickle.dumps(w)


def run(job):
    seed, cond, blob, generations, prog_path = job
    E.DESIGN, E.P_REINVENT, E.FAST = 'a4', 0.0, False
    w = pickle.loads(blob)
    w.rng = np.random.default_rng([seed, 91, list(CONDITIONS).index(cond)])
    B = CONDITIONS[cond]
    per_gen = N_AGENTS * R
    prog = E.Progress(prog_path, generations * (per_gen + 600))
    t0 = time.time()

    def measure():
        words, pop = snapshot(w.agents)
        succ = E.test(w.agents, w.channel, w.rng, N_OBJECTS)
        return dict(words=words, pop=pop, test=float(np.nanmean(succ)),
                    per_object=np.nanmean(succ, axis=(0, 1)).tolist())

    gens = [measure()]
    lineage, game_count, success = [], 0, []
    for gen in range(generations):
        if B is None:                                   # no turnover
            for _ in range(per_gen):
                success.append(w.game())
                game_count += 1
                if game_count % 500 == 0:
                    prog.write(gen * 600 + game_count)
        else:
            for _ in range(N_AGENTS):
                nb = w.newborn()
                nb.B = B
                listened, since = 0, 0
                while True:
                    done = all(nb.n[o] >= B for o in range(N_OBJECTS))
                    if done and since >= R:
                        break
                    success.append(w.game(listener=None if done else nb))
                    game_count += 1
                    since += 1
                    if not done:
                        listened += 1
                    elif nb not in w.agents:            # joins; the oldest leaves
                        oldest = min(range(len(w.agents)), key=lambda i: w.agents[i].uid)
                        left = w.agents.pop(oldest).uid
                        w.agents.append(nb)
                        lineage.append(dict(gen=gen + 1, uid=nb.uid, replaced=left,
                                            listened_games=listened,
                                            heard_from=[dict(c) for c in nb.heard_from]))
                    if game_count % 500 == 0:
                        prog.write(gen * 600 + game_count)
                if nb not in w.agents:                  # B reached exactly at the end
                    oldest = min(range(len(w.agents)), key=lambda i: w.agents[i].uid)
                    w.agents.pop(oldest)
                    w.agents.append(nb)
        gens.append(measure())
        prog.write((gen + 1) * 600 + game_count)
    return dict(seed=seed, cond=cond, B=B, generations=gens, lineage=lineage,
                games=game_count, success=np.array(success, float).tolist(),
                elapsed_s=time.time() - t0)


def analyse(res, generations):
    out = {}
    for cond in CONDITIONS:
        rs = sorted([r for r in res if r['cond'] == cond], key=lambda r: r['seed'])
        drift, rate, tests = [], [], []
        for r in rs:
            P = np.array([g['pop'] for g in r['generations']])   # gen, obj, 2
            d_end = np.linalg.norm(P[-1] - P[0], axis=1)
            steps = np.linalg.norm(np.diff(P, axis=0), axis=2)   # gen-1, obj
            drift.append(float(np.nanmean(d_end)))
            rate.append(float(np.nanmedian(steps)))
            tests.append([g['test'] for g in r['generations']])
        out[cond] = dict(seeds=[r['seed'] for r in rs], drift=drift, rate=rate, tests=tests)
    return out


def verdicts(a):
    def paired(x, y):
        d = np.array(a[x]['drift']) - np.array(a[y]['drift'])
        se = d.std(ddof=1) / np.sqrt(len(d)) if len(d) > 1 else np.inf
        return float(d.mean()), float(se), bool(d.mean() > 2 * se)
    v = {}
    v['H4a'] = paired('bottleneck', 'none')
    v['H4b'] = paired('bottleneck', 'full')
    T = np.array(a['bottleneck']['tests'])                    # seed, gen
    gen_means = T[:, 1:].mean(0)
    v['H4c'] = (gen_means.tolist(), bool(np.all(gen_means >= SUCCESS_BAR)))
    med = float(np.median(a['bottleneck']['rate']))
    v['H4d'] = (med, bool(med <= RATE_BAR))
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--quick', action='store_true')
    args = ap.parse_args()
    t0 = time.time()
    seeds = [SEEDS[0]] if args.quick else list(SEEDS)
    gen0 = 1000 if args.quick else GEN0_GAMES
    gens = 1 if args.quick else GENERATIONS
    stamp = time.strftime('%Y%m%d-%H%M%S')
    prog_dir = RESULTS_DIR / '_progress' / stamp
    prog_dir.mkdir(parents=True, exist_ok=True)
    print(f'progress: arch -arm64 .venv/bin/python -m experiments.progress  ({prog_dir})', flush=True)
    n_jobs = len(seeds) * (1 + len(CONDITIONS))
    (prog_dir / 'meta.json').write_text(json.dumps(dict(
        start=time.time(), n_jobs=n_jobs,
        total_units=len(seeds) * ((gen0 + N_AGENTS * 100)
                                  + len(CONDITIONS) * gens * (N_AGENTS * R + 600)))))
    psd = speech_ltas()
    with Pool() as pool:
        worlds = dict(pool.map(build_gen0, [(s, psd, gen0, prog_dir / f'gen0-s{s}.txt')
                                            for s in seeds], chunksize=1))
        print(f'generation 0 built ({time.time() - t0:.0f}s)', flush=True)
        jobs = [(s, c, worlds[s], gens, prog_dir / f'{c}-s{s}.txt')
                for c in CONDITIONS for s in seeds]
        res = []
        for r in pool.imap_unordered(run, jobs):
            res.append(r)
            print(f'  [{len(res)}/{len(jobs)}] {r["cond"]} seed {r["seed"]}: '
                  f'tests {[round(g["test"], 2) for g in r["generations"]]}  '
                  f'{r["elapsed_s"] / 60:.1f} min', flush=True)
    a = analyse(res, gens)
    tag = 'quick' if args.quick else 'registered'
    out = RESULTS_DIR / f'{stamp}-{tag}'
    out.mkdir(parents=True, exist_ok=True)
    note = '  [QUICK SMOKE TEST: NOT A RESULT]' if args.quick else ''
    print(f'\ndone in {(time.time() - t0) / 60:.1f} min{note}')
    for c, d in a.items():
        print(f'{c:10s}: drift after {gens} gen {np.mean(d["drift"]):.2f} bark '
              f'(per seed {[round(x, 2) for x in d["drift"]]}), '
              f'median per-gen step {np.median(d["rate"]):.2f} bark, '
              f'final test {np.mean([t[-1] for t in d["tests"]]):.1%}')
    v = None
    if len(seeds) > 1:
        v = verdicts(a)
        print(f'H4a bottleneck - none : {v["H4a"][0]:+.2f} ± {v["H4a"][1]:.2f} -> '
              f'{"SUPPORTED" if v["H4a"][2] else "FALSIFIED"}')
        print(f'H4b bottleneck - full : {v["H4b"][0]:+.2f} ± {v["H4b"][1]:.2f} -> '
              f'{"SUPPORTED" if v["H4b"][2] else "FALSIFIED"}')
        print(f'H4c success per generation {[round(x, 3) for x in v["H4c"][0]]} -> '
              f'{"SUPPORTED" if v["H4c"][1] else "FALSIFIED"}')
        print(f'H4d median per-gen drift {v["H4d"][0]:.2f} bark (≤ {RATE_BAR}) -> '
              f'{"SUPPORTED" if v["H4d"][1] else "FALSIFIED"} (secondary)')
    (out / 'results.json').write_text(json.dumps(dict(
        runs=res, analysis=a, verdicts=v, seeds=seeds, quick=args.quick,
        elapsed_s=time.time() - t0), default=float))
    print(f'outputs in {out}')


if __name__ == '__main__':
    main()
