"""
E13: do shared sound categories emerge without being built in? (see EXPERIMENTS.md, E13)

Naming game, small world (6 agents, 8 equally frequent objects, GAMES games;
the EM1 population's setting). Arms:
  whole     E7 agents at lambda 0 (whole-recording memory, babble-lookup copy): today's agents
  entrench  the same, plus one production habit (exemplar entrenchment over the agent's own
            sound space; Pierrehumbert 2001, Wedel 2006): whenever the agent settles on a word
            (re-copy after storing, or after a misunderstanding), each of its targets moves a
            fraction BETA toward the mean of the targets in the agent's OTHER words that lie
            within RADIUS of it (unit articulatory space). Nothing else changes.
  pieces    E11 agents (K = 8 built-in categories), for reference.
Measures (end of the run): test success (every speaker x listener x object, 5 tokens);
D1 reuse (nearest target in another word of the same agent, vs random words of the same
lengths = 1; and distinct sounds per target, vs random); D1b transcription agreement between
agents' versions of each word.

Run:  SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m experiments.e13_entrench
"""
import experiments  # noqa: F401

import argparse
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments import e6_moving_naming as E6
from experiments import e7_effort as E7
from experiments.lib import seq_agent as A
from experiments.lib.noise import speech_ltas

AGENTS, OBJECTS, GAMES = 6, 8, 4000
BETA, RADIUS = 0.3, 0.25
RESULTS_DIR = Path('experiments/results/e13')


class EntAgent(E7.Agent):
    def _entrench(self, o):
        w = self.word[o]
        if w is None:
            return
        others = [A.to_unit(a) for x, ww in enumerate(self.word) if x != o and ww is not None for a in ww]
        if not others:
            return
        X = np.array(others)
        new = []
        for a in w:
            u = A.to_unit(a)
            near = X[np.linalg.norm(X - u, axis=1) < RADIUS]
            if len(near):
                u = (1 - BETA) * u + BETA * near.mean(0)
            new.append(A.from_unit(u, a))
        self.word[o] = new

    def failed(self, o, guess, rng):
        before = self.word[o]
        super().failed(o, guess, rng)
        if self.word[o] is not before:
            self._entrench(o)

    def store(self, o, raw, rng, speaker=-1):
        before = self.word[o]
        super().store(o, raw, rng, speaker)
        if self.word[o] is not before:
            self._entrench(o)


def make(arm, r, psd, ear_p):
    if arm == 'pieces':
        from experiments.lib.pieces import PieceAgent
        return PieceAgent(r, psd, ear_p, 8)
    return (EntAgent if arm == 'entrench' else E7.Agent)(r, psd, ear_p, (1000, 5, 3), 0.0)


REPORT = 500


def reuse_now(agents, rng):
    from experiments import d1_pieces as D
    v = []
    for ag in agents:
        ws = [units(ag, o) for o in range(OBJECTS)]
        ws = [w for w in ws if w]
        if len(ws) < 2:
            continue
        o, ok = D.nn_reuse(ws)
        D.N_BASE = 10
        b, bk = D.baseline(ws, rng)
        v.append((o / b, ok / bk))
    return np.mean(v, 0) if v else (np.nan, np.nan)


def units(ag, o):
    if hasattr(ag, 'units'):
        return ag.units(o)
    return None if ag.word[o] is None else [A.to_unit(a).tolist() for a in ag.word[o]]


def run(job):
    seed, arm, psd, ear_p, games = job
    E6.OBJECTS, E6.AGENTS = OBJECTS, AGENTS
    t0 = time.time()
    rng = np.random.default_rng([seed, 130])
    agents = [make(arm, np.random.default_rng([seed, 131, i]), psd, ear_p) for i in range(AGENTS)]
    ok, progress = [], []
    prng = np.random.default_rng([seed, 133])                 # progress baselines only (no effect on the run)
    for g in range(games):
        s, h = rng.choice(AGENTS, 2, replace=False)
        o = int(rng.integers(OBJECTS))
        raw = agents[h].ear.raw(agents[s].speak(o, rng), rng)
        guess = agents[h].recognize(agents[h].ear.feat(raw), rng)
        ok.append(guess == o)
        if guess != o:
            agents[s].failed(o, guess, rng)
        agents[h].store(o, raw, rng, int(s))
        if (g + 1) % REPORT == 0:                               # early report: recent success, D1 reuse
            r = reuse_now(agents, prng)
            progress.append(dict(game=g + 1, success=float(np.mean(ok[-REPORT:])), distinct=r[1], distance=r[0]))
            print(f'  {arm:8s} seed {seed} game {g + 1}: last {REPORT} understood {progress[-1]["success"]:.0%}, '
                  f'distinct-sounds ratio {r[1]:.2f}, distance ratio {r[0]:.2f}  (random words = 1.00)', flush=True)
    trng = np.random.default_rng([seed, 132])
    succ = []
    for si, sp in enumerate(agents):
        for o in range(OBJECTS):
            if sp.word[o] is None:
                continue
            toks = [sp.speak(o, trng) for _ in range(E6.TEST_TOKENS)]
            for hi, hr in enumerate(agents):
                if hi != si:
                    succ.append(np.mean([hr.recognize(hr.ear.feat(hr.ear.raw(a, trng)), trng) == o for a in toks]))
    return dict(seed=seed, arm=arm, test_success=float(np.mean(succ)), progress=progress,
                words=[[units(ag, o) for o in range(OBJECTS)] for ag in agents], minutes=(time.time() - t0) / 60)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seeds', type=int, default=4)
    ap.add_argument('--seed0', type=int, default=0)
    ap.add_argument('--arms', nargs='+', default=['whole', 'entrench', 'pieces'])
    ap.add_argument('--games', type=int, default=GAMES)
    ap.add_argument('--procs', type=int, default=8)
    ap.add_argument('--tag', default='')
    args = ap.parse_args()
    assert A.SEG_S == 0.15, 'set SEQ_SEG_S=0.15'
    t0 = time.time()
    psd, ear_p = speech_ltas(), A.load_ear()
    seeds = list(range(args.seed0, args.seed0 + args.seeds))
    jobs = [(s, a, psd, ear_p, args.games) for a in args.arms for s in seeds]
    dd = RESULTS_DIR / f'{time.strftime("%Y%m%d-%H%M%S")}{args.tag}'
    dd.mkdir(parents=True, exist_ok=True)
    runs = []
    with Pool(args.procs) as p:
        for r in p.imap_unordered(run, jobs):
            runs.append(r)
            print(f"{r['arm']:8s} seed {r['seed']}: test {r['test_success']:.1%} ({r['minutes']:.0f} min)", flush=True)
            (dd / 'results.json').write_text(json.dumps(dict(runs=runs, args=vars(args)), default=float))
    print(f'games done in {(time.time() - t0) / 60:.1f} min; outputs in {dd}', flush=True)
    analyse(dd)


def analyse(dd):
    from experiments import d1_pieces as D
    from experiments.e11_analysis import agreement, paired
    runs = json.loads((Path(dd) / 'results.json').read_text())['runs']
    arms = list(dict.fromkeys(r['arm'] for r in runs))
    rng = np.random.default_rng(13)
    out = {}
    for arm in arms:
        rs = {r['seed']: r for r in runs if r['arm'] == arm}
        reuse = {}
        for s, r in rs.items():
            v = []
            for ag in r['words']:
                ws = [w for w in ag if w]
                o, ok = D.nn_reuse(ws)
                b, bk = D.baseline(ws, rng)
                v.append((o / b, ok / bk))
            reuse[s] = np.mean(v, 0)
        agr = agreement({s: r['words'] for s, r in rs.items()}, arm)
        out[arm] = dict(test={s: r['test_success'] for s, r in rs.items()}, reuse={s: v.tolist() for s, v in reuse.items()},
                        agreement=agr)
        print(f'{arm:8s} test {np.mean([r["test_success"] for r in rs.values()]):.1%}  reuse distance ratio '
              f'{np.mean([v[0] for v in reuse.values()]):.2f}  distinct-sounds ratio '
              f'{np.mean([v[1] for v in reuse.values()]):.2f}  agreement {np.mean(list(agr.values())):.2f}  (random words = 1.00)')
    Hy = {}
    if {'whole', 'entrench'} <= set(arms):
        seeds = sorted(out['whole']['test'])

        def t(name, x, rule, label):
            m, se = paired(x)
            Hy[name] = dict(diff=m, se=se, supported=bool(rule(m, se)))
            print(f'{name} {label}: {m:+.3f} ± {se:.3f} -> {"SUPPORTED" if Hy[name]["supported"] else "NOT SUPPORTED"}')
        t('H13', [out['entrench']['reuse'][s][1] - out['whole']['reuse'][s][1] for s in seeds],
          lambda m, se: m < -2 * se, 'distinct-sounds ratio, entrench - whole < -2 SE (sounds are shared across words)')
        t('H13-agree', [out['entrench']['agreement'][s] - out['whole']['agreement'][s] for s in seeds],
          lambda m, se: m > 2 * se, 'transcription agreement, entrench - whole > 2 SE')
        t('H13-com', [out['entrench']['test'][s] - out['whole']['test'][s] for s in seeds],
          lambda m, se: m - 2 * se > -0.05, 'test success, entrench - whole, no worse than 5 points')
    out['hypotheses'] = Hy
    (Path(dd) / 'analysis.json').write_text(json.dumps(out, default=float))


if __name__ == '__main__':
    main()
