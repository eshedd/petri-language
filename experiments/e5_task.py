"""
E5: does a task make talking pay, and does it give words beyond names?
(text track; see EXPERIMENTS.md, E5). No audio: a discrete symbol channel.

World: a G x G grid (moving into the edge keeps you in place). Each episode
the food is in a random cell f and the fetcher starts in another random cell
p. The speaker sees both; the fetcher knows only its own cell and the symbol
it hears.
  guide    each step the speaker sends one of V symbols, the fetcher moves
           N/S/W/E; success = reaching f within T steps; return gamma^t.
  oneshot  (the naming world, calibration) one symbol, then the fetcher
           picks a cell outright; return 1 if it is f.
  muted    the fetcher always hears symbol 0 (the speaker still learns from
           the same rewards, so its message statistics give a noise floor).
Learners (REINFORCE on the shared episode return, running-mean baseline;
Williams 1992; batches of B episodes):
  mlp  (primary) one hidden layer (H tanh units) on one-hot inputs: speaker
       sees one-hot f and one-hot p, fetcher one-hot p and one-hot symbol.
       No grid geometry is given; a symbol's effect on the fetcher is shared
       across positions through the network. Adam.
  tab  (reported) a separate softmax per input pair: speaker [f, p], fetcher
       [p, symbol]. Nothing is shared across positions.

Measures, exact from the final policies over all (f, p != f) start states
(uniform at t = 0), plus EVAL sampled episodes:
  success, return;
  listen drop     success lost when the fetcher hears the message the speaker
                  would send for another food cell (same p): positive
                  listening, behavioural (Lowe et al. 2019);
  I(m; f, p)      speaker message vs what it sees: positive signalling;
  I(m; a | p)     fetcher action vs message (CIC-like);
  name-ness       I(m; f) / I(m; f, p): how much of what a symbol says is
                  "where the food is";
  direction-ness  I(m; f - p) / I(m; f, p): how much is "where the food is
                  from you";
  REL             direction-ness - name-ness. A code private to each fetcher
                  position scores low on both. Exact reference values for
                  ideal codes (reference_codes) are printed: a 4-symbol
                  direction code and a 25-symbol name code.

Run:  python -u -m experiments.e5_task [--seeds 10 --seed0 0] [--learners mlp tab]
"""
import experiments  # noqa: F401

import argparse
import json
import os
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

G, T, GAMMA = 5, 10, 0.9
N = G * G
B, ITERS, BASE_RATE, EVAL = 1000, 4000, 0.05, 20000
LR = dict(tab=0.1, mlp=0.01)
HIDDEN = 64
MOVES = np.array([(-1, 0), (1, 0), (0, -1), (0, 1)])        # N, S, W, E (row, col)
ARMS = {'guide-V5': ('guide', 5, False), 'guide-V25': ('guide', 25, False),
        'guide-muted': ('guide', 5, True), 'oneshot-V25': ('oneshot', 25, False),
        # E5b (the dark cave): as guide, but the fetcher does not know its own cell (hears only the symbol)
        'cave-V5': ('guide', 5, False), 'cave-V25': ('guide', 25, False), 'cave-muted': ('guide', 5, True)}
BLIND = {'cave-V5', 'cave-V25', 'cave-muted'}
E5_ARMS = ('guide-V5', 'guide-V25', 'guide-muted', 'oneshot-V25')
RESULTS_DIR = Path('experiments/results/e5')
RC = np.array([(i // G, i % G) for i in range(N)])
OFF = (RC[:, None, :] - RC[None, :, :])                      # OFF[f, p] = f - p (row, col)
OFF_ID = (OFF[..., 0] + G - 1) * (2 * G - 1) + (OFF[..., 1] + G - 1)
VALID = ~np.eye(N, dtype=bool)


def softmax(x):
    e = np.exp(x - x.max(-1, keepdims=True))
    return e / e.sum(-1, keepdims=True)


def sample(P, rng):
    return np.minimum((P.cumsum(-1) > rng.random(P.shape[:-1])[..., None]).argmax(-1), P.shape[-1] - 1)


class Tab:
    def __init__(self, n1, n2, k, rng):
        self.Z = np.zeros((n1, n2, k))

    def probs(self, i, j):
        return softmax(self.Z[i, j])

    def update(self, batches):
        for i, j, a, adv in batches:
            g = -softmax(self.Z[i, j])
            g[np.arange(len(a)), a] += 1
            np.add.at(self.Z, (i, j), LR['tab'] * adv[:, None] * g)


class MLP:
    '''logits = W2 tanh(E1[i] + E2[j] + b1) + b2, Adam on the REINFORCE gradient.'''
    def __init__(self, n1, n2, k, rng):
        s = 1 / np.sqrt(2)
        self.P = dict(E1=rng.normal(0, s, (n1, HIDDEN)), E2=rng.normal(0, s, (n2, HIDDEN)),
                      b1=np.zeros(HIDDEN), W2=rng.normal(0, 1 / np.sqrt(HIDDEN), (HIDDEN, k)), b2=np.zeros(k))
        self.m = {k_: np.zeros_like(v) for k_, v in self.P.items()}
        self.v = {k_: np.zeros_like(v) for k_, v in self.P.items()}
        self.t = 0

    def _fwd(self, i, j):
        h = np.tanh(self.P['E1'][i] + self.P['E2'][j] + self.P['b1'])
        return h, softmax(h @ self.P['W2'] + self.P['b2'])

    def probs(self, i, j):
        return self._fwd(i, j)[1]

    def update(self, batches):
        gr = {k_: np.zeros_like(v) for k_, v in self.P.items()}
        for i, j, a, adv in batches:
            h, p = self._fwd(i, j)
            d = -p
            d[np.arange(len(a)), a] += 1
            d *= adv[:, None] / B                                  # ascent direction, batch mean
            gr['W2'] += h.T @ d
            gr['b2'] += d.sum(0)
            dh = (d @ self.P['W2'].T) * (1 - h ** 2)
            gr['b1'] += dh.sum(0)
            np.add.at(gr['E1'], i, dh)
            np.add.at(gr['E2'], j, dh)
        self.t += 1
        for k_ in self.P:
            self.m[k_] = 0.9 * self.m[k_] + 0.1 * gr[k_]
            self.v[k_] = 0.999 * self.v[k_] + 0.001 * gr[k_] ** 2
            mh, vh = self.m[k_] / (1 - 0.9 ** self.t), self.v[k_] / (1 - 0.999 ** self.t)
            self.P[k_] += LR['mlp'] * mh / (np.sqrt(vh) + 1e-8)


def step(p, a):
    rc = np.clip(RC[p] + MOVES[a], 0, G - 1)
    return rc[:, 0] * G + rc[:, 1]


def episodes(spk, fet, kind, muted, rng, n, intervene=False, blind=False):
    f = rng.integers(N, size=n)
    p = (f + rng.integers(1, N, size=n)) % N
    ret = np.zeros(n)
    alive = np.ones(n, bool)
    rec = []
    for t in range(T if kind == 'guide' else 1):
        m = sample(spk.probs(f, p), rng)
        heard = np.zeros_like(m) if muted else m
        if intervene and not muted:                             # message for another food cell, same p
            f2 = (p + rng.integers(1, N, size=n)) % N
            heard = sample(spk.probs(f2, p), rng)
        a = sample(fet.probs(p * 0 if blind else p, heard), rng)
        rec.append((f, p, m, heard, a, alive.copy()))
        if kind == 'guide':
            p2 = step(p, a)
            hit = alive & (p2 == f)
            ret[hit] = GAMMA ** t
            alive &= ~hit
            p = np.where(alive, p2, p)
            if not alive.any():
                break
        else:
            ret = (a == f).astype(float)
    return ret, rec


def H(P):
    P = np.clip(P, 1e-300, 1)
    return -(P * np.log2(P)).sum(-1)


def code_tables(spk, fet, V, blind=False):
    F, Pp = np.meshgrid(np.arange(N), np.arange(N), indexing='ij')
    PS = spk.probs(F.ravel(), Pp.ravel()).reshape(N, N, V)
    Pm, Mm = np.meshgrid(np.arange(N), np.arange(V), indexing='ij')
    PL = fet.probs(Pm.ravel() * 0 if blind else Pm.ravel(), Mm.ravel()).reshape(N, V, -1)
    return PS, PL


def measures(PS, PL, muted):
    V = PS.shape[-1]
    w = VALID / VALID.sum()
    H_m = H(np.einsum('fp,fpm->m', w, PS))
    H_m_fp = (w * H(PS)).sum()

    def cond_H(ids, n_ids):
        pj = np.zeros((n_ids, V))
        np.add.at(pj, ids[VALID], PS[VALID] / VALID.sum())
        pk = pj.sum(1)
        nz = pk > 0
        return (pk[nz] * H(pj[nz] / pk[nz, None])).sum()
    H_m_f = cond_H(np.repeat(np.arange(N)[:, None], N, 1), N)
    H_m_o = cond_H(OFF_ID, (2 * G - 1) ** 2)
    I_fp = H_m - H_m_fp
    I_la = 0.0
    for p in range(N):
        ph = np.eye(V)[0] if muted else PS[VALID[:, p], p].mean(0)
        I_la += (H(ph @ PL[p]) - (ph * H(PL[p])).sum()) / N
    name = (H_m - H_m_f) / I_fp if I_fp > 1e-9 else float('nan')
    direc = (H_m - H_m_o) / I_fp if I_fp > 1e-9 else float('nan')
    return dict(I_signal=float(I_fp), I_listen=float(I_la), H_m=float(H_m), name=float(name),
                direction=float(direc), REL=float(direc - name))


def reference_codes():
    '''REL etc. of ideal deterministic codes (no learning): direction = the
    larger offset component's sign (N/S/W/E), name = the food cell.'''
    o = OFF
    d = np.where(np.abs(o[..., 0]) >= np.abs(o[..., 1]), np.where(o[..., 0] < 0, 0, 1), np.where(o[..., 1] < 0, 2, 3))
    out = {}
    for name, code, V in (('direction', d, 4), ('name', np.repeat(np.arange(N)[:, None], N, 1), N)):
        PS = np.eye(V)[code] * 0.999 + 0.001 / V
        out[name] = measures(PS, np.ones((N, V, 4)) / 4, False)
    return out


def run(job):
    seed, arm, learner, iters = job
    kind, V, muted = ARMS[arm]
    blind = arm in BLIND
    ai = list(ARMS).index(arm)
    rng = np.random.default_rng([seed, 50, ai])
    Cls = MLP if learner == 'mlp' else Tab
    spk = Cls(N, N, V, np.random.default_rng([seed, 52, ai]))
    fet = Cls(1 if blind else N, V, 4 if kind == 'guide' else N, np.random.default_rng([seed, 53, ai]))
    base, curve = 0.0, []
    t0 = time.time()
    for it in range(iters):
        ret, rec = episodes(spk, fet, kind, muted, rng, B, blind=blind)
        adv = ret - base
        base += BASE_RATE * (ret.mean() - base)
        spk.update([(f[al], p[al], m[al], adv[al]) for f, p, m, _, _, al in rec])
        fet.update([((p * 0 if blind else p)[al], h[al], a[al], adv[al]) for _, p, _, h, a, al in rec])
        if it % 100 == 0 or it == iters - 1:
            curve.append((it, float((ret > 0).mean()), float(ret.mean())))
    erng = np.random.default_rng([seed, 51, ai])
    ret, _ = episodes(spk, fet, kind, muted, erng, EVAL, blind=blind)
    reti, _ = episodes(spk, fet, kind, muted, erng, EVAL, intervene=True, blind=blind)
    PS, PL = code_tables(spk, fet, V, blind)
    out = dict(seed=seed, arm=arm, learner=learner, success=float((ret > 0).mean()), ret=float(ret.mean()),
               success_intervened=float((reti > 0).mean()), curve=curve, minutes=(time.time() - t0) / 60,
               **measures(PS, PL, muted))
    out['listen_drop'] = out['success'] - out['success_intervened']
    use = PS[VALID].sum(0)
    out['symbols'] = [dict(share=float(use[m] / use.sum()),
                           mean_off=(PS[VALID][:, m] @ OFF[VALID] / max(use[m], 1e-12)).tolist())
                      for m in range(V)]
    out['speaker_code'] = PS.argmax(-1).tolist()                # most likely symbol per (f, p)
    return out


def paired(x):
    x = np.asarray(x, float)
    return float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seeds', type=int, default=10)
    ap.add_argument('--seed0', type=int, default=0)
    ap.add_argument('--iters', type=int, default=ITERS)
    ap.add_argument('--arms', nargs='+', default=list(E5_ARMS))
    ap.add_argument('--learners', nargs='+', default=['mlp', 'tab'])
    ap.add_argument('--procs', type=int, default=8)
    ap.add_argument('--tag', default='')
    args = ap.parse_args()
    t0 = time.time()
    seeds = list(range(args.seed0, args.seed0 + args.seeds))
    jobs = [(s, a, lr, args.iters) for lr in args.learners for s in seeds for a in args.arms]
    with Pool(args.procs) as p:
        res = p.map(run, jobs, chunksize=1)
    by = {(r['learner'], r['arm'], r['seed']): r for r in res}
    for lr in args.learners:
        for a in args.arms:
            rs = [by[(lr, a, s)] for s in seeds]
            print(f'{lr} {a:12s} success {np.mean([r["success"] for r in rs]):.1%}  '
                  f'listen drop {np.mean([r["listen_drop"] for r in rs]):+.1%}  '
                  f'I(m;obs) {np.mean([r["I_signal"] for r in rs]):.2f}  I(m;a|p) {np.mean([r["I_listen"] for r in rs]):.2f}  '
                  f'name {np.nanmean([r["name"] for r in rs]):.2f}  direction {np.nanmean([r["direction"] for r in rs]):.2f}  '
                  f'REL {np.nanmean([r["REL"] for r in rs]):+.2f}')
    out = dict(design='e5', G=G, T=T, gamma=GAMMA, B=B, iters=args.iters, lr=LR, hidden=HIDDEN, seeds=seeds,
               runs=res, host=os.uname().nodename)
    out['reference_codes'] = reference_codes()
    for k_, r in out['reference_codes'].items():
        print(f'reference {k_} code: name {r["name"]:.2f}  direction {r["direction"]:.2f}  REL {r["REL"]:+.2f}')
    Hy = {}

    def test(name, x, rule, label):
        m, se = paired(x)
        Hy[name] = dict(diff=m, se=se, supported=bool(rule(m, se)))
        print(f'{name} {label}: {m:+.4f} ± {se:.4f} -> {"SUPPORTED" if Hy[name]["supported"] else "NOT SUPPORTED"}')
    if set(E5_ARMS) <= set(args.arms) and len(seeds) > 1:
        for lr in args.learners:
            v = lambda a, k: np.array([by[(lr, a, s)][k] for s in seeds])   # noqa: E731
            rc = out['reference_codes']
            os_ = paired(v('oneshot-V25', 'REL') - v('guide-muted', 'REL'))
            cal = bool(rc['direction']['REL'] > 0 > rc['name']['REL'] and os_[0] + 2 * os_[1] < 0)
            Hy[f'{lr} calibration'] = dict(passed=cal, oneshot_minus_muted=os_)
            print(f'{lr} CALIBRATION (ideal codes signed right; oneshot REL - muted REL < -2 SE: '
                  f'{os_[0]:+.3f} ± {os_[1]:.3f}): {"PASSED" if cal else "FAILED"}')
            for a in ('guide-V5', 'guide-V25'):
                test(f'{lr} H5 {a}', v(a, 'success') - v('guide-muted', 'success'), lambda m, se: m > 2 * se,
                     f'success, {a} - muted > 2 SE')
                test(f'{lr} H5-sig {a}', v(a, 'I_signal') - v('guide-muted', 'I_signal'),
                     lambda m, se: m > 2 * se, 'I(m; f, p) - muted > 2 SE')
                test(f'{lr} H5-lis {a}', v(a, 'listen_drop'), lambda m, se: m > 2 * se,
                     'success lost when messages are swapped > 2 SE')
                test(f'{lr} H5-rel {a}', v(a, 'REL') - v('guide-muted', 'REL'), lambda m, se: m > 2 * se,
                     'REL - muted REL > 2 SE (the task pulls symbols toward directions)')
            test(f'{lr} H5-rel-abs guide-V25 (reported)', v('guide-V25', 'REL'), lambda m, se: abs(m) > 2 * se,
                 'REL two-sided (> 0 direction words, < 0 place names)')
    if {'guide-V25', 'cave-V25', 'cave-muted'} <= set(args.arms) and len(seeds) > 1:    # E5b
        for lr in args.learners:
            v = lambda a, k: np.array([by[(lr, a, s)][k] for s in seeds])   # noqa: E731
            gt = lambda m, se: m > 2 * se                                      # noqa: E731
            test(f'{lr} H5b-pay', v('cave-V25', 'success') - v('cave-muted', 'success'), gt,
                 'success, cave-V25 - cave-muted > 2 SE')
            test(f'{lr} H5b-lis', v('cave-V25', 'listen_drop'), gt, 'success lost when messages are swapped > 2 SE')
            test(f'{lr} H5b', v('cave-V25', 'REL') - v('guide-V25', 'REL'), gt,
                 'REL, cave-V25 - guide-V25 > 2 SE (names fail -> direction words)')
            test(f'{lr} H5b-dir', v('cave-V25', 'REL') - v('cave-muted', 'REL'), gt,
                 'REL, cave-V25 - cave-muted > 2 SE (beyond the learner prior)')
            for a in ('guide-V25', 'cave-V25', 'cave-V5'):
                print(f'{lr} {a}: symbols in use (2^H(m)) {np.mean(2 ** v(a, "H_m")):.1f}, '
                      f'REL {v(a, "REL").mean():+.2f}')
    out['hypotheses'] = Hy
    out['elapsed_s'] = time.time() - t0
    dd = RESULTS_DIR / f'{time.strftime("%Y%m%d-%H%M%S")}{args.tag}'
    dd.mkdir(parents=True, exist_ok=True)
    (dd / 'results.json').write_text(json.dumps(out, default=float))
    print(f'done in {(time.time() - t0) / 60:.1f} min; outputs in {dd}')


if __name__ == '__main__':
    main()
