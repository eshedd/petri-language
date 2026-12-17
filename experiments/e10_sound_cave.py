"""
E10: the dark cave in sound (see EXPERIMENTS.md, E10). E5b's task, but the
symbols are the sound agents' words, heard through their ears.

Population: AGENTS sound agents (E7 agents at lambda 0: babble lookup 1,000 x 5,
judge 3, ear_e6r, words of 1-6 targets x 150 ms, FIFO memory of 40 per word).
Each agent has V words ("slots"). Every agent is both speaker and fetcher,
with its own E5 MLP policies:
  speaker  (food cell, fetcher cell) -> which of its own V words to say
  fetcher  (its cell, or nothing in the dark) x (which of its OWN words it
           heard the sound as) -> move N/S/W/E
No telepathy: a fetcher files the sound under whichever of its own words it
sounds most like (the naming game's K-nearest recognition), and that is what
its policy sees and what it stores the token under. Slots are linked across
agents only by sound.

Two timescales (the ear costs ~35-70 ms per heard word; E5 used ~4e7):
  learning phase  ROUND_ITERS iterations of E5's REINFORCE, B episodes each,
                  pairs drawn at random; the heard word is sampled from the
                  measured confusion table C[s, h][m] = P(h hears k | s says m)
  sound phase     for every ordered pair, each of s's words is produced R
                  times (R_USED if s used it > 1% in the last iteration, else
                  R_UNUSED), heard by h, recognised (-> C, add-0.5 smoothed);
                  STORE_PER_PAIR of these tokens, drawn by s's word usage,
                  are stored by h under the word h recognised them as (every
                  10th store re-copies that word: babble lookup, as always).
Production in the sound phase is plain production (no self-monitoring redraw).
Words start as random babble items; each agent's memory starts with
SEED_MEM of its own productions per word, so recognition is defined.

Arms: dark (fetcher blind, as E5b), lit (fetcher knows its cell, as E5),
muted (dark, fetcher always "hears" word 0; no sound needed; noise floor).

Run:  SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m experiments.e10_sound_cave [--quick]
"""
import experiments  # noqa: F401

import argparse
import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments import e5_task as E5
from experiments import e6_moving_naming as E6
from experiments import e7_effort as E7
from experiments.lib import seq_agent as A
from experiments.lib import sound_dist as SD
from experiments.lib.noise import speech_ltas

AGENTS, V = 4, 25
B, ITERS, ROUND_ITERS = 2000, 4000, 100
R_USED, R_UNUSED, STORE_PER_PAIR, SEED_MEM = 6, 1, 10, 3
EVAL, R_EVAL = 20000, 10
ARMS = ('dark', 'lit', 'muted')
RESULTS_DIR = Path('experiments/results/e10')


def make_agents(seed, psd, ear_p):
    E6.OBJECTS = V
    ags = [E7.Agent(np.random.default_rng([seed, 101, i]), psd, ear_p, (1000, 5, 3), 0.0) for i in range(AGENTS)]
    rng = np.random.default_rng([seed, 102])
    for ag in ags:
        for m in range(V):
            ag.say(m, rng)                                             # invent: a random babble item
            for _ in range(SEED_MEM):
                ag.mem[m].append(ag.ear.feat(ag.ear.raw(A.produce(ag.word[m], rng, psd), rng), rng, memory=True))
    return ags


def sound_phase(ags, usage, rng, psd, r_used, r_unused, store):
    '''Measure every ordered pair's confusion table from real productions; store some tokens.'''
    C = np.zeros((AGENTS, AGENTS, V, V))
    for s in range(AGENTS):
        reps = [r_used if usage[s][m] > 0.01 else r_unused for m in range(V)]
        audio = [[A.produce(ags[s].word[m], rng, psd) for _ in range(reps[m])] for m in range(V)]
        for h in range(AGENTS):
            if h == s:
                continue
            heard = []
            for m in range(V):
                for au in audio[m]:
                    raw = ags[h].ear.raw(au, rng)
                    k = ags[h].recognize(ags[h].ear.feat(raw), rng)
                    C[s, h, m, k] += 1
                    heard.append((m, k, raw))
            C[s, h] = (C[s, h] + 0.5 / V) / (C[s, h].sum(-1, keepdims=True) + 0.5)
            if store:
                w = np.array([usage[s][m] for m, _, _ in heard]) + 1e-9
                for i in rng.choice(len(heard), store, p=w / w.sum()):
                    _, k, raw = heard[i]
                    ags[h].store(k, raw, rng, s)
    return C


def episodes(spk, fet, C, arm, rng, n, intervene=False):
    '''E5 guide episodes for a batch of random ordered pairs (s, h); heard word sampled from C[s, h].'''
    S = rng.integers(AGENTS, size=n)
    Hh = (S + rng.integers(1, AGENTS, size=n)) % AGENTS
    f = rng.integers(E5.N, size=n)
    p = (f + rng.integers(1, E5.N, size=n)) % E5.N
    ret, alive = np.zeros(n), np.ones(n, bool)
    rec = []
    blind = arm != 'lit'
    for t in range(E5.T):
        m = np.zeros(n, int)
        for s in range(AGENTS):
            i = S == s
            m[i] = E5.sample(spk[s].probs(f[i], p[i]), rng)
        said = m.copy()
        if intervene:                                                  # message for another food cell, same p
            f2 = (p + rng.integers(1, E5.N, size=n)) % E5.N
            for s in range(AGENTS):
                i = S == s
                said[i] = E5.sample(spk[s].probs(f2[i], p[i]), rng)
        heard = np.zeros(n, int) if arm == 'muted' else E5.sample(C[S, Hh, said], rng)
        a = np.zeros(n, int)
        pin = p * 0 if blind else p
        for h in range(AGENTS):
            i = Hh == h
            a[i] = E5.sample(fet[h].probs(pin[i], heard[i]), rng)
        rec.append((f, p, m, heard, a, alive.copy(), S, Hh))
        p2 = E5.step(p, a)
        hit = alive & (p2 == f)
        ret[hit] = E5.GAMMA ** t
        alive &= ~hit
        p = np.where(alive, p2, p)
        if not alive.any():
            break
    return ret, rec


def usage_of(spk):
    F, P = np.meshgrid(np.arange(E5.N), np.arange(E5.N), indexing='ij')
    v = E5.VALID.ravel()
    return [spk[s].probs(F.ravel()[v], P.ravel()[v]).mean(0) for s in range(AGENTS)]


def direction_of():
    '''The ideal direction (E5's reference code) for every (f, p): larger offset component's sign.'''
    off = E5.OFF
    vert = np.abs(off[..., 0]) >= np.abs(off[..., 1])
    return np.where(vert, np.where(off[..., 0] < 0, 0, 1), np.where(off[..., 1] < 0, 2, 3))


def shared_sound(ags, spk, seed, psd, ear_p):
    '''Each agent's most-used word per ideal direction; reference-listener sound distance between
    agents' words for the same direction vs different directions (dark arm, reported in H10-shared).'''
    D = direction_of()
    F, P = np.meshgrid(np.arange(E5.N), np.arange(E5.N), indexing='ij')
    modal = np.zeros((AGENTS, 4), int)
    for s in range(AGENTS):
        PS = spk[s].probs(F.ravel(), P.ravel()).reshape(E5.N, E5.N, V)
        for d in range(4):
            modal[s, d] = int(PS[(D == d) & E5.VALID].mean(0).argmax())
    ear = SD.listener(seed, 0, psd, ear_p)
    rng = np.random.default_rng([seed, 109])
    R = {(s, d): [ear.feat(ear.raw(A.produce(ags[s].word[modal[s, d]], rng, psd), rng)) for _ in range(3)]
         for s in range(AGENTS) for d in range(4)}
    same, diff = [], []
    for s in range(AGENTS):
        for s2 in range(s + 1, AGENTS):
            for d in range(4):
                for d2 in range(4):
                    (same if d == d2 else diff).append(SD.cross(R[(s, d)], R[(s2, d2)], ear))
    return dict(modal=modal.tolist(), same=float(np.mean(same)), diff=float(np.mean(diff)),
                gap=float(np.mean(diff) - np.mean(same)))


def run(job):
    seed, arm, psd, ear_p, iters = job
    E6.OBJECTS = V
    t0 = time.time()
    ai = ARMS.index(arm)
    rng = np.random.default_rng([seed, 100, ai])
    spk = [E5.MLP(E5.N, E5.N, V, np.random.default_rng([seed, 103, ai, s])) for s in range(AGENTS)]
    fet = [E5.MLP(E5.N if arm == 'lit' else 1, V, 4, np.random.default_rng([seed, 104, ai, s]))
           for s in range(AGENTS)]
    sound = arm != 'muted'
    ags = make_agents(seed, psd, ear_p) if sound else None
    C = np.broadcast_to(np.eye(V), (AGENTS, AGENTS, V, V)).copy()
    base, curve, sound_min = 0.0, [], 0.0
    E5.B = B                                                           # MLP.update normalises by E5.B
    for it in range(iters):
        if sound and it % ROUND_ITERS == 0:
            ts = time.time()
            C = sound_phase(ags, usage_of(spk), rng, psd, R_USED, R_UNUSED, STORE_PER_PAIR if it else 0)
            sound_min += (time.time() - ts) / 60
        ret, rec = episodes(spk, fet, C, arm, rng, B)
        adv = ret - base
        base += E5.BASE_RATE * (ret.mean() - base)
        for x in range(AGENTS):
            spk[x].update([(f[al & (S == x)], p[al & (S == x)], m[al & (S == x)], adv[al & (S == x)])
                           for f, p, m, _, _, al, S, _ in rec])
            fet[x].update([((p * 0 if arm != 'lit' else p)[al & (Hh == x)], h[al & (Hh == x)],
                            a[al & (Hh == x)], adv[al & (Hh == x)]) for _, p, _, h, a, al, _, Hh in rec])
        if it % 100 == 0 or it == iters - 1:
            curve.append((it, float((ret > 0).mean()), float(ret.mean())))
    erng = np.random.default_rng([seed, 105, ai])
    if sound:                                                          # final channel: every word, R_EVAL renders
        C = sound_phase(ags, usage_of(spk), erng, psd, R_EVAL, R_EVAL, 0)
    ret, _ = episodes(spk, fet, C, arm, erng, EVAL)
    reti, _ = episodes(spk, fet, C, arm, erng, EVAL, intervene=True)
    per = []
    for s in range(AGENTS):                                            # E5's measures of each agent as speaker
        F, P = np.meshgrid(np.arange(E5.N), np.arange(E5.N), indexing='ij')
        PS = spk[s].probs(F.ravel(), P.ravel()).reshape(E5.N, E5.N, V)
        PL = np.mean([fet[h].probs(np.zeros(E5.N * V, int) if arm != 'lit' else
                                   np.repeat(np.arange(E5.N), V), np.tile(np.arange(V), E5.N)).reshape(E5.N, V, 4)
                      for h in range(AGENTS) if h != s], 0)
        per.append(E5.measures(PS, PL, arm == 'muted'))
    out = dict(seed=seed, arm=arm, success=float((ret > 0).mean()), ret=float(ret.mean()),
               listen_drop=float((ret > 0).mean() - (reti > 0).mean()), curve=curve,
               per_speaker=per, minutes=(time.time() - t0) / 60, sound_minutes=sound_min)
    for k in ('REL', 'name', 'direction', 'H_m', 'I_signal'):
        out[k] = float(np.mean([q[k] for q in per]))
    if sound:
        diagC = [float(np.mean([C[s, h][m, :].max() for m in range(V)])) for s in range(AGENTS)
                 for h in range(AGENTS) if h != s]
        out['confusion_peak'] = float(np.mean(diagC))
        out['word_lengths'] = [[len(w) for w in ag.word] for ag in ags]
        out['usage'] = [u.tolist() for u in usage_of(spk)]
        out['words'] = [[[A.to_unit(t).tolist() for t in w] for w in ag.word] for ag in ags]
        if arm == 'dark':
            out['shared'] = shared_sound(ags, spk, seed, psd, ear_p)
    return out


def paired(x):
    x = np.asarray(x, float)
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seeds', type=int, default=10)
    ap.add_argument('--seed0', type=int, default=0)
    ap.add_argument('--arms', nargs='+', default=list(ARMS))
    ap.add_argument('--iters', type=int, default=ITERS)
    ap.add_argument('--procs', type=int, default=None)
    ap.add_argument('--tag', default='')
    args = ap.parse_args()
    assert A.SEG_S == 0.15, 'set SEQ_SEG_S=0.15'
    t0 = time.time()
    psd, ear_p = speech_ltas(), A.load_ear()
    seeds = list(range(args.seed0, args.seed0 + args.seeds))
    jobs = [(s, a, psd, ear_p, args.iters) for a in args.arms for s in seeds]
    jobs.sort(key=lambda j: j[1] == 'muted')                            # sound jobs first
    runs = []
    with Pool(args.procs or min(len(jobs), 30)) as p:
        for r in p.imap_unordered(run, jobs):
            runs.append(r)
            print(f"seed {r['seed']} {r['arm']:6s} success {r['success']:.1%} listen drop {r['listen_drop']:+.1%} "
                  f"REL {r['REL']:+.2f} symbols {2 ** r['H_m']:.1f} ({r['minutes']:.0f} min, sound "
                  f"{r['sound_minutes']:.0f})", flush=True)
    by = {(r['arm'], r['seed']): r for r in runs}
    out = dict(runs=runs, settings=dict(AGENTS=AGENTS, V=V, B=B, ITERS=args.iters, ROUND_ITERS=ROUND_ITERS,
                                        R_USED=R_USED, R_UNUSED=R_UNUSED, STORE_PER_PAIR=STORE_PER_PAIR,
                                        SEED_MEM=SEED_MEM))
    for a in args.arms:
        rs = [by[(a, s)] for s in seeds]
        print(f"{a:6s} success {np.mean([r['success'] for r in rs]):.1%}  listen drop "
              f"{np.mean([r['listen_drop'] for r in rs]):+.1%}  name {np.mean([r['name'] for r in rs]):.2f}  "
              f"direction {np.mean([r['direction'] for r in rs]):.2f}  REL {np.mean([r['REL'] for r in rs]):+.2f}  "
              f"symbols {np.mean([2 ** r['H_m'] for r in rs]):.1f}")
    Hy = {}

    def test(name, x, label):
        m, se = paired(x)
        Hy[name] = dict(diff=m, se=se, supported=bool(m > 2 * se))
        print(f'{name} {label}: {m:+.4f} ± {se:.4f} -> {"SUPPORTED" if Hy[name]["supported"] else "NOT SUPPORTED"}')
    if set(ARMS) <= set(args.arms) and len(seeds) > 1:
        v = lambda a, k: np.array([by[(a, s)][k] for s in seeds])        # noqa: E731
        test('H10-pay', v('dark', 'success') - v('muted', 'success'), 'success, dark - muted > 2 SE')
        test('H10-lis', v('dark', 'listen_drop'), 'success lost when messages are swapped > 2 SE')
        test('H10', v('dark', 'REL') - v('lit', 'REL'), 'REL, dark - lit > 2 SE (names fail -> direction words)')
        test('H10-dir', v('dark', 'REL') - v('muted', 'REL'), 'REL, dark - muted > 2 SE')
        test('H10-shared', np.array([by[('dark', s)]['shared']['gap'] for s in seeds]),
             'sound distance between agents: different-direction words - same-direction words > 2 SE')
        print(f"reported: confusion peak dark {v('dark', 'confusion_peak').mean():.2f}, lit "
              f"{v('lit', 'confusion_peak').mean():.2f}; E5b text values: cave-V25 REL +0.25, guide-V25 -0.31")
    out['hypotheses'] = Hy
    out['elapsed_s'] = time.time() - t0
    dd = RESULTS_DIR / f'{time.strftime("%Y%m%d-%H%M%S")}{args.tag}'
    dd.mkdir(parents=True, exist_ok=True)
    (dd / 'results.json').write_text(json.dumps(out, default=float))
    print(f'done in {(time.time() - t0) / 60:.1f} min; outputs in {dd}')


if __name__ == '__main__':
    main()
