"""
EH1: can a person learn the agents' current words? (see EXPERIMENTS.md, EH1)

Words: an E7u population (lambda 0, words of 1-6 targets x 150 ms; run
e7/20261213-080918-uniform). The seed with the most communicable objects
(ties: higher test success); its N_OBJ objects with the highest agent test
success; per object the medoid word over the 10 agents (articulatory DTW,
e9_features.word_dist). One speaker's word per object.

Session (fixed order, seeded): an introduction (each word twice, picture
shown), TRAIN_BLOCKS training blocks with feedback (each object twice per
block), a test block in +5 dB speech-shaped noise (TEST_NOISE per object, no
feedback), then a quiet test block (TEST_QUIET per object, no feedback).
Every token is a fresh production (motor and timing jitter) of the word,
rendered exactly as the agents hear it (16 kHz; noise as the agents hear
it, or none in the quiet block); RMS-normalised for playback.

  build    choose words, render tokens, write stimuli/ (trials.json, wav/)
  serve    local page at http://127.0.0.1:8767 (logs only clicks, response
           times and replay counts, to responses.jsonl)
  analyse  registered analysis, including agent-like model listeners given
           exactly the tokens the person heard in the introduction and
           training (lib/sound_dist reference ears; K-nearest DTW as agents)

Run:  SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -m experiments.eh1_learn build|serve|analyse
"""
import experiments  # noqa: F401

import argparse
import json
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.stats import binomtest, spearmanr

import experiments.e1_naming_game as E
from experiments.e9_features import word_dist
from experiments.lib import seq_agent as A
from experiments.lib import sound_dist as SD
from experiments.lib.ear import EAR_SR, to_ear_rate
from experiments.lib.noise import add_noise, speech_ltas
from experiments.lib.synth import SAMPLE_RATE, render_sequence

DIR = Path('experiments/results/eh1')
SOURCE = Path('experiments/results/e7/20261213-080918-uniform/results.json')
PORT = 8767
N_OBJ, INTRO, TRAIN_BLOCKS, PER_BLOCK, TEST_NOISE, TEST_QUIET = 8, 2, 4, 2, 4, 2
LEARN_BAR, PARTIAL_P, TRAIN_BAR = 0.60, 0.01, 0.75
MODEL_LISTENERS = 3
PICS = [('●', 'circle', '#d9534f'), ('■', 'square', '#2b7bd6'), ('▲', 'triangle', '#2f9e44'),
        ('★', 'star', '#e0a800'), ('◆', 'diamond', '#8e44ad'), ('✚', 'cross', '#e8590c'),
        ('☾', 'moon', '#495057'), ('♥', 'heart', '#d6336c')]


def token(word, rng, psd, noisy):
    '''One production at 16 kHz as an agent receives it (seq_agent.produce), optionally without noise.'''
    n = len(word)
    sd = np.sqrt(np.log(1 + A.TIMING_CV ** 2))
    segs = A.SEG_S * np.exp(rng.normal(-sd ** 2 / 2, sd, n))
    prod = [E.voiced(a.jittered(rng, scale=A.JITTER)) for a in word]
    x = to_ear_rate(render_sequence(prod, segment=segs, seed=int(rng.integers(2 ** 31))), SAMPLE_RATE, EAR_SR)
    return add_noise(x, A.SNR, rng, psd=psd) if noisy else x


def build():
    assert A.SEG_S == 0.15, 'set SEQ_SEG_S=0.15'
    d = json.loads(SOURCE.read_text())
    run = max(d['runs'], key=lambda r: (r['n_communicable'], r['test_success']))
    objs = list(np.argsort(run['per_object'])[::-1][:N_OBJ])
    words = []
    for o in objs:
        ws = [ag[o] for ag in run['words'] if ag[o] is not None]
        D = np.array([[word_dist(a, b) for b in ws] for a in ws])
        words.append(ws[int(np.argmin(D.sum(1)))])
    rng = np.random.default_rng(1401)
    psd = speech_ltas()
    out = DIR / 'stimuli'
    (out / 'wav').mkdir(parents=True, exist_ok=True)
    trials = []

    def add(kind, block, obj, noisy):
        x = token(SD.to_word(words[obj]), rng, psd, noisy)
        tid = f'{kind}{block}_{len(trials):03d}'
        sf.write(out / 'wav' / f'{tid}.wav', (x / np.sqrt(np.mean(x ** 2)) * 0.05).astype(np.float32), EAR_SR)
        np.save(out / 'wav' / f'{tid}.npy', x.astype(np.float32))
        trials.append(dict(id=tid, kind=kind, block=block, obj=int(obj), noisy=noisy))
    for _ in range(INTRO):
        for i in range(N_OBJ):
            add('intro', 0, i, True)
    for b in range(1, TRAIN_BLOCKS + 1):
        for i in rng.permutation(np.repeat(np.arange(N_OBJ), PER_BLOCK)):
            add('train', b, i, True)
    for i in rng.permutation(np.repeat(np.arange(N_OBJ), TEST_NOISE)):
        add('test', 1, i, True)
    for i in rng.permutation(np.repeat(np.arange(N_OBJ), TEST_QUIET)):
        add('quiet', 1, i, False)
    meta = dict(source=str(SOURCE), seed=run['seed'], objects=[int(o) for o in objs],
                agent_success=[run['per_object'][o] for o in objs], words=words,
                lengths=[len(w) for w in words], pics=PICS[:N_OBJ], trials=trials)
    (out / 'trials.json').write_text(json.dumps(meta))
    print(f'E7u seed {run["seed"]} ({run["n_communicable"]} communicable, test {run["test_success"]:.1%}); '
          f'objects {objs}; word lengths {[len(w) for w in words]}; {len(trials)} tokens -> {out}')


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Word learning</title>
<style>
:root{--fg:#1f2328;--bg:#fff;--btn:#f6f8fa;--bd:#bbb;--ok:#2f9e44;--bad:#d9534f}
@media (prefers-color-scheme:dark){:root{--fg:#e6e6e6;--bg:#16181c;--btn:#2a2d33;--bd:#444}}
body{font:16px/1.5 -apple-system,system-ui,sans-serif;max-width:680px;margin:32px auto;padding:0 16px;color:var(--fg);background:var(--bg)}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:20px 0}
.obj{font-size:34px;padding:14px 0;border-radius:10px;border:2px solid var(--bd);background:var(--btn);cursor:pointer;color:var(--fg)}
.obj small{display:block;font-size:12px;opacity:.7}
.obj:disabled{cursor:default}
.ok{border-color:var(--ok);box-shadow:0 0 0 3px var(--ok)}
.bad{border-color:var(--bad);box-shadow:0 0 0 3px var(--bad)}
.hint{border-color:#257de0;box-shadow:0 0 0 3px #257de0}
#bar{display:flex;gap:10px;justify-content:center}
#bar button{font-size:17px;padding:10px 22px;border-radius:8px;border:1px solid var(--bd);background:var(--btn);color:var(--fg);cursor:pointer}
#start{background:#257de0!important;color:#fff!important;border:none!important}
#status{text-align:center;min-height:1.6em;font-size:17px}
.muted{opacity:.7;font-size:14px}
</style></head><body>
<h2>Learn the agents' words</h2>
<p>You will hear words from the agents' language, in background noise, and learn which thing each one names.
First each word is played with its picture: click the highlighted picture to go on. Then guess which picture each
word names; in the first rounds you'll see if you were right. The last two rounds give no feedback (the very last
one has no noise). Headphones please. <b>Replay</b> is allowed but try to answer after one listen.</p>
<p class="muted">About 15 minutes. Only your clicks and response times are saved, on this computer. You can close and resume.</p>
<div id="status"></div>
<div class="grid" id="grid"></div>
<div id="bar"><button id="start">Start</button><button id="replay" disabled>Replay</button></div>
<script>
let st=null,meta=null,t0=0,replays=0,busy=false,cur=null;
const $=id=>document.getElementById(id);
function playOne(src){return new Promise(r=>{const a=new Audio(src);a.onended=r;a.onerror=r;a.play();});}
async function init(){meta=await (await fetch('/meta')).json();
  meta.pics.forEach((p,i)=>{const b=document.createElement('button');b.className='obj';b.id='o'+i;b.disabled=true;
    b.innerHTML='<span style="color:'+p[2]+'">'+p[0]+'</span><small>'+p[1]+'</small>';b.onclick=()=>answer(i);$('grid').appendChild(b);});
  st=await (await fetch('/state')).json();show();}
function label(){if(st.done)return 'All done. Thank you! You can close this page.';
  const n={intro:'Introduction',train:'Training round '+st.block+' of '+st.blocks,test:'Test (no feedback)',quiet:'Last test, no noise (no feedback)'}[st.kind];
  return n+': '+(st.index+1)+' of '+st.total;}
function clear(){document.querySelectorAll('.obj').forEach(b=>{b.classList.remove('ok','bad','hint');b.disabled=true;});}
function show(){$('status').textContent=label();if(st.done){$('start').disabled=true;$('replay').disabled=true;}}
async function trial(){if(st.done||busy)return;busy=true;clear();cur=st;replays=0;$('start').disabled=true;
  if(cur.kind==='intro')$('o'+cur.obj).classList.add('hint');
  await playOne('/wav/'+cur.id+'.wav');t0=performance.now();busy=false;$('replay').disabled=false;
  document.querySelectorAll('.obj').forEach((b,i)=>{b.disabled=(cur.kind==='intro'&&i!==cur.obj);});}
async function replay(){if(busy||!cur)return;busy=true;replays++;await playOne('/wav/'+cur.id+'.wav');busy=false;}
async function answer(i){if(busy||!cur)return;busy=true;const rt=Math.round(performance.now()-t0);
  document.querySelectorAll('.obj').forEach(b=>b.disabled=true);$('replay').disabled=true;
  const r=await (await fetch('/answer',{method:'POST',body:JSON.stringify({id:cur.id,response:i,rt_ms:rt,replays:replays})})).json();
  if(cur.kind==='train'&&r.answer!=null){$('o'+r.answer).classList.add('ok');if(i!==r.answer)$('o'+i).classList.add('bad');
    await new Promise(z=>setTimeout(z,i===r.answer?700:1600));}
  else await new Promise(r=>setTimeout(r,350));
  st=r.state;show();busy=false;cur=null;if(!st.done)trial();}
$('start').onclick=trial;$('replay').onclick=replay;
document.addEventListener('keydown',e=>{if(e.key==='r')replay();});
init();
</script></body></html>"""


def serve():
    d = DIR / 'stimuli'
    meta = json.loads((d / 'trials.json').read_text())
    seq = meta['trials']
    log = DIR / 'responses.jsonl'
    done = {json.loads(line)['id'] for line in log.open()} if log.exists() else set()
    by_id = {t['id']: t for t in seq}
    blocks = max(t['block'] for t in seq if t['kind'] == 'train')

    def state():
        for t in seq:
            if t['id'] not in done:
                same = [x for x in seq if x['kind'] == t['kind'] and x['block'] == t['block']]
                return dict(id=t['id'], kind=t['kind'], block=t['block'], blocks=blocks,
                            obj=t['obj'] if t['kind'] == 'intro' else None,
                            index=same.index(t), total=len(same), done=False)
        return dict(done=True)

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
            elif self.path == '/meta':
                self.send(json.dumps(dict(pics=meta['pics'])).encode(), 'application/json')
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
            t = by_id.get(q.get('id'))
            fb = t['obj'] if t and t['kind'] in ('intro', 'train') else None   # feedback only where registered
            if t and t['id'] not in done and isinstance(q.get('response'), int):
                with log.open('a') as f:
                    f.write(json.dumps(dict(id=t['id'], kind=t['kind'], block=t['block'], obj=t['obj'],
                                            response=q['response'], correct=q['response'] == t['obj'],
                                            rt_ms=q.get('rt_ms'), replays=q.get('replays'), time=time.time())) + '\n')
                done.add(t['id'])
            self.send(json.dumps(dict(state=state(), answer=fb)).encode(), 'application/json')

    print(f'open http://127.0.0.1:{PORT}  (responses -> {log})')
    HTTPServer(('127.0.0.1', PORT), H).serve_forever()


def analyse():
    d = DIR / 'stimuli'
    meta = json.loads((d / 'trials.json').read_text())
    resp = [json.loads(line) for line in (DIR / 'responses.jsonl').open()]
    K = len(meta['pics'])
    out = dict(design='eh1', seed=meta['seed'], objects=meta['objects'], n_responses=len(resp))
    tr = [np.mean([r['correct'] for r in resp if r['kind'] == 'train' and r['block'] == b])
          for b in range(1, TRAIN_BLOCKS + 1)]
    reach = next((b + 1 for b, a in enumerate(tr) if a >= TRAIN_BAR), None)
    test = [r for r in resp if r['kind'] == 'test']
    quiet = [r for r in resp if r['kind'] == 'quiet']
    acc = float(np.mean([r['correct'] for r in test]))
    p = binomtest(sum(r['correct'] for r in test), len(test), 1 / K, alternative='greater').pvalue
    verdict = 'LEARNABLE' if acc >= LEARN_BAR else ('PARTLY LEARNABLE' if p < PARTIAL_P else 'NOT LEARNED')
    out.update(train_blocks=tr, blocks_to_bar=reach, test_acc=acc, test_p=float(p), verdict=verdict,
               quiet_acc=float(np.mean([r['correct'] for r in quiet])) if quiet else None,
               rt_ms_test=float(np.median([r['rt_ms'] for r in test])),
               replays_test=float(np.mean([r['replays'] for r in test])))
    print(f'training accuracy by block: {" ".join(f"{a:.0%}" for a in tr)}; first block >= {TRAIN_BAR:.0%}: {reach}')
    print(f'TEST (noise, no feedback): {acc:.1%} (chance {1 / K:.1%}, p = {p:.2g}) -> {verdict}')
    print(f'quiet test: {out["quiet_acc"]:.1%}; median RT {out["rt_ms_test"]:.0f} ms; replays/trial {out["replays_test"]:.2f}')
    Ch = np.zeros((K, K))
    for r in test:
        Ch[r['obj'], r['response']] += 1
    # model listeners: same exposure (intro + training tokens), same test tokens
    psd, ear_p = speech_ltas(), A.load_ear()
    seen = [t for t in meta['trials'] if t['kind'] in ('intro', 'train')]
    tests = [t for t in meta['trials'] if t['kind'] in ('test', 'quiet')]
    audio = {t['id']: np.load(d / 'wav' / f'{t["id"]}.npy').astype(float) for t in meta['trials']}
    Cm = {('test', True): np.zeros((K, K)), ('quiet', False): np.zeros((K, K))}
    for li in range(MODEL_LISTENERS):
        ear = SD.listener(li, 0, psd, ear_p)
        rng = np.random.default_rng([1402, li])
        mem = [[] for _ in range(K)]
        for t in seen:
            mem[t['obj']].append(ear.feat(ear.raw(audio[t['id']], rng), rng, memory=True))
        for t in tests:
            x = ear.feat(ear.raw(audio[t['id']], rng))
            g = int(np.argmin([ear.dist(x, mem[o]) for o in range(K)]))
            Cm[(t['kind'], t['noisy'])][t['obj'], g] += 1 / MODEL_LISTENERS
    macc = float(np.trace(Cm[('test', True)]) / Cm[('test', True)].sum())
    mq = float(np.trace(Cm[('quiet', False)]) / Cm[('quiet', False)].sum())
    off = ~np.eye(K, dtype=bool)
    mo = Cm[('test', True)][off]
    rho = float(spearmanr(Ch[off], mo)[0]) if mo.std() > 0 and Ch[off].std() > 0 else float('nan')
    hum_obj = np.diag(Ch) / Ch.sum(1)
    po = float(spearmanr(hum_obj, meta['agent_success'])[0]) if hum_obj.std() > 0 else float('nan')
    out.update(model_test_acc=macc, model_quiet_acc=mq, confusion_rho=rho, human_per_object=hum_obj.tolist(),
               agent_per_object=meta['agent_success'], per_object_rho_vs_agents=po,
               human_confusion=Ch.tolist(), model_confusion=Cm[('test', True)].tolist())
    print(f'model listeners, same exposure: test {macc:.1%}, quiet {mq:.1%}; human - model (test) {acc - macc:+.1%}')
    print(f'confusions, human vs model (off-diagonal Spearman; nan if either makes none): {rho:+.2f}')
    print('per object, human test accuracy vs E7u agents\' own success (Spearman, descriptive): '
          f'{po:+.2f}  ' + ' '.join(f'{h:.0%}/{a:.0%}' for h, a in zip(hum_obj, meta['agent_success'])))
    (DIR / 'analysis.json').write_text(json.dumps(out, default=float, indent=1))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['build', 'serve', 'analyse'])
    {'build': build, 'serve': serve, 'analyse': analyse}[ap.parse_args().cmd]()
