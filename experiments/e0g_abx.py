"""
E0g: does the time-aware ear hear sequences like a human? (see EXPERIMENTS.md, E0g)

One listener (Ethan) does an ABX task on Pink Trombone words in +5 dB
speech-shaped noise: A, B, then X (a fresh token of A or B); answer A or B.
Both DTW ear variants take the identical task on the identical audio:
  v1  match step weight 1, sigma_frame 8.03 dB   (E0e)
  A1  match step weight 2, sigma_frame 9.19 dB   (E0e-A1)
An ear compares single percepts: X goes to whichever of A, B is nearer by DTW.

  build    render candidates, predict both ears, select 150 test + 6 practice
           trials, write WAVs (16 kHz, exactly the ear's input) + trials.pkl
  serve    local page at http://127.0.0.1:8766 (nothing recorded but clicks)
  analyse  registered analysis

Run:  arch -arm64 .venv/bin/python -u -m experiments.e0g_abx build|serve|analyse
"""
import experiments  # noqa: F401  (pins BLAS threads)

import argparse
import json
import pickle
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf
from numba import njit
from scipy.optimize import minimize

import experiments.e1_naming_game as E
from experiments.lib import ear_dyn as ED
from experiments.lib.ear import EAR_SR, to_ear_rate
from experiments.lib.noise import add_noise, speech_ltas
from experiments.lib.synth import (ARTICULATION_RANGES, SAMPLE_RATE, Articulation,
                                   _from_unit, render_sequence)

DIR = Path('experiments/results/e0g')
PORT = 8766
VARIANTS = {'v1': (1.0, 8.03), 'A1': (2.0, 9.19)}
CATS = ['held', '2: one differs', '3: middle differs', '3: end differs',
        '3 vs 2: middle dropped', '2 vs held']
N_CAND, PER_CAT, N_PRACTICE = 1800, 25, 6
DRAWS = 200
EASY_SIGMA = 2.0                 # "nearly noise-free" ear for the difficulty filter
EASY_RANGE = (0.55, 0.95)
TIMING_CV, JITTER, SNR = 0.10, 0.039, 5
KEYS = ['tongue_index', 'tongue_diameter', 'lips', 'velum']
SIGMA_GRID = np.arange(0.0, 15.01, 0.5)


@njit(cache=True)
def dtw_w(a, b, w):
    n, m = a.shape[0], b.shape[0]
    D = np.full((n + 1, m + 1), np.inf)
    D[0, 0] = 0.0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            s = 0.0
            for k in range(a.shape[1]):
                d = a[i - 1, k] - b[j - 1, k]
                s += d * d
            c = np.sqrt(s)
            D[i, j] = min(D[i - 1, j - 1] + w * c, D[i - 1, j] + c, D[i, j - 1] + c)
    return D[n, m] / (n + m)


def _unit(a):
    return np.array([(getattr(a, k) - ARTICULATION_RANGES[k][0]) /
                     (ARTICULATION_RANGES[k][1] - ARTICULATION_RANGES[k][0]) for k in KEYS])


def _perturb(a, m, rng):
    d = rng.normal(size=4)
    u = _unit(a) + m * d / np.linalg.norm(d)
    return E.voiced(a.with_(**{k: _from_unit(k, float(np.clip(x, 0, 1))) for k, x in zip(KEYS, u)}))


def make_pair(cat, rng):
    R = lambda: E.voiced(Articulation.random(rng))
    m = float(rng.uniform(0.05, 0.45))
    if cat == 'held':
        a = [R()]; b = [_perturb(a[0], m, rng)]
    elif cat == '2: one differs':
        a = [R(), R()]; i = int(rng.integers(2)); b = list(a); b[i] = _perturb(a[i], m, rng)
    elif cat == '3: middle differs':
        a = [R(), R(), R()]; b = list(a); b[1] = _perturb(a[1], m, rng)
    elif cat == '3: end differs':
        a = [R(), R(), R()]; i = [0, 2][int(rng.integers(2))]; b = list(a); b[i] = _perturb(a[i], m, rng)
    elif cat == '3 vs 2: middle dropped':
        a = [R(), R(), R()]; b = [a[0], a[2]]; m = float('nan')
    else:                                   # '2 vs held'
        a = [R(), R()]; b = [a[int(rng.integers(2))]]; m = float('nan')
    if rng.integers(2):                     # which word is "A" is random
        a, b = b, a
    return a, b, m


def token_audio(word, rng, psd):
    '''16 kHz audio exactly as the ear receives it (+5 dB SSN), RMS-normalized.'''
    n = len(word)
    sd = np.sqrt(np.log(1 + TIMING_CV ** 2))
    segs = 0.45 / n * np.exp(rng.normal(-sd ** 2 / 2, sd, n))
    prod = [E.voiced(a.jittered(rng, scale=JITTER)) for a in word]
    x = to_ear_rate(render_sequence(prod, segment=segs, seed=int(rng.integers(2 ** 31))),
                    SAMPLE_RATE, EAR_SR)
    y = add_noise(x, SNR, rng, psd=psd)
    return (y / np.sqrt(np.mean(y ** 2)) * 0.05).astype(np.float32)


def _cand(args):
    t, psd = args
    rng = np.random.default_rng([90, t])
    cat = CATS[t % len(CATS)]
    a, b, m = make_pair(cat, rng)
    x_is_a = bool(rng.integers(2))
    au = [token_audio(w, rng, psd) for w in (a, b, a if x_is_a else b)]
    seqs = [ED.sequence(x, EAR_SR) for x in au]
    return dict(t=t, cat=cat, m=m, x_is_a=x_is_a, words=(a, b), audio=au, seqs=seqs)


def _calib(args):
    i, psd = args
    rng = np.random.default_rng([91, i])
    w = [E.voiced(Articulation.random(rng)) for _ in range(1 + i % 3)]
    return i, [ED.sequence(token_audio(w, rng, psd), EAR_SR) for _ in range(8)]


def whiteners(cal):
    out = {}
    for v, (_, sigma) in VARIANTS.items():
        r = np.random.default_rng(92)
        toks = [ED.perceive(z, r, sigma) for i in cal for z in cal[i]]
        out[v] = ED.whitener(toks, [i for i in cal for _ in cal[i]])
    return out


def p_correct(tr, w, sigma, mu, W, seed, draws=DRAWS):
    rng = np.random.default_rng([93, tr['t'], seed])
    A, B, X = tr['seqs']
    ok = 0
    for _ in range(draws):
        pa, pb, px = [np.ascontiguousarray((ED.perceive(z, rng, sigma) - mu) @ W) for z in (A, B, X)]
        ok += (dtw_w(px, pa, w) < dtw_w(px, pb, w)) == tr['x_is_a']
    return ok / draws


def _pred(args):
    tr, wh, sigmas = args
    out = {}
    for v, (w, sig) in VARIANTS.items():
        mu, W = wh[v]
        for s in (sigmas if sigmas is not None else [sig, EASY_SIGMA]):
            out[(v, float(s))] = p_correct(tr, w, s, mu, W, int(s * 10))
    return tr['t'], out


def build():
    t0 = time.time()
    psd = speech_ltas()
    with Pool() as p:
        cal = dict(p.map(_calib, [(i, psd) for i in range(60)]))
        cands = p.map(_cand, [(t, psd) for t in range(N_CAND)])
        wh = whiteners(cal)
        preds = dict(p.map(_pred, [(c, wh, None) for c in cands], chunksize=8))
    print(f'candidates rendered and predicted ({time.time() - t0:.0f}s)')
    for c in cands:
        c['pred'] = preds[c['t']]
        c['easy'] = np.mean([c['pred'][(v, EASY_SIGMA)] for v in VARIANTS])
        c['disagree'] = abs(c['pred'][('v1', EASY_SIGMA)] - c['pred'][('A1', EASY_SIGMA)])
    test = []
    for cat in CATS:
        pool = [c for c in cands if c['cat'] == cat and EASY_RANGE[0] <= c['easy'] <= EASY_RANGE[1]]
        # balanced: the most-disagreeing trials in each direction (v1 better / A1 better)
        sgn = lambda c: c['pred'][('v1', EASY_SIGMA)] > c['pred'][('A1', EASY_SIGMA)]
        hi = sorted([c for c in pool if sgn(c)], key=lambda c: -c['disagree'])
        lo = sorted([c for c in pool if not sgn(c)], key=lambda c: -c['disagree'])
        n_lo = min(len(lo), PER_CAT // 2)
        pick = lo[:n_lo] + hi[:PER_CAT - n_lo]
        test += pick
        print(f'  {cat:24s} eligible {len(pool):4d}  selected {len(pick)} '
              f'(v1-better {len(pick) - n_lo}, A1-better {n_lo})')
    chosen = {c['t'] for c in test}
    practice = sorted([c for c in cands if c['t'] not in chosen and c['cat'] == '2 vs held'],
                      key=lambda c: -c['easy'])[:N_PRACTICE]
    order = np.random.default_rng(94).permutation(len(test))
    test = [test[i] for i in order]
    d = DIR / 'stimuli'
    (d / 'wav').mkdir(parents=True, exist_ok=True)
    for kind, lst in (('practice', practice), ('test', test)):
        for k, c in enumerate(lst):
            c['id'] = f'{kind}{k:03d}'
            for name, x in zip('ABX', c['audio']):
                sf.write(d / 'wav' / f"{c['id']}_{name}.wav", x, EAR_SR)
    for c in practice + test:
        del c['audio']
    with Pool() as p:      # predictions on the full sigma grid, for analysis and the power check
        grid = dict(p.map(_pred, [(c, wh, list(SIGMA_GRID)) for c in test], chunksize=2))
    for c in test:
        c['grid'] = grid[c['t']]
    pickle.dump(dict(practice=practice, test=test, whiteners=wh, built=time.time()),
                open(d / 'trials.pkl', 'wb'))
    print(f'wrote {len(practice)} practice + {len(test)} test trials to {d} ({time.time() - t0:.0f}s)')


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Listening test</title>
<style>
body{font:16px/1.5 -apple-system,system-ui,sans-serif;max-width:640px;margin:40px auto;padding:0 20px;color:#1f2328;background:#fff}
@media (prefers-color-scheme:dark){body{color:#e6e6e6;background:#16181c}button{color:#e6e6e6;background:#2a2d33;border-color:#444}}
button{font-size:18px;padding:14px 28px;margin:6px;border-radius:8px;border:1px solid #bbb;background:#f6f8fa;cursor:pointer}
button:disabled{opacity:.4;cursor:default}
#play{background:#257de0;color:#fff;border:none}
.row{display:flex;gap:12px;justify-content:center;margin:24px 0}
#status{text-align:center;min-height:2em;font-size:18px}
.lbl{font-weight:600;font-size:22px;text-align:center;min-height:1.6em;letter-spacing:.2em}
.muted{opacity:.7;font-size:14px}
</style></head><body>
<h2>Which one was X?</h2>
<p>Each trial plays three sounds in background noise: <b>A</b>, <b>B</b>, then <b>X</b>.
X is a new recording of either A or B. Click <b>A</b> or <b>B</b> (or press the A / B keys).
Each trial plays <b>once</b>: guess if unsure. Headphones please, at a comfortable level.</p>
<p class="muted">First 6 practice trials tell you if you were right; the 150 real ones don't. Progress is saved; you can close and resume.</p>
<div class="lbl" id="now"></div>
<div class="row"><button id="play">Play trial</button></div>
<div class="row"><button id="a" disabled>A</button><button id="b" disabled>B</button></div>
<div id="status"></div>
<script>
let st=null, t0=0, busy=false;
const $=id=>document.getElementById(id);
async function load(){st=await (await fetch('/state')).json(); show();}
function show(){
  if(st.done){$('status').textContent='All done. Thank you! You can close this page.';$('play').disabled=true;return;}
  $('status').textContent=(st.practice?'Practice ':'Trial ')+(st.index+1)+' of '+st.total;
}
function playOne(src){return new Promise(r=>{const a=new Audio(src);a.onended=r;a.play();});}
async function play(){
  if(busy||st.done)return; busy=true; $('play').disabled=true;
  for(const n of ['A','B','X']){$('now').textContent=n;await playOne('/wav/'+st.id+'_'+n+'.wav');$('now').textContent='';await new Promise(r=>setTimeout(r,450));}
  $('now').textContent='A or B?'; $('a').disabled=$('b').disabled=false; t0=performance.now();
}
async function answer(r){
  if($('a').disabled)return; $('a').disabled=$('b').disabled=true; $('now').textContent='';
  const res=await (await fetch('/answer',{method:'POST',body:JSON.stringify({id:st.id,response:r,rt_ms:performance.now()-t0})})).json();
  if(res.feedback!==undefined){$('now').textContent=res.feedback?'✓ correct':'✗ it was '+(r==='A'?'B':'A');await new Promise(r=>setTimeout(r,1200));$('now').textContent='';}
  st=res.state; show(); busy=false; $('play').disabled=st.done;
}
$('play').onclick=play; $('a').onclick=()=>answer('A'); $('b').onclick=()=>answer('B');
document.onkeydown=e=>{if(e.key==='a'||e.key==='A')answer('A');else if(e.key==='b'||e.key==='B')answer('B');else if(e.key===' '){e.preventDefault();play();}};
load();
</script></body></html>"""


def serve():
    d = DIR / 'stimuli'
    S = pickle.load(open(d / 'trials.pkl', 'rb'))
    seq = [('practice', c) for c in S['practice']] + [('test', c) for c in S['test']]
    log = DIR / 'responses.jsonl'
    done = {json.loads(l)['id'] for l in log.open()} if log.exists() else set()

    def state():
        for i, (kind, c) in enumerate(seq):
            if c['id'] not in done:
                practice = kind == 'practice'
                k = i if practice else i - len(S['practice'])
                return dict(id=c['id'], practice=practice, index=k,
                            total=len(S['practice']) if practice else len(S['test']), done=False)
        return dict(done=True)

    by_id = {c['id']: (kind, c) for kind, c in seq}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, b, ctype):
            self.send_response(200)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(b)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            if self.path == '/':
                self.send(PAGE.encode(), 'text/html; charset=utf-8')
            elif self.path == '/state':
                self.send(json.dumps(state()).encode(), 'application/json')
            elif self.path.startswith('/wav/') and '/' not in self.path[5:] and self.path.endswith('.wav'):
                f = d / 'wav' / self.path[5:]
                if f.exists():
                    self.send(f.read_bytes(), 'audio/wav')
                else:
                    self.send_error(404)
            else:
                self.send_error(404)

        def do_POST(self):
            if self.path != '/answer':
                return self.send_error(404)
            q = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            kind, c = by_id[q['id']]
            out = {}
            if q['id'] not in done and q['response'] in ('A', 'B'):
                correct = (q['response'] == 'A') == c['x_is_a']
                with log.open('a') as f:
                    f.write(json.dumps(dict(id=q['id'], kind=kind, response=q['response'],
                                            correct=correct, rt_ms=q.get('rt_ms'), time=time.time())) + '\n')
                done.add(q['id'])
                if kind == 'practice':
                    out['feedback'] = correct
            out['state'] = state()
            self.send(json.dumps(out).encode(), 'application/json')

    print(f'open http://127.0.0.1:{PORT}  (responses -> {log})')
    HTTPServer(('127.0.0.1', PORT), H).serve_forever()


def _fit_ll(y, p):
    '''max log-likelihood of y ~ logistic(a + b * logit(p)), a, b free.'''
    pc = np.clip(p, 0.005, 0.995)
    x = np.log(pc / (1 - pc))

    def nll(th):
        z = th[0] + th[1] * x
        return np.sum(np.where(y, np.logaddexp(0, -z), np.logaddexp(0, z)))
    return -minimize(nll, [0.0, 1.0], method='Nelder-Mead').fun


def matched(test, v, acc):
    """Largest grid sigma at which ear v's mean predicted accuracy is >= acc
    (0 if even the noise-free ear is below acc) and its per-trial predictions."""
    curve = np.array([np.mean([c['grid'][(v, float(s))] for c in test]) for s in SIGMA_GRID])
    ok = np.where(curve >= acc)[0]
    k = int(ok.max()) if len(ok) else 0
    return float(SIGMA_GRID[k]), np.array([c['grid'][(v, float(SIGMA_GRID[k]))] for c in test]), curve


def analyse():
    S = pickle.load(open(DIR / 'stimuli' / 'trials.pkl', 'rb'))
    resp = {r['id']: r for r in map(json.loads, (DIR / 'responses.jsonl').open()) if r['kind'] == 'test'}
    test = [c for c in S['test'] if c['id'] in resp]
    y = np.array([resp[c['id']]['correct'] for c in test])
    print(f'{len(test)} test trials answered; human accuracy {y.mean():.1%}')
    out = dict(n=len(test), human_acc=float(y.mean()), ears={})
    for v in VARIANTS:
        sig, p, curve = matched(test, v, y.mean())
        out['ears'][v] = dict(matched_sigma=sig, noise_free_acc=float(curve[0]),
                              mean_p=float(p.mean()), loglik=_fit_ll(y, p), curve=curve.tolist())
        print(f'{v}: noise-free accuracy {curve[0]:.1%}; matched sigma {sig:.1f} dB '
              f'(ear accuracy there {p.mean():.1%})'
              + ('  [human beats this ear even with zero internal noise]' if curve[0] < y.mean() else ''))
    dll = out['ears']['A1']['loglik'] - out['ears']['v1']['loglik']
    out['dll'] = dll
    out['verdict'] = 'A1' if dll > 2 else 'v1' if dll < -2 else 'inconclusive'
    print('per category (human vs ears at matched sigma):')
    for cat in CATS:
        m = np.array([c['cat'] == cat for c in test])
        row = '   '.join(f'{v} {np.mean([c["grid"][(v, out["ears"][v]["matched_sigma"])] for c, mm in zip(test, m) if mm]):.0%}'
                         for v in VARIANTS)
        print(f'  {cat:24s} human {y[m].mean():.0%}   {row}')
    print(f'primary: logLik difference A1 - v1 = {dll:+.2f} -> {out["verdict"]}')
    (DIR / 'analysis.json').write_text(json.dumps(out, indent=1, default=float))
    print(f'written {DIR / "analysis.json"}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['build', 'serve', 'analyse'])
    a = ap.parse_args()
    {'build': build, 'serve': serve, 'analyse': analyse}[a.cmd]()
