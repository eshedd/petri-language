"""
Microphone demo ("I join in"): talk with a trained E1-A4 population.

  train   grow a population (10 agents, 5 objects, 10,000 games, E1-A4 rules)
          and save it:  experiments/results/mic/population-s<seed>.pkl
  serve   local web page (127.0.0.1 only) where you can
            - hear each object's word,
            - say a word into the microphone and see which object each agent
              thinks you meant (optionally teaching them: they store your
              token as that object, as hearers do in a game),
            - hear an agent name an object and guess which one.

Your voice goes through the same ear as the agents' (A4: auditory filters,
internal noise), optionally with the same +5 dB room noise. The 0.4 s
around the middle of your voiced sound is used, as agents' tokens are 0.4 s.
Recordings and outcomes are logged locally to experiments/results/mic/
(git-ignored; nothing leaves this machine).

Run:  arch -arm64 .venv/bin/python -u -m experiments.mic_demo train [--seed 60]
      arch -arm64 .venv/bin/python -u -m experiments.mic_demo serve [--seed 60]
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
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

import experiments.e1_naming_game as E
import experiments.e4_drift as D
from experiments.lib.ear import EAR_SR, estimate_f0_sift, hear_auditory, perceive
from experiments.lib.noise import add_noise, speech_ltas

DIR = Path('experiments/results/mic')
PAGE = Path('experiments/lib/mic_demo_page.html')
GAMES = 10_000
SEG = 0.4
PORT = 8765


def pop_path(seed):
    return DIR / f'population-s{seed}.pkl'


def train(seed):
    E.DESIGN, E.P_REINVENT, E.FAST = 'a4', 0.0, False
    t0 = time.time()
    psd = speech_ltas()
    w = D.World(seed, psd)
    print(f'agents set up ({time.time() - t0:.0f}s); playing {GAMES} games...', flush=True)
    for g in range(GAMES):
        w.game()
        if (g + 1) % 2000 == 0:
            print(f'  {g + 1} games ({time.time() - t0:.0f}s)', flush=True)
    succ = E.test(w.agents, w.channel, w.rng, D.N_OBJECTS)
    w.test_success = float(np.nanmean(succ))
    w.per_object = np.nanmean(succ, axis=(0, 1)).tolist()
    DIR.mkdir(parents=True, exist_ok=True)
    pop_path(seed).write_bytes(pickle.dumps(w))
    print(f'test success {w.test_success:.1%} (per object '
          f'{[round(x, 2) for x in w.per_object]}); saved {pop_path(seed)} '
          f'in {(time.time() - t0) / 60:.1f} min')


def wav_b64(x, sr=EAR_SR):
    buf = io.BytesIO()
    sf.write(buf, (0.1 * x / (np.sqrt(np.mean(x ** 2)) + 1e-12)).astype(np.float32),
             sr, format='WAV', subtype='PCM_16')
    return base64.b64encode(buf.getvalue()).decode()


def voiced_segment(x, sr):
    '''Central SEG seconds of the longest loud stretch (frame RMS > 25% of max).'''
    hop = int(0.02 * sr)
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    if not len(rms) or rms.max() < 1e-4:
        return None, 'no sound detected'
    loud = rms > 0.25 * rms.max()
    best, start = (0, 0), None
    for i, v in enumerate(np.append(loud, False)):
        if v and start is None:
            start = i
        elif not v and start is not None:
            best = max(best, (i - start, start))
            start = None
    n, s = best
    dur = n * hop / sr
    if dur < 0.2:
        return None, f'sound too short ({dur:.2f} s); hold the vowel for about a second'
    a, b = s * hop, (s + n) * hop
    if dur > SEG:
        mid = (a + b) // 2
        a, b = mid - int(SEG * sr / 2), mid + int(SEG * sr / 2)
    return x[a:b], None


class Demo:
    def __init__(self, seed):
        E.DESIGN, E.P_REINVENT, E.FAST = 'a4', 0.0, False
        self.w = pickle.loads(pop_path(seed).read_bytes())
        self.rng = np.random.default_rng([seed, int(time.time())])
        self.psd = self.w.channel.psd
        self.seed = seed
        stamp = time.strftime('%Y%m%d-%H%M%S')
        self.log_dir = DIR / f'session-{stamp}'
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.n = 0
        self.quiz = {}
        print('rendering the agents\' words...', flush=True)
        self.words = [[wav_b64(E.Channel.produce(a.rep[a.word[o]], self.rng))
                       if a.word[o] is not None else None for a in self.w.agents]
                      for o in range(D.N_OBJECTS)]

    def log(self, **kw):
        kw['t'] = time.time()
        with open(self.log_dir / 'log.jsonl', 'a') as f:
            f.write(json.dumps(kw) + '\n')

    def state(self):
        return dict(seed=self.seed, n_agents=len(self.w.agents), n_objects=D.N_OBJECTS,
                    test=getattr(self.w, 'test_success', None),
                    per_object=getattr(self.w, 'per_object', None), words=self.words)

    def hear(self, req):
        x = np.frombuffer(base64.b64decode(req['pcm']), dtype=np.float32).astype(np.float64)
        sr = int(req['sr'])
        self.n += 1
        sf.write(self.log_dir / f'you-{self.n:03d}.wav', x.astype(np.float32), sr)
        g = gcd(sr, EAR_SR)
        x = resample_poly(x, EAR_SR // g, sr // g)
        seg, err = voiced_segment(x, EAR_SR)
        if err:
            return dict(error=err)
        f0 = estimate_f0_sift(seg, EAR_SR)
        heard = add_noise(seg, E.SNR_DB, self.rng, psd=self.psd) if req.get('noise') else seg
        aud = hear_auditory(heard, EAR_SR)
        obj = req.get('obj')
        guesses = []
        for a in self.w.agents:
            p = perceive(aud, self.rng, E.SIGMA_DB, E.SIGMA_ST)
            guesses.append(a.recognize(p, self.rng))
            if req.get('teach') and obj is not None:
                a.store(int(obj), p)
        votes = np.bincount(guesses, minlength=D.N_OBJECTS).tolist()
        self.log(mode='speak', file=f'you-{self.n:03d}.wav', obj=obj, teach=bool(req.get('teach')),
                 noise=bool(req.get('noise')), f0=f0, guesses=guesses)
        if req.get('teach') and obj is not None:   # their words may have moved
            o = int(obj)
            self.words[o] = [wav_b64(E.Channel.produce(a.rep[a.word[o]], self.rng))
                             for a in self.w.agents]
        return dict(guesses=guesses, votes=votes, f0=None if not np.isfinite(f0) else f0,
                    segment=wav_b64(seg))

    def ask(self, req):
        k = int(self.rng.integers(len(self.w.agents)))
        o = int(self.rng.integers(D.N_OBJECTS))
        audio = self.w.agents[k].speak(o, self.rng)
        if req.get('noise'):
            audio = add_noise(audio, E.SNR_DB, self.rng, psd=self.psd)
        qid = len(self.quiz) + 1
        self.quiz[qid] = (k, o)
        return dict(id=qid, agent=k + 1, audio=wav_b64(audio))

    def answer(self, req):
        k, o = self.quiz[int(req['id'])]
        ok = int(req['choice']) == o
        self.log(mode='listen', agent=k, obj=o, choice=int(req['choice']), ok=ok,
                 noise=bool(req.get('noise')))
        return dict(correct=o, ok=ok)

    def save(self, req):
        p = self.log_dir / 'population-after-session.pkl'
        p.write_bytes(pickle.dumps(self.w))
        return dict(saved=str(p))


def serve(seed):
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
                self._send(200, page, 'text/html; charset=utf-8')
            elif self.path == '/state':
                self._send(200, json.dumps(demo.state()))
            else:
                self._send(404, '{}')

        def do_POST(self):
            req = json.loads(self.rfile.read(int(self.headers['Content-Length'])) or b'{}')
            fn = {'/hear': demo.hear, '/ask': demo.ask, '/answer': demo.answer,
                  '/save': demo.save}.get(self.path)
            if fn is None:
                return self._send(404, '{}')
            try:
                self._send(200, json.dumps(fn(req)))
            except Exception as e:   # report to the page, keep serving
                self._send(500, json.dumps(dict(error=repr(e))))

        def log_message(self, *a):
            pass

    print(f'open http://127.0.0.1:{PORT}   (log: {demo.log_dir})', flush=True)
    HTTPServer(('127.0.0.1', PORT), H).serve_forever()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['train', 'serve'])
    ap.add_argument('--seed', type=int, default=60)
    a = ap.parse_args()
    train(a.seed) if a.cmd == 'train' else serve(a.seed)


if __name__ == '__main__':
    main()
