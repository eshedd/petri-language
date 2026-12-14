"""
E8f analysis (see EXPERIMENTS.md, E8f): does freezing adult learning make
generations matter?

Arms (same seeds, one run): turnover (T), control (C), turnover-frozen (TF),
control-frozen (CF). Measures at T2 (after 2 full turnovers):
  ancestor  frozen founders recognising the current population (as E8p);
  drift     coherence-independent: for each object still communicable in
            that arm at T2 (per-object test success >= 0.80), the sound
            distance between the founders' words (T0, all 6 agents) and the
            current words (all 6 agents), minus the founders' own spread:
              drift_o = D(F_o, C_o) - W(F_o)
            D = mean DTW over all pairs of renders, W = mean over distinct
            pairs of founder renders; L reference listeners x R renders per
            word (lib/sound_dist). Founder renders use the same random
            stream in every arm. Mean over objects and listeners.
Hypotheses use paired SE over seeds (seeds with no communicable object in
an arm drop out of tests using that arm's drift, and are reported).

Run (SEQ_SEG_S unset: E8p words are 2 targets in 450 ms):
  python -u -m experiments.e8f_analysis experiments/results/e8/<run>
"""
import experiments  # noqa: F401

import argparse
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from experiments.lib import seq_agent as A
from experiments.lib import sound_dist as SD
from experiments.lib.noise import speech_ltas

LISTENERS, RENDERS, BAR = 3, 4, 0.80
ARMS = ('turnover', 'control', 'turnover-frozen', 'control-frozen')


def drift_job(args):
    run_by_arm, seed, li, k, psd, ear_p, fix = args
    ag_key = (lambda i: [i]) if fix else (lambda i: [])   # post hoc fix: a separate render stream per agent
    ear = SD.listener(li, k, psd, ear_p)
    found = run_by_arm['turnover']['checks'][0]['words']
    n_obj = len(found[0])
    F = [sum((SD.renders(ag[o], ear, psd, np.random.default_rng([seed, li, o, 0, *ag_key(i)]), RENDERS)
              for i, ag in enumerate(found) if ag[o] is not None), []) for o in range(n_obj)]
    Wf = [SD.within(f, ear) for f in F]
    out = {}
    for ai, arm in enumerate(ARMS):
        for ci, c in enumerate(run_by_arm[arm]['checks'][1:], 1):
            per = []
            for o in range(n_obj):
                C = sum((SD.renders(ag[o], ear, psd, np.random.default_rng([seed, li, o, 1 + ai, ci, *ag_key(i)]),
                                    RENDERS) for i, ag in enumerate(c['words']) if ag[o] is not None), [])
                per.append(SD.cross(F[o], C, ear) - Wf[o])
            out[(arm, ci)] = per
    return seed, li, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('results')
    ap.add_argument('--procs', type=int, default=8)
    ap.add_argument('--fix-rng', action='store_true',
                    help='post hoc (2026-12-14): separate render streams per agent; the registered version shared '
                         'one stream across agents, which shrinks W(F) and offsets every arm by the same amount')
    args = ap.parse_args()
    assert A.SEG_S is None, 'unset SEQ_SEG_S for E8p words'
    d = json.loads((Path(args.results) / 'results.json').read_text())
    k = d['args']['k']
    by = {(r['cond'], r['seed']): r for r in d['runs']}
    seeds = sorted({r['seed'] for r in d['runs']})
    psd, ear_p = speech_ltas(), A.load_ear()
    jobs = [({a: by[(a, s)] for a in ARMS}, s, li, k, psd, ear_p, args.fix_rng) for s in seeds for li in range(LISTENERS)]
    with Pool(args.procs) as p:
        res = p.map(drift_job, jobs, chunksize=1)
    T = len(by[('turnover', seeds[0])]['checks']) - 1
    drift_all, drift_comm, n_comm = {}, {}, {}
    for a in ARMS:
        for s in seeds:
            for c in range(1, T + 1):
                per = np.mean([out[(a, c)] for (ss, li, out) in res if ss == s], axis=0)   # mean over listeners
                comm = np.array(by[(a, s)]['checks'][c]['test_obj']) >= BAR
                drift_all[(a, s, c)] = float(per.mean())
                n_comm[(a, s, c)] = int(comm.sum())
                drift_comm[(a, s, c)] = float(per[comm].mean()) if comm.any() else float('nan')

    def anc(a, s, c=T):
        return by[(a, s)]['checks'][c]['ancestor']

    def tst(a, s, c=T):
        return by[(a, s)]['checks'][c]['test']

    def paired(f):
        x = np.array([f(s) for s in seeds], float)
        x = x[~np.isnan(x)]
        return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x))), len(x)

    def dr(a, s):
        return drift_comm[(a, s, T)]

    out = dict(design='e8f-analysis', results=args.results, listeners=LISTENERS, renders=RENDERS, bar=BAR,
               seeds=seeds, freeze=d['args'].get('freeze'))
    print(f'E8f, {len(seeds)} seeds, freeze N = {d["args"].get("freeze")} (unvalidated ear)')
    print(f'{"arm":16s} ' + '  '.join(f'T{c}: test / anc / drift(comm, n) / drift(all)' for c in range(1, T + 1)))
    table = {}
    for a in ARMS:
        row = []
        for c in range(0, T + 1):
            te = np.mean([tst(a, s, c) for s in seeds])
            an = np.mean([anc(a, s, c) for s in seeds])
            dc = np.nanmean([drift_comm[(a, s, c)] for s in seeds]) if c else 0.0
            da = np.mean([drift_all[(a, s, c)] for s in seeds]) if c else 0.0
            nc = np.mean([n_comm[(a, s, c)] for s in seeds]) if c else float('nan')
            row.append(dict(check=c, test=te, ancestor=an, drift_comm=dc, drift_all=da, n_comm=nc))
        table[a] = row
        print(f'{a:16s} ' + '  '.join(f'T{r["check"]}: {r["test"]:.1%} / {r["ancestor"]:.1%} / '
                                      f'{r["drift_comm"]:+.3f} ({r["n_comm"]:.1f}) / {r["drift_all"]:+.3f}'
                                      for r in row))
    out['table'] = table
    out['per_seed'] = {a: {s: dict(ancestor=anc(a, s), test=tst(a, s), drift=dr(a, s),
                                   n_comm=n_comm[(a, s, T)]) for s in seeds} for a in ARMS}

    def report(name, f, rule, label):
        m, se, n = paired(f)
        ok = rule(m, se)
        out[name] = dict(diff=m, se=se, n=n, supported=bool(ok))
        print(f'{name} {label}: {m:+.4f} ± {se:.4f} (n={n}) -> {"SUPPORTED" if ok else "NOT SUPPORTED"}')
        return ok
    lo = lambda m, se: m < -2 * se          # noqa: E731
    hi = lambda m, se: m > 2 * se           # noqa: E731
    two = lambda m, se: abs(m) > 2 * se     # noqa: E731
    a1 = report('H8f-a1', lambda s: anc('turnover-frozen', s) - anc('control-frozen', s), lo,
                'ancestor T2, TF - CF < -2 SE')
    a2 = report('H8f-a2', lambda s: dr('turnover-frozen', s) - dr('control-frozen', s), hi,
                'drift T2, TF - CF > 2 SE')
    out['H8f-a'] = bool(a1 and a2)
    b1 = report('H8f-b1', lambda s: anc('turnover-frozen', s) - anc('turnover', s), two,
                'ancestor T2, TF - T, |d| > 2 SE')
    b2 = report('H8f-b2', lambda s: dr('turnover-frozen', s) - dr('turnover', s), two,
                'drift T2, TF - T, |d| > 2 SE')
    out['H8f-b'] = dict(differs_on=[n for n, ok in (('ancestor', b1), ('drift', b2)) if ok])
    report('H8f-c', lambda s: (dr('turnover-frozen', s) - dr('control-frozen', s))
           - (dr('turnover', s) - dr('control', s)), hi, 'drift, (TF - CF) - (T - C) > 2 SE')
    report('H8f-c-anc (reported)', lambda s: (anc('turnover-frozen', s) - anc('control-frozen', s))
           - (anc('turnover', s) - anc('control', s)), lo, 'ancestor, (TF - CF) - (T - C) < -2 SE')
    report('H8b-replication (reported)', lambda s: anc('turnover', s) - anc('control', s), lo,
           'ancestor T2, T - C < -2 SE')
    report('drift T - C (reported)', lambda s: dr('turnover', s) - dr('control', s), hi, 'drift T2, T - C > 2 SE')
    report('TF survives (reported)', lambda s: tst('turnover-frozen', s) - tst('turnover-frozen', s, 0) + 0.10,
           lambda m, se: m - 2 * se > 0, 'TF T2 test - T0 + 10 points, - 2 SE > 0')
    z = np.nanmean([dr('control-frozen', s) for s in seeds])      # empirical zero: words that cannot change
    mT = np.nanmean([dr('turnover', s) for s in seeds]) - z
    out['shares'] = dict(use_only=float((np.nanmean([dr('control', s) for s in seeds]) - z) / mT),
                         generations_only=float((np.nanmean([dr('turnover-frozen', s) for s in seeds]) - z) / mT))
    print(f'drift above control-frozen, relative to turnover (use + generations): control (use only) '
          f'{out["shares"]["use_only"]:.2f}, turnover-frozen (generations only) '
          f'{out["shares"]["generations_only"]:.2f}')
    if not out['H8f-b']['differs_on']:
        print('READING: TF does not differ from T on either measure -> the lifelong-relearning '
              'explanation is wrong or incomplete.')
    (Path(args.results) / ('e8f_analysis_fixrng.json' if args.fix_rng else 'e8f_analysis.json')).write_text(json.dumps(out, default=float, indent=1))


if __name__ == '__main__':
    main()
