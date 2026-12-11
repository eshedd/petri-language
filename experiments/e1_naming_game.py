"""
E1: Do shared words form? (see EXPERIMENTS.md, E1 and amendment E1-A1)

Naming game over the calibrated channel: A2 synth, tract jitter 3.9%, voice
fixed, speech-shaped noise at +5 dB, auditory ear with A4 internal noise,
FIFO memory of 40 percepts per object, imitation through a private babble
repertoire (de Boer 2000), learned Mahalanobis metric (E1-A1).

Run:  arch -arm64 .venv/bin/python -u -m experiments.e1_naming_game
      (--quick for a smoke test)
"""
import experiments  # noqa: F401  (pins BLAS threads)

import argparse
import json
import time
from collections import deque
from dataclasses import asdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments.lib.ear import EAR_SR, hear_auditory, perceive, to_ear_rate
from experiments.lib.noise import add_noise, speech_ltas
from experiments.lib.synth import SAMPLE_RATE, Articulation, render

# ---- registered world parameters
TRACT_JITTER = 0.039          # E0b under A2
PITCH, TENSENESS = 140.0, 0.6  # voice fixed
SNR_DB = 5                    # A3
SIGMA_DB, SIGMA_ST = 4.022, 0.0342   # A4
MEMORY = 40                   # L, A4
REPERTOIRE = 200
PRIOR_WEIGHT = 32             # E1-A1
TEST_TOKENS = 20
SELF_HEARINGS = 5             # E1-A2: self-model heard through the channel
P_REINVENT = 0.2              # E1-A2: drop word after a failure (--p-reinvent)
DESIGN = 'a4'                 # 'a1'/'a2'/'a3' reproduce earlier registered runs
SHIFT = 0.5                   # E1-A4: offset step after a misunderstanding (whitened units)
REDRAW_BASE = 1               # E1-A3: re-productions when a competitor is present
REDRAW_TROUBLE = 3            # E1-A3: after a misunderstanding with that competitor
FAST = False                  # --fast: token reuse + fast start (methods check)
BANK_SIZE = 50
SUCCESS_BAR = 0.80
WINDOW = 100

CONDITIONS = {                # name: (agents, objects, games)
    'H1': (2, 5, 500),
    'H1b': (10, 5, 10_000),
    'H1c': (10, 20, 40_000),
}
RESULTS_DIR = Path('experiments/results/e1')


def voiced(art):
    return art.with_(pitch=PITCH, tenseness=TENSENESS)


class Channel:
    '''Render a production and deliver it to an ear through +5 dB SSN.'''

    def __init__(self, psd):
        self.psd = psd

    @staticmethod
    def produce(art, rng, fast_start=False):
        produced = voiced(art.jittered(rng, scale=TRACT_JITTER))
        return to_ear_rate(render(produced, seed=int(rng.integers(2**31)),
                                  fast_start=fast_start),
                           SAMPLE_RATE, EAR_SR)

    def hear(self, audio, rng):
        noisy = add_noise(audio, SNR_DB, rng, psd=self.psd)
        return perceive(hear_auditory(noisy, EAR_SR), rng, SIGMA_DB, SIGMA_ST)


class Agent:
    def __init__(self, rng, n_objects, channel):
        self.channel = channel
        self.rep = [voiced(Articulation.random(rng)) for _ in range(REPERTOIRE)]
        self.bank = [[] for _ in range(REPERTOIRE)]   # --fast token reuse
        if DESIGN == 'a1':                            # self-heard, clean
            self.rep_percepts = np.array([
                hear_auditory(to_ear_rate(render(a, seed=int(rng.integers(2**31))),
                                          SAMPLE_RATE, EAR_SR), EAR_SR)
                for a in self.rep])
        else:                                         # E1-A2: heard in the world
            self.rep_percepts = np.array([
                np.mean([channel.hear(self.token(i, rng), rng)
                         for _ in range(SELF_HEARINGS)], 0)
                for i in range(REPERTOIRE)])
        F = self.rep_percepts.shape[1]
        self.prior = np.diag([SIGMA_DB ** 2] * (F - 1) + [SIGMA_ST ** 2])
        self.word = [None] * n_objects                # repertoire index
        self.mem = [deque(maxlen=MEMORY) for _ in range(n_objects)]
        self.trouble = set()                          # E1-A3: (object, competitor)
        self.offset = {}                              # E1-A4: object -> percept offset
        self.stats = dict(tokens=0, redraws=0)
        # per-object memory statistics, kept current on every store
        self.n = np.zeros(n_objects, int)
        self.mu = np.zeros((n_objects, F))
        self.scatter = np.zeros((n_objects, F, F))
        self._W = None

    def token(self, item, rng):
        '''Audio of one production of repertoire item `item`. With FAST, up to
        BANK_SIZE jittered renders per item are kept and reused.'''
        if not FAST:
            return self.channel.produce(self.rep[item], rng)
        bank = self.bank[item]
        if len(bank) < BANK_SIZE:
            bank.append(self.channel.produce(self.rep[item], rng, fast_start=True))
            return bank[-1]
        return bank[int(rng.integers(BANK_SIZE))]

    # -- learned metric (E1-A1)
    def metric(self):
        if self._W is None:
            dof = int(np.sum(np.maximum(self.n - 1, 0)))
            S = np.zeros_like(self.prior)
            for o in np.flatnonzero(self.n >= 2):
                S += self.scatter[o]
            cov = (S + PRIOR_WEIGHT * self.prior) / (dof + PRIOR_WEIGHT)
            vals, vecs = np.linalg.eigh(cov)
            self._W = vecs @ np.diag(1 / np.sqrt(np.maximum(vals, 1e-12))) @ vecs.T
        return self._W

    def recognize(self, p, rng):
        known = np.flatnonzero(self.n)
        if not len(known):
            return int(rng.integers(len(self.mem)))
        W = self.metric()
        return int(known[np.argmin(np.linalg.norm((self.mu[known] - p) @ W, axis=1))])

    def store(self, obj, p):
        self.mem[obj].append(p)
        x = np.array(self.mem[obj])
        self.n[obj] = len(x)
        self.mu[obj] = x.mean(0)
        r = x - self.mu[obj]
        self.scatter[obj] = r.T @ r
        self._W = None
        W = self.metric()
        target = self.mu[obj] + self.offset.get(obj, 0.0)
        self.word[obj] = int(np.argmin(np.linalg.norm(
            (self.rep_percepts - target) @ W, axis=1)))

    def _percept(self, obj):
        if self.n[obj] > 0:
            return self.mu[obj]
        if self.word[obj] is not None:
            return self.rep_percepts[self.word[obj]]
        return None

    def shift_away(self, obj, other):
        '''E1-A4: move this object's target away from the confused competitor.'''
        a, b = self._percept(obj), self._percept(other)
        if a is None or b is None:
            return
        W = self.metric()
        d = a - b
        n = float(np.linalg.norm(d @ W))
        if n < 1e-9:
            return
        self.offset[obj] = self.offset.get(obj, 0.0) + SHIFT * d / n
        base = self.mu[obj] if self.n[obj] > 0 else self.rep_percepts[self.word[obj]]
        target = base + self.offset[obj]
        self.word[obj] = int(np.argmin(np.linalg.norm(
            (self.rep_percepts - target) @ W, axis=1)))

    def failed(self, obj, rng, guess=None):
        '''After a failure. E1-A2: maybe try another word next time.
        E1-A3: remember which competitor the hearer confused it with.'''
        if DESIGN in ('a3', 'a4'):
            if guess is not None and guess != obj:
                self.trouble.add((obj, guess))
                if DESIGN == 'a4':
                    self.shift_away(obj, guess)
        elif DESIGN != 'a1' and rng.random() < P_REINVENT:
            self.word[obj] = None

    def speak(self, obj, rng):
        '''Audio for one utterance of `obj`. E1-A3: self-monitor and re-produce
        tokens the speaker itself would recognize as another object.'''
        audio = self.token(self.say(obj, rng), rng)
        if DESIGN not in ('a3', 'a4') or self.n[obj] == 0:
            return audio
        self.stats['tokens'] += 1
        heard_as = self.recognize(self.channel.hear(audio, rng), rng)
        if heard_as == obj:
            return audio
        limit = REDRAW_TROUBLE if (obj, heard_as) in self.trouble else REDRAW_BASE
        for _ in range(limit):
            self.stats['redraws'] += 1
            audio = self.token(self.word[obj], rng)
            if self.recognize(self.channel.hear(audio, rng), rng) == obj:
                break
        return audio

    def say(self, obj, rng):
        '''Repertoire item used for `obj` (inventing one if needed).'''
        if self.word[obj] is None:                    # invent
            self.word[obj] = int(rng.integers(REPERTOIRE))
        return self.word[obj]


def test(agents, channel, rng, n_objects):
    '''Frozen learning: every ordered pair, TEST_TOKENS tokens per object.
    Returns success[speaker, hearer, object].'''
    n = len(agents)
    succ = np.full((n, n, n_objects), np.nan)
    for s, sp in enumerate(agents):
        for o in range(n_objects):
            if sp.word[o] is None:
                for h in range(n):
                    if h != s:
                        succ[s, h, o] = 0.0
                continue
            tokens = [sp.speak(o, rng) for _ in range(TEST_TOKENS)]
            for h, hr in enumerate(agents):
                if h == s:
                    continue
                succ[s, h, o] = np.mean([hr.recognize(channel.hear(a, rng), rng) == o
                                         for a in tokens])
    return succ


def work_units(cond, quick=False):
    '''Rough cost of one job in "game" units (one render + one hearing):
    self-model setup, games, and test phase (a hearing ~ 0.3 game).'''
    n_agents, n_objects, n_games = CONDITIONS[cond]
    if quick:
        n_games = min(n_games, 600)
    setup = n_agents * REPERTOIRE * SELF_HEARINGS
    test_ = n_agents * n_objects * TEST_TOKENS * (1 + 0.3 * (n_agents - 1))
    return setup, n_games, test_


class Progress:
    '''Per-job progress file: "<done> <total>" work units (see progress.py).'''

    def __init__(self, path, total):
        self.path, self.total = path, total
        self.write(0)

    def write(self, done):
        if self.path is None:
            return
        tmp = self.path.with_suffix('.tmp')
        tmp.write_text(f'{done:.0f} {self.total:.0f}')
        tmp.replace(self.path)


def run(job):
    cond, seed, control, psd, quick, design, p_reinvent, fast, prog_dir = job
    setup_u, games_u, test_u = work_units(cond, quick)
    prog = Progress(None if prog_dir is None else
                    Path(prog_dir) / f'{cond}-p{p_reinvent:g}-s{seed}-{int(control)}.txt',
                    setup_u + games_u + test_u)
    global DESIGN, P_REINVENT, FAST
    DESIGN, P_REINVENT, FAST = design, p_reinvent, fast
    n_agents, n_objects, n_games = CONDITIONS[cond]
    if quick:
        n_games = min(n_games, 600)
    rng = np.random.default_rng([seed, int(control), n_agents, n_objects])
    channel = Channel(psd)
    agents = []
    for i in range(n_agents):
        agents.append(Agent(rng, n_objects, channel))
        prog.write(setup_u * (i + 1) / n_agents)
    success = np.zeros(n_games, bool)
    prog.write(setup_u)
    for g in range(n_games):
        if g % 500 == 0:
            prog.write(setup_u + g)
        s, h = rng.choice(n_agents, 2, replace=False)
        obj = int(rng.integers(n_objects))
        p = channel.hear(agents[s].speak(obj, rng), rng)
        guess = agents[h].recognize(p, rng)
        success[g] = guess == obj
        if not success[g]:
            agents[s].failed(obj, rng, guess)
        shown = int(rng.integers(n_objects)) if control else obj
        agents[h].store(shown, p)
    succ = test(agents, channel, rng, n_objects)
    prog.write(setup_u + games_u + test_u)
    per_object = np.nanmean(succ, axis=(0, 1))
    words = [[None if w is None else asdict(agents[a].rep[w])
              for w in agents[a].word] for a in range(n_agents)]
    tokens = sum(a.stats['tokens'] for a in agents)
    return dict(cond=cond, seed=seed, control=control, design=design,
                p_reinvent=p_reinvent, fast=fast,
                redraws_per_checked_token=(sum(a.stats['redraws'] for a in agents)
                                           / tokens if tokens else 0.0),
                trouble_pairs=float(np.mean([len(a.trouble) for a in agents])),
                mean_offset=float(np.mean([np.linalg.norm(v @ a.metric()) for a in agents
                                           for v in a.offset.values()] or [0.0])),
                success=success.tolist(),
                test_success=float(np.nanmean(succ)),
                per_object=per_object.tolist(),
                n_communicable=int(np.sum(per_object >= SUCCESS_BAR)),
                words=words)


def window(success, end):
    return float(np.mean(success[max(0, end - WINDOW):end]))


SENSITIVITY = (('H1', 'H1b'), (0.05, 0.5))    # E1-A2 exploratory sensitivity


def verdict_for(c, real, ctl):
    n_agents, n_objects, n_games = CONDITIONS[c]
    m = lambda v: float(np.mean(v))
    ctl_ok = abs(m(ctl['test_success']) - 1 / n_objects) <= 0.10
    if c == 'H1':
        ok = m(real['final_window']) >= SUCCESS_BAR and \
            m(real['test_success']) >= SUCCESS_BAR
    elif c == 'H1b':
        ok = m(real['test_success']) >= SUCCESS_BAR
    else:
        ok = 5 <= m(real['n_communicable']) <= 15
    return ('SUPPORTED' if ok and ctl_ok else 'FALSIFIED') + \
        ('' if ctl_ok else ' (control not at chance)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seeds', type=int, default=10)
    ap.add_argument('--conditions', default='H1,H1b',
                    help='E1-A3b: H1c runs only after H1b is supported')
    ap.add_argument('--control-seeds', type=int, default=3,
                    help='E1-A3b: controls use the first N seeds')
    ap.add_argument('--seed-offset', type=int, default=30,
                    help='first seed (E1-A2: 10-19; E1-A3: 20-29; E1-A4: 30-39)')
    ap.add_argument('--design', choices=['a1', 'a2', 'a3', 'a4'], default='a4')
    ap.add_argument('--p-reinvent', type=float, default=None,
                    help='default: 0.2 for a2, 0 for a3')
    ap.add_argument('--sensitivity', action='store_true',
                    help='also run the E1-A2 sensitivity batch (same pool)')
    ap.add_argument('--fast', action='store_true',
                    help='token reuse + fast start (methods check pending)')
    ap.add_argument('--quick', action='store_true',
                    help='smoke test: at most 600 games, not a result')
    args = ap.parse_args()
    if args.p_reinvent is None:
        args.p_reinvent = 0.0 if args.design in ('a3', 'a4') else 0.2
    t0 = time.time()
    print('computing speech-shaped noise spectrum...')
    psd = speech_ltas()
    seeds = range(args.seed_offset, args.seed_offset + args.seeds)

    batches = [(c, args.p_reinvent) for c in args.conditions.split(',')]
    if args.sensitivity:
        batches += [(c, p) for p in SENSITIVITY[1] for c in SENSITIVITY[0]]
    prog_dir = RESULTS_DIR / '_progress' / time.strftime('%Y%m%d-%H%M%S')
    prog_dir.mkdir(parents=True, exist_ok=True)
    ctl_seeds = set(list(seeds)[:args.control_seeds])
    jobs = [(c, s, ctl, psd, args.quick, args.design, p, args.fast, str(prog_dir))
            for c, p in batches for s in seeds for ctl in (False, True)
            if not ctl or s in ctl_seeds]
    (prog_dir / 'meta.json').write_text(json.dumps(dict(
        start=time.time(), n_jobs=len(jobs), args=vars(args),
        total_units=sum(sum(work_units(j[0], args.quick)) for j in jobs))))
    print(f'progress: arch -arm64 .venv/bin/python -m experiments.progress  '
          f'({prog_dir})', flush=True)
    jobs.sort(key=lambda j: -CONDITIONS[j[0]][2])     # longest first
    # progress: work is weighted by games (+ test phase) per job
    weight = lambda j: CONDITIONS[j[0]][2] + 300 * CONDITIONS[j[0]][0] * CONDITIONS[j[0]][1] / 10
    total, done = sum(map(weight, jobs)), 0.0
    t_run = time.time()
    runs = []
    with Pool() as pool:                              # one queue for everything
        for r in pool.imap_unordered(run, jobs, chunksize=1):
            runs.append(r)
            done += weight((r['cond'],))
            el = time.time() - t_run
            print(f'  [{len(runs)}/{len(jobs)}] {r["cond"]} seed {r["seed"]}'
                  f'{" control" if r["control"] else ""} p={r["p_reinvent"]:g} '
                  f'done; {el / 60:.0f} min elapsed, '
                  f'~{el * (total - done) / done / 60:.0f} min left (rough)', flush=True)
    print(f'done in {time.time() - t0:.0f}s')

    registered = {'a2': (10, 0.2), 'a3': (20, 0.0), 'a4': (30, 0.0)}.get(args.design)
    base_exploratory = registered is None or args.seed_offset != registered[0] \
        or args.fast
    summary = {}
    for c, p in batches:
        n_agents, n_objects, n_games = CONDITIONS[c]
        out = {}
        for ctl in (False, True):
            rs = [r for r in runs if r['cond'] == c and r['control'] == ctl
                  and r['p_reinvent'] == p]
            ng = len(rs[0]['success'])
            out['control' if ctl else 'real'] = dict(
                final_window=[window(r['success'], ng) for r in rs],
                test_success=[r['test_success'] for r in rs],
                n_communicable=[r['n_communicable'] for r in rs],
                redraws=[r.get('redraws_per_checked_token', 0.0) for r in rs])
        verdict = verdict_for(c, out['real'], out['control'])
        if args.quick:
            verdict += ' [QUICK SMOKE TEST: NOT A RESULT]'
        elif base_exploratory or p != registered[1]:
            verdict += ' [EXPLORATORY]'
        out['verdict'] = verdict
        key = f'{c} p={p:g}'
        summary[key] = out
        m = lambda v: float(np.mean(v))
        print(f'\n{key} ({n_agents} agents, {n_objects} objects, {ng} games): {verdict}')
        for k in ('real', 'control'):
            d = out[k]
            print(f'  {k:7s}: final window {m(d["final_window"]):.1%}  '
                  f'test {m(d["test_success"]):.1%} ± {np.std(d["test_success"]):.1%}  '
                  f'communicable objects {m(d["n_communicable"]):.1f}  '
                  f'(chance {1 / n_objects:.0%})'
                  + (f'  re-productions/token {m(d["redraws"]):.2f}'
                     if args.design in ('a3', 'a4') else ''))

    tag = f'-{args.design}-p{args.p_reinvent:g}' + ('-sens' if args.sensitivity else '') \
        + ('-fast' if args.fast else '') + ('-quick' if args.quick else '')
    out = RESULTS_DIR / (time.strftime('%Y%m%d-%H%M%S') + tag)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'results.json').write_text(json.dumps(dict(
        summary=summary, runs=runs, seeds=list(seeds), quick=args.quick,
        design=args.design, fast=args.fast, batches=batches,
        elapsed_s=time.time() - t0), indent=1))
    print(f'\nOutputs in {out}')


if __name__ == '__main__':
    main()
