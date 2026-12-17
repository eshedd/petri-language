"""
Microphone demo for sequence agents ("I join in", rung 4): talk with a
population whose words are 1-6 articulatory targets x 150 ms (E7u-style).

  train   grow populations (E7 agents at lambda 0, equal object frequencies,
          babble imitation 1,000 x 5, judge 3, ear ear_e6r.txt) and save each:
          experiments/results/mic/seq-population-s<seed>.pkl
  serve   local page (127.0.0.1 only; experiments/lib/mic_seq_page.html):
            - hear each object's word (one agent, or all of them),
            - say a word into the microphone and see which object each agent
              thinks you meant; optionally teach them (each agent stores your
              token as that object, exactly as a hearer does in a game, so
              every 10th stored token it re-imitates its own word),
            - hear an agent name an object and guess which one.

Your voice reaches the agents' sequence ear like any agent's token: the
loudest continuous stretch is kept (frame RMS > 20% of its maximum, up to
MAX_S seconds), resampled to the ear's rate, optionally with the +5 dB room
noise, then each agent's own ear (excitation frames + sensory noise,
whitened by its own babble metric, K-nearest DTW to its memories).
Recordings and outcomes are logged locally to experiments/results/mic/
(git-ignored; nothing leaves this machine).

Run:  SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m experiments.mic_seq train --seeds 3
      SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m experiments.mic_seq serve [--seed S]
      then open http://127.0.0.1:8765
"""
import experiments  # noqa: F401  (pins BLAS threads)

import argparse
import base64
import io
import json
import pickle
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from math import gcd
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from experiments import e6_moving_naming as E6
from experiments import e7_effort as E7
from experiments.lib import seq_agent as A
from experiments.lib.ear import EAR_SR
from experiments.lib.noise import add_noise, speech_ltas

DIR = Path('experiments/results/mic')
PAGE = Path('experiments/lib/mic_seq_page.html')
PORT = 8765
OBJECTS, AGENTS, GAMES = 8, 6, 3000
MAX_S, LOUD = 1.2, 0.20
NAMES = ['circle', 'square', 'triangle', 'star', 'diamond', 'cross', 'moon', 'heart']
SHAPES = ['●', '■', '▲', '★', '◆', '✚', '☾', '♥']


def pop_path(seed):
    return DIR / f'seq-population-s{seed}.pkl'


def test(agents, rng):
    succ = np.full((len(agents), len(agents), OBJECTS), np.nan)
    for si, sp in enumerate(agents):
        for o in range(OBJECTS):
            toks = [sp.speak(o, rng) for _ in range(E6.TEST_TOKENS)]
            for hi, hr in enumerate(agents):
                if hi != si:
                    succ[si, hi, o] = np.mean([hr.recognize(hr.ear.feat(hr.ear.raw(a, rng)), rng) == o for a in toks])
    return succ


def train_one(args):
    seed, psd, ear_p, games = args
    E6.OBJECTS = OBJECTS
    t0 = time.time()
    rng = np.random.default_rng([seed, 140])
    agents = [E7.Agent(np.random.default_rng([seed, 141, i]), psd, ear_p, (1000, 5, 3), 0.0) for i in range(AGENTS)]
    for g in range(games):
        s, h = rng.choice(AGENTS, 2, replace=False)
        o = int(rng.integers(OBJECTS))
        raw = agents[h].ear.raw(agents[s].speak(o, rng), rng)
        guess = agents[h].recognize(agents[h].ear.feat(raw), rng)
        if guess != o:
            agents[s].failed(o, guess, rng)
        agents[h].store(o, raw, rng, int(s))
    succ = test(agents, np.random.default_rng([seed, 142]))
    pop = dict(seed=seed, agents=agents, psd=psd, ear=ear_p, games=games, test=float(np.nanmean(succ)),
               per_object=np.nanmean(succ, axis=(0, 1)).tolist(), minutes=(time.time() - t0) / 60)
    DIR.mkdir(parents=True, exist_ok=True)
    pop_path(seed).write_bytes(pickle.dumps(pop))
    return seed, pop['test'], pop['per_object'], pop['minutes']


def train(seeds, games, procs):
    assert A.SEG_S == 0.15, 'set SEQ_SEG_S=0.15'
    psd, ear_p = speech_ltas(), A.load_ear()
    with Pool(procs or len(seeds)) as p:
        for seed, t, po, m in p.imap_unordered(train_one, [(s, psd, ear_p, games) for s in seeds]):
            print(f'seed {seed}: test success {t:.1%}, per object {[round(x, 2) for x in po]}; '
                  f'{pop_path(seed)} ({m:.0f} min)', flush=True)


def wav_b64(x, sr=EAR_SR):
    buf = io.BytesIO()
    sf.write(buf, (0.1 * x / (np.sqrt(np.mean(x ** 2)) + 1e-12)).astype(np.float32), sr, format='WAV',
             subtype='PCM_16')
    return base64.b64encode(buf.getvalue()).decode()


def voiced_stretch(x, sr):
    '''The longest loud stretch (20 ms frames, RMS > LOUD x max), capped at MAX_S around its middle.'''
    hop = int(0.02 * sr)
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    if not len(rms) or rms.max() < 1e-4:
        return None, 'no sound detected'
    loud = rms > LOUD * rms.max()
    best, start = (0, 0), None
    for i, v in enumerate(np.append(loud, False)):
        if v and start is None:
            start = i
        elif not v and start is not None:
            best = max(best, (i - start, start))
            start = None
    n, s = best
    dur = n * hop / sr
    if dur < 0.1:
        return None, f'sound too short ({dur:.2f} s)'
    a, b = s * hop, (s + n) * hop
    if dur > MAX_S:
        mid = (a + b) // 2
        a, b = mid - int(MAX_S * sr / 2), mid + int(MAX_S * sr / 2)
    return x[a:b], None


class Demo:
    def __init__(self, seed):
        self.pop = pickle.loads(pop_path(seed).read_bytes())
        E6.OBJECTS = OBJECTS
        self.agents, self.psd, self.seed = self.pop['agents'], self.pop['psd'], seed
        self.rng = np.random.default_rng([seed, int(time.time())])
        self.log_dir = DIR / f'seq-session-{time.strftime("%Y%m%d-%H%M%S")}'
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.n, self.quiz = 0, {}
        print('rendering the agents\' words...', flush=True)
        self.words = [[self.render(a, o) for a in self.agents] for o in range(OBJECTS)]

    def render(self, a, o):
        return None if a.word[o] is None else wav_b64(self._clean(a.word[o]))

    def _clean(self, word):
        '''One production as the agent says it (jitter), without room noise, for learning by ear.'''
        from experiments.eh1_learn import token
        return token(word, self.rng, self.psd, noisy=False)

    def log(self, **kw):
        kw['t'] = time.time()
        with open(self.log_dir / 'log.jsonl', 'a') as f:
            f.write(json.dumps(kw) + '\n')

    def state(self):
        return dict(seed=self.seed, n_agents=len(self.agents), n_objects=OBJECTS, names=NAMES[:OBJECTS],
                    shapes=SHAPES[:OBJECTS], test=self.pop['test'], per_object=self.pop['per_object'],
                    lengths=[[None if a.word[o] is None else len(a.word[o]) for a in self.agents]
                             for o in range(OBJECTS)], words=self.words)

    def hear(self, req):
        x = np.frombuffer(base64.b64decode(req['pcm']), dtype=np.float32).astype(np.float64)
        sr = int(req['sr'])
        self.n += 1
        sf.write(self.log_dir / f'you-{self.n:03d}.wav', x.astype(np.float32), sr)
        g = gcd(sr, EAR_SR)
        x = resample_poly(x, EAR_SR // g, sr // g)
        seg, err = voiced_stretch(x, EAR_SR)
        if err:
            return dict(error=err)
        heard = add_noise(seg, A.SNR, self.rng, psd=self.psd) if req.get('noise') else seg
        obj = req.get('obj')
        teach = bool(req.get('teach')) and obj is not None
        guesses = []
        for i, a in enumerate(self.agents):
            raw = a.ear.raw(heard, self.rng)
            guesses.append(int(a.recognize(a.ear.feat(raw), self.rng)))
            if teach:
                a.store(int(obj), raw, self.rng, -1)          # as a hearer in a game (speaker -1: the human)
        votes = np.bincount(guesses, minlength=OBJECTS).tolist()
        self.log(mode='speak', file=f'you-{self.n:03d}.wav', obj=obj, teach=teach, noise=bool(req.get('noise')),
                 seconds=len(seg) / EAR_SR, guesses=guesses)
        if teach:                                             # their words may have moved
            self.words[int(obj)] = [self.render(a, int(obj)) for a in self.agents]
        return dict(guesses=guesses, votes=votes, seconds=len(seg) / EAR_SR, segment=wav_b64(seg))

    def ask(self, req):
        k = int(self.rng.integers(len(self.agents)))
        o = int(self.rng.integers(OBJECTS))
        audio = A.produce(self.agents[k].say(o, self.rng), self.rng, self.psd) if req.get('noise') else \
            self._clean(self.agents[k].say(o, self.rng))
        qid = len(self.quiz) + 1
        self.quiz[qid] = (k, o)
        return dict(id=qid, agent=k + 1, audio=wav_b64(audio))

    def answer(self, req):
        k, o = self.quiz[int(req['id'])]
        ok = int(req['choice']) == o
        self.log(mode='listen', agent=k, obj=o, choice=int(req['choice']), ok=ok, noise=bool(req.get('noise')))
        return dict(correct=o, ok=ok)

    def save(self, req):
        p = self.log_dir / 'population-after-session.pkl'
        p.write_bytes(pickle.dumps(self.pop))
        return dict(saved=str(p))


def serve(seed):
    assert A.SEG_S == 0.15, 'set SEQ_SEG_S=0.15'
    if seed is None:                                          # the best saved population
        cands = sorted(DIR.glob('seq-population-s*.pkl'))
        seed = max((pickle.loads(p.read_bytes())['test'], int(p.stem.split('-s')[-1])) for p in cands)[1]
    demo = Demo(seed)
    page = PAGE.read_text()

    class H(BaseHTTPRequestHandler):
        def _send(self, code, body, ctype='application/json'):
            b = body.encode() if isinstance(body, str) else body
            self.send_response(code)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            if self.path == '/':
                self._send(200, PAGE.read_text(), 'text/html; charset=utf-8')
            elif self.path == '/state':
                self._send(200, json.dumps(demo.state()))
            else:
                self._send(404, '{}')

        def do_POST(self):
            req = json.loads(self.rfile.read(int(self.headers['Content-Length'])) or b'{}')
            fn = {'/hear': demo.hear, '/ask': demo.ask, '/answer': demo.answer, '/save': demo.save}.get(self.path)
            if fn is None:
                return self._send(404, '{}')
            try:
                self._send(200, json.dumps(fn(req)))
            except Exception as e:   # report to the page, keep serving
                self._send(500, json.dumps(dict(error=repr(e))))

        def log_message(self, *a):
            pass

    print(f'seed {seed}; open http://127.0.0.1:{PORT}   (log: {demo.log_dir})', flush=True)
    HTTPServer(('127.0.0.1', PORT), H).serve_forever()


def analyse(session):
    '''EM1: before / after teaching, and the cost to the group (needs the session saved with the page button).'''
    d = Path(session)
    log = [json.loads(line) for line in (d / 'log.jsonl').open()]
    speak = [r for r in log if r['mode'] == 'speak' and r['obj'] is not None]
    taught = [i for i, r in enumerate(speak) if r['teach']]
    phases = dict(before=[r for i, r in enumerate(speak) if not r['teach'] and (not taught or i < taught[0])],
                  after=[r for i, r in enumerate(speak) if not r['teach'] and taught and i > taught[-1]])
    out = dict(session=str(d), n_taught=len(taught))
    for ph, rs in phases.items():
        if not rs:
            continue
        share = float(np.mean([np.mean([g == r['obj'] for g in r['guesses']]) for r in rs]))
        maj = float(np.mean([np.bincount(r['guesses'], minlength=OBJECTS).argmax() == r['obj'] for r in rs]))
        per = {NAMES[o]: float(np.mean([np.mean([g == o for g in r['guesses']]) for r in rs if r['obj'] == o]))
               for o in sorted({r['obj'] for r in rs})}
        out[ph] = dict(attempts=len(rs), vote_share=share, majority=maj, per_object=per,
                       seconds=float(np.mean([r['seconds'] for r in rs])))
        print(f'{ph}: {len(rs)} attempts, vote share {share:.1%}, majority correct {maj:.1%} '
              f'(chance {1 / OBJECTS:.1%}); per object ' + ' '.join(f'{k} {v:.0%}' for k, v in per.items()))
    after_pop = d / 'population-after-session.pkl'
    if after_pop.exists():
        pop = pickle.loads(after_pop.read_bytes())
        E6.OBJECTS = OBJECTS
        succ = test(pop['agents'], np.random.default_rng([pop['seed'], 142]))
        out['group_after'] = float(np.nanmean(succ))
        orig = pickle.loads(pop_path(pop['seed']).read_bytes())      # re-tested the same way, not the stored value
        out['group_before'] = float(np.nanmean(test(orig['agents'], np.random.default_rng([pop['seed'], 142]))))
        print(f'agents understand each other: {out["group_before"]:.1%} before the session, '
              f'{out["group_after"]:.1%} after')
    (d / 'analysis.json').write_text(json.dumps(out, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['train', 'serve', 'analyse'])
    ap.add_argument('session', nargs='?')
    ap.add_argument('--seed', type=int, default=None)
    ap.add_argument('--seeds', type=int, default=3)
    ap.add_argument('--games', type=int, default=GAMES)
    ap.add_argument('--procs', type=int, default=None)
    ap.add_argument('--port', type=int, default=None)
    a = ap.parse_args()
    if a.port:
        global PORT
        PORT = a.port
    if a.cmd == 'train':
        train(range(a.seeds), a.games, a.procs)
    elif a.cmd == 'analyse':
        analyse(a.session)
    else:
        serve(a.seed)


if __name__ == '__main__':
    main()
