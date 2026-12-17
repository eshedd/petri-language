"""
E8p: does a language survive population turnover? (pilot; see EXPERIMENTS.md, E8p)

E6-R2 naming game (k targets, babble imitation 1,000 x 5, judge 3, ear
ear_e6r.txt), small world. Phases:
  1. founding: FOUND games among AGENTS agents;
  2. snapshot: frozen copies of the founders (memories and ears; they no
     longer learn) are kept as "ancestor" listeners;
  3. turnover (condition 'turnover'): every EVERY games the oldest agent is
     replaced by a newborn (own babble, empty memory). A newborn only
     listens (is never chosen as speaker) for its first QUIET games.
     Condition 'control': the same games, no replacement.
  E8f (--freeze N): conditions 'turnover-frozen' / 'control-frozen' are the
     same, except that after founding an agent older than N games (founders:
     all of them) stops re-imitating: no refresh after storing, no shift after
     a misunderstanding. It keeps storing heard tokens (so it still
     recognises words) and still invents a word for an object never heard.
     Default (no --freeze, or a condition without '-frozen'): unchanged.
Measured at the end of founding (T0) and after each full turnover (every
AGENTS*EVERY games): test success among the current population, and
ancestor intelligibility (frozen founders recognising current speakers).

Run:  python -u -m experiments.e8_generations [--quick]
"""
import experiments  # noqa: F401

import argparse
import copy
import json
import os
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments import e6_moving_naming as E6
from experiments.lib import seq_agent as A
from experiments.lib.noise import speech_ltas

RESULTS_DIR = Path('experiments/results/e8')


def freeze(ag):
    f = copy.copy(ag)
    f.mem = [copy.copy(m) for m in ag.mem]
    f.bwords = f.bfeats = None
    if hasattr(ag, 'proto'):                              # E11g pieces agent: its categories keep learning
        f.proto, f.motor = ag.proto.copy(), list(ag.motor)
    return f


def words(agents):
    '''Unit-space articulatory targets (A.to_unit) of every agent's word for every object (for rendering).'''
    return [[ag.units(o) for o in range(len(ag.word))] if hasattr(ag, 'units') else
            [None if w is None else [A.to_unit(a).tolist() for a in w] for w in ag.word] for ag in agents]


def test(speakers, listeners, objects, rng, same, per_object=None):
    '''Mean recognition over speaker x listener x object x TEST_TOKENS.
    same=True: listeners are the speakers (skip self). per_object: optional
    list, filled with the mean per object (no change to randomness).'''
    out, obj = [], []
    for si, sp in enumerate(speakers):
        for o in range(objects):
            toks = [sp.speak(o, rng) for _ in range(E6.TEST_TOKENS)]
            for li, ls in enumerate(listeners):
                if same and li == si:
                    continue
                out.append(np.mean([ls.recognize(ls.ear.feat(ls.ear.raw(a, rng)), rng) == o for a in toks]))
                obj.append(o)
    if per_object is not None:
        per_object[:] = [float(np.mean([x for x, oo in zip(out, obj) if oo == o])) for o in range(objects)]
    return float(np.mean(out))


def learnability(agents, objects, n_ex, lrng, k, psd, ear_p, imit, seed, tag, pieces_k=None):
    '''E8n probe: LEARNERS fresh agents each hear n_ex tokens per object (random current speakers),
    then (hear) recognise the current speakers' tokens, and (say) produce a word copied from those
    n_ex tokens (babble lookup, as a refresh) that the current agents must recognise.'''
    hear, say = [], []
    for j in range(LEARNERS):
        if pieces_k:                                      # E11n: a pieces learner (its categories learn as it hears)
            from experiments.lib.pieces import PieceAgent, medoid
            ln = PieceAgent(np.random.default_rng([seed, 83, tag, j]), psd, ear_p, pieces_k)
        else:
            ln = E6.Agent(np.random.default_rng([seed, 83, tag, j]), k, psd, ear_p, 'babble', imit)
        for o in range(objects):
            for _ in range(n_ex):
                sp = agents[int(lrng.integers(len(agents)))]
                x = ln.ear.feat(ln.ear.raw(sp.speak(o, lrng), lrng), lrng, memory=True)
                ln.mem[o].append(ln.label(x, learn=True) if pieces_k else x)
        hear.append(test(agents, [ln], objects, lrng, False))
        for o in range(objects):
            if pieces_k:
                ln.word[o] = medoid(list(ln.mem[o]))
            else:
                ln.word[o] = A.imitate(ln._target(o, lrng), lrng, ln.psd, ln.ear, ln.bwords, ln.bfeats, 0,
                                       n_percepts=ln.n_perc, n_judge=ln.n_judge)
        say.append(test([ln], agents, objects, lrng, False))
    return float(np.mean(hear)), float(np.mean(say))


LEARNERS = 3


def check(agents, ancestors, objects, trng, learn=None, **kw):
    po, pa = [], []
    out = dict(kw, test=test(agents, agents, objects, trng, True, po),
               ancestor=test(agents, ancestors, objects, trng, False, pa),
               test_obj=po, ancestor_obj=pa, words=words(agents))
    if learn is not None:                                 # E8n; separate randomness, so the rest is unchanged
        out['learn_hear'], out['learn_say'] = learnability(agents, objects, *learn, tag=kw['turnover'],
                                                           pieces_k=getattr(agents[0], 'K', None))
    return out


def run(job):
    seed, cond, k, psd, ear_p, objects, found, every, quiet, turnovers, imit, n_agents = job[:12]
    freeze_n = job[12] if len(job) > 12 else None
    learn_n = job[13] if len(job) > 13 else None
    pieces_k = job[14] if len(job) > 14 else None

    def newagent(r):
        if pieces_k:                                      # E11g
            from experiments.lib.pieces import PieceAgent
            return PieceAgent(r, psd, ear_p, pieces_k)
        return E6.Agent(r, k, psd, ear_p, 'babble', imit)
    learn = None if learn_n is None else (learn_n, np.random.default_rng([seed, 84]), k, psd, ear_p, imit, seed)
    frozen_cond = freeze_n is not None and cond.endswith('-frozen')
    E6.OBJECTS, E6.AGENTS = objects, n_agents
    rng = np.random.default_rng([seed, 80])
    trng = np.random.default_rng([seed, 82])             # test randomness, separate stream
    t0 = time.time()
    n = E6.AGENTS
    agents = [newagent(np.random.default_rng([seed, 81, i])) for i in range(n)]
    born = [0] * n
    nb = n
    success, checks = [], []
    ancestors = None
    total = found + turnovers * n * every
    for g in range(total):
        if g == found:
            ancestors = [freeze(a) for a in agents]
        if g >= found and (g - found) % (n * every) == 0:      # check before this game's replacement
            checks.append(check(agents, ancestors, objects, trng, learn, turnover=(g - found) // (n * every), game=g))
        if cond.startswith('turnover') and g >= found and (g - found) % every == 0:
            i = int(np.argmin(born))                     # oldest (founders first, in order)
            agents[i] = newagent(np.random.default_rng([seed, 81, nb]))
            born[i] = g
            nb += 1
        listening = {i for i in range(n) if born[i] > 0 and g - born[i] < quiet}   # newborns
        speakers = [i for i in range(n) if i not in listening]
        s = int(rng.choice(speakers))
        h = int(rng.choice([i for i in range(n) if i != s]))
        o = int(rng.integers(objects))
        raw = agents[h].ear.raw(agents[s].speak(o, rng), rng)
        guess = agents[h].recognize(agents[h].ear.feat(raw), rng)
        success.append(bool(guess == o))
        def frozen(i):
            return frozen_cond and g >= found and g - born[i] >= freeze_n
        if guess != o and not frozen(s):
            agents[s].failed(o, guess, rng)
        if frozen(h):                                     # E8f: keep the token, no re-imitation
            x = agents[h].ear.feat(raw, rng, memory=True)
            agents[h].mem[o].append(agents[h].label(x, learn=True) if pieces_k else x)   # pieces: categories still learn
            agents[h].stores[o] += 1
        else:
            agents[h].store(o, raw, rng)
    checks.append(check(agents, ancestors, objects, trng, learn, turnover=turnovers, game=total))
    return dict(seed=seed, cond=cond, success=success, checks=checks, born=born, freeze=freeze_n,
                minutes=(time.time() - t0) / 60)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--k', type=int, default=2)
    ap.add_argument('--agents', type=int, default=6)
    ap.add_argument('--objects', type=int, default=5)
    ap.add_argument('--found', type=int, default=1500)
    ap.add_argument('--every', type=int, default=150)
    ap.add_argument('--quiet', type=int, default=100)
    ap.add_argument('--turnovers', type=int, default=2)
    ap.add_argument('--seeds', type=int, default=4)
    ap.add_argument('--seed0', type=int, default=0)
    ap.add_argument('--conds', nargs='+', default=['turnover', 'control'])
    ap.add_argument('--babble', type=int, default=1000)
    ap.add_argument('--procs', type=int, default=None)
    ap.add_argument('--quick', action='store_true')
    ap.add_argument('--tag', default='')
    ap.add_argument('--pieces', type=int, default=None, help='E11g: pieces agents with K categories')
    ap.add_argument('--learn', type=int, default=None, help='E8n: learnability probe, examples per word')
    ap.add_argument('--freeze', type=int, default=None, help='E8f: age (games) after which agents stop re-imitating')
    args = ap.parse_args()
    t0 = time.time()
    psd, ear_p = speech_ltas(), A.load_ear()
    imit = (args.babble, 5, 3)
    seeds = range(1) if args.quick else range(args.seed0, args.seed0 + args.seeds)
    jobs = [(s, c, args.k, psd, ear_p, args.objects, args.found, args.every, args.quiet, args.turnovers, imit, args.agents,
             args.freeze, args.learn, args.pieces) for s in seeds for c in args.conds]
    jobs.sort(key=lambda j: j[1].endswith('-frozen'))   # slow (unfrozen) jobs first
    res = []
    with Pool(args.procs or len(jobs)) as p:
        for r in p.imap_unordered(run, jobs):
            res.append(r)
            print(f'  [{len(res)}/{len(jobs)}] seed {r["seed"]} {r["cond"]} finished ({r["minutes"]:.0f} min)',
                  flush=True)
    note = '  [QUICK: NOT A RESULT]' if args.quick else ''
    by = {c: {r['seed']: r for r in res if r['cond'] == c} for c in args.conds}
    for c in args.conds:
        for t in range(args.turnovers + 1):
            te = [by[c][s]['checks'][t]['test'] for s in sorted(by[c])]
            an = [by[c][s]['checks'][t]['ancestor'] for s in sorted(by[c])]
            print(f'{c} T{t}: test {np.mean(te):.1%}  ancestor {np.mean(an):.1%}{note}')
    out = dict(design='e8p', args=vars(args), ear=ear_p, imitation=imit, runs=res, host=os.uname().nodename)

    def pd(f):
        d = np.array([f(s) for s in seeds])
        return float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d))) if len(d) > 1 else float('nan')
    T = args.turnovers
    if {'turnover', 'control'} <= set(args.conds) and len(seeds) > 1:
        t0s = [by['turnover'][s]['checks'][0]['test'] for s in seeds]
        out['gate'] = dict(t0=float(np.mean(t0s)), passed=bool(np.mean(t0s) >= 0.60))
        print(f'gate (founding test success >= 60%): {np.mean(t0s):.1%} -> '
              f'{"passed" if out["gate"]["passed"] else "FAILED: H8a/H8b not interpretable"}')
        m, se = pd(lambda s: by['turnover'][s]['checks'][T]['test'] - by['turnover'][s]['checks'][0]['test'])
        out['h8a'] = dict(diff=m, se=se, supported=bool(m - 2 * se > -0.10))
        print(f'H8a (survives: T{T} test no more than 10 points below T0): {m:+.1%} ± {se:.1%} -> '
              f'{"SUPPORTED" if out["h8a"]["supported"] else "FALSIFIED"}')
        m, se = pd(lambda s: by['turnover'][s]['checks'][T]['ancestor'] - by['control'][s]['checks'][T]['ancestor'])
        out['h8b'] = dict(diff=m, se=se, supported=bool(m < -2 * se))
        print(f'H8b (turnover lowers ancestor intelligibility vs control by > 2 SE): {m:+.1%} ± {se:.1%} -> '
              f'{"SUPPORTED" if out["h8b"]["supported"] else "FALSIFIED"}')
    out['elapsed_s'] = time.time() - t0
    dd = RESULTS_DIR / f'{time.strftime("%Y%m%d-%H%M%S")}{args.tag}{"-quick" if args.quick else ""}'
    dd.mkdir(parents=True, exist_ok=True)
    (dd / 'results.json').write_text(json.dumps(out, default=float))
    print(f'done in {(time.time() - t0) / 60:.1f} min; outputs in {dd}')


if __name__ == '__main__':
    main()
