# petri-language: Vision & Working Notes

A living document. Edit freely as the thinking changes.

## North star

A machine-generated language with an **etymology I can study**: words with
histories, sound changes, borrowings, and structure that nobody designed.

Milestones beyond that I'm excited about:
- **Talk to them.** Drop my own agent, with a microphone, into their world
  and speak their language.
- **Contact between tribes.** Grow languages in separate worlds, take down
  the walls, and watch them merge or create a contact language.
- **Writing.** See whether a script emerges, and what kind (abjad, alphabet,
  syllabary, logographic), and watch it change.

## The spirit: assert nothing but the constraints

The goal is to produce something with the traits of language **without
imposing linguistic structure**. If it's not on the list below, the agents
have to invent it.

**Refined 2026-12-12:**
- **Design the environment, not the language.** Limits on bodies, ears and
  the world (how the tract moves, noise, the cost of speaking, what there
  is to talk about) are fair game. Limits on the words themselves (fixed
  length, fixed structure) are not.
- **Make the space of possible utterances bigger than the answer, and let
  pressures choose within it.** Word length, structure and complexity
  should come out of costs and needs, not be set.
- **Human likeness is a tool, not the claim.** It's worth having where it
  makes the language more interesting, or easier for a person to hear,
  learn and speak back. Elsewhere we may deviate, but every deviation goes
  in the log below with its reason.
- The project sits among other ways communication can arise (bee dances,
  prairie-dog calls). Other channels may come later. The voice is kept
  because its sounds are ones a person can hear and roughly make.

**Priorities (2026-12-12):**
1. A language that survives and changes across generations, with traceable
   word lineages.
2. Growing size and complexity: beyond naming objects, toward relations
   (spatial, temporal, between objects), driven by a world that needs them.
3. Pressures: noise, population size, splits and contact.
4. A person learning it and cooperating with the agents.
5. Later: other channels; questions about language and consciousness.

### Deviation log (where the model departs from humans, and why)
| Deviation | Why | Since |
|---|---|---|
| One shared vocal tract; no talker differences | Simplicity; talker normalization is a separate problem | E0 |
| Voice fixed at 140 Hz, tenseness 0.6 (no prosody or tone) | Keeps the sound space small while basics are tested | E0b |
| No tongue-tip closures or frication | Not available in our Pink Trombone port | E6 draft |
| Ear's memory noise σ_m = 0 (sensory σ_s = 3.5 dB) | The human target that required 12.3 dB includes 43 mixed talkers and untrained listeners; single-voice practised listeners are at ceiling; 0–3 dB give the same results (E6-D2) | E6-R |
| Ear's sensory noise from one listener's ABX data; no ear version beat a per-category baseline | Further listening judged not worth its cost; the ear is a documented choice, not validated | E0i |
| Imitation: 1,000 babbles, each self-heard 5×; choices judged on averaged self-hearings | Single noisy judgements made copying fail (E3d–E3f) | E3e |
| Words of fixed length (2 targets, 450 ms) | Tractability. **To be replaced** by variable-length utterances with a cost of speaking | E6 |
| Words of 1–6 targets, each held 150 ms; no other timing control | Lets length vary without letting duration per sound vary too | E3v |
| Effort cost per target (λ), set by an agent-free scale, not by a task | A placeholder until time pressure grounds the cost in a task | E7 |
| Object frequency ∝ 1/rank (Zipf-like world) | Real environments mix common and rare things; needed to test whether common things get short names | E7 |
| Everyday noise fixed at +5 dB SNR speech-shaped | A typical everyday level; distance and overlapping talkers not modelled | A3 |
| Copying resets a word to the single nearest of the agent's 1,000 private babble words; no reuse of parts of known words (recorded 2026-12-14, from the audit) | de Boer-style babble lookup, kept from held vowels; cheap. Suspected cause of E9/E9s's lost structure | E6 |
| Memory: a 40-token FIFO per object at every age; adults relearn all their lives, with no critical period (recorded 2026-12-14, from the audit) | Simplicity. Humans lose plasticity with age (Lenneberg 1967; Johnson & Newport 1989), though adults still shift a little (Harrington et al. 2000) | E1 |
| **Test only (E8f, flag `--freeze N`, default off):** agents older than N games stop re-imitating (words fixed, still listening) | Age-limited plasticity (critical period; refs above). Complete freezing is stronger than in humans. Control: a frozen no-turnover arm, where nothing can change | E8f |
| **Test only (E9c, `--copiers`, default babble):** copying by refining toward the heard tokens (local search), and by reusing runs of targets from words already known | Refining is motor practice toward a heard model; reuse is the kind of part-copying iterated-learning work assumes. Control: holistic word sets must not gain structure | E9c |
| **Text track only (E5):** a small network learner (one hidden layer, one-hot inputs), which shares a symbol's meaning across situations | A learned model is one answer to the open "agent mind" question. Tabular agents can't share meaning across situations. Controls: muted channel, tabular learner | E5 |

### Imposed constraints (keep this list honest and short)
| Constraint | Status | Notes |
|---|---|---|
| A vocal tract (Pink Trombone) | built | Sounds limited to what the tract can make |
| An ear: hearing **audio only**, never the speaker's parameters | built | Listeners get only audio through the auditory model (E0d, A4), so similar sounds are hard to tell apart for real acoustic reasons |
| Imprecise motor control and perception | built | Motor jitter sets channel capacity (E0). Tract jitter calibrated to human formant variability: σ* = 3.9% with human-like tract losses (E0b, A2). Voice precision (AS2) and ear precision (AS3) are still open |
| Pitch and voice quality carry meaning | built | Tone and phonation contrasts are allowed; loudness is normalized away |
| Human-like hearing (auditory filters + internal noise) | partial | Updated 2026-12-16. **Held vowels** (A4 ear): matches human identification in quiet and at +5 dB, pessimistic at 0 dB. **Sequences** (the ear used since E6, `ear_e6r.txt`): time-aware excitation frames, DTW with warping penalty κ 0.25, sensory noise σ_s 3.5 dB from one listener's ABX data, memory noise 0 by judgment. It did not beat a per-category baseline (E0i) and benefits little from movement in noise (C2), so every result since E6 carries "unvalidated ear". One human check on whole words: Ethan learned 8 agent words to 90.6% in +5 dB noise, where agent-like listeners got 100% (EH1). |
| Limited memory, with decay | built (simple) | Updated 2026-12-16: a FIFO of the last 40 heard tokens per object, the same at every age; no decay beyond replacement. (`Mind` in `scripts/anthrop.py` is not used by any experiment.) E8f tested freezing re-imitation after an age (`--freeze`) |
| Limited attention | partial | `Mind.set_focus` |
| Noise in the channel | built | Speech-shaped noise at +5 dB SNR, everyday listening (A3; Smeds 2015, Wu 2018). Distance and overlapping speakers not modelled |
| A learning rule | built | Updated 2026-12-16. Listening: K-nearest DTW to the 40-token memory, with a metric learned from the agent's own babble. Speaking: copy by babble lookup (every 10th heard token, reset the word to the nearest of 1,000 own babble words; E3e/E6), self-monitoring redraws (E1-A3), and a shift away from a just-confused word (E1-A4; less grounded: Blevins & Wedel 2009). Under test: copying by refining and by reusing known parts (E9c) |
| Generational turnover (birth, learn from elders, death) | built | Updated 2026-12-16: the oldest agent is replaced at fixed intervals; newborns only listen at first (E4, E8, E9). Change from generations equals change from use, and they don't add up (E8f) |
| Shared incentives (cooperation pays) | partial | Updated 2026-12-16: built on the text track only (E5, E5b: a fetch task where talking pays). The audio agents still have only naming-game success |

Anything added to the simulation should either appear in this table or be
explainable as something the agents produced themselves.

## Design principles
1. **Listeners only hear the audio.** No reading the speaker's tract
   settings. This keeps perception honest and lets a human voice enter the
   world later.
2. **Log everything.** Every utterance, with speaker, intended meaning,
   context, listener interpretation, outcome, and timestamp. The etymology
   gets built from these logs.
3. **Communication must pay.** Use tasks with information asymmetry (one
   agent knows, another must act), such as the "pitch-dark cave" idea.
   Interests stay aligned, at least at first.
4. **Interpretability lives in the language, not the agent.** The agent's
   internals can be a cognitive model or a neural net. What must stay
   inspectable is the language: what was said, what it meant, how it
   changed.

## Milestone ladder
The concrete, falsifiable experiments for these milestones are in
[EXPERIMENTS.md](EXPERIMENTS.md).

Each rung should be a satisfying demo on its own.

1. **First words.** *Reached 2026-12-11 (E1-A4).* Two agents and a few objects. The speaker names an
   object and the listener picks it, through real audio.
   *Success:* reliably above chance, with distinct, stable sound-object
   pairings.
2. **Drift.** Add generations. Children learn from a limited sample of
   adult speech.
   *Success:* words change measurably over generations, and the first
   etymology tree can be drawn from the logs.
3. **Talking helps.** A task where coordination through speech beats
   acting alone (the cave).
   *Success:* words emerge for things beyond objects, like directions,
   actions, or warnings.
4. **I join in.** *First demo 2026-12-11: after teaching ~5–15 examples per
   word, agents understood Ethan 71% (from 21%); see EXPERIMENTS.md.* A
   human-controlled agent with a microphone.
   *Success:* I learn a few words and get understood.
5. **Tribes.** Separate populations, then contact.
   *Success:* a recognizable contact language, with borrowed or merged
   words.
6. **Writing.** A persistent visual channel with a reason to use it
   (messages for absent or future readers).
   *Success:* stable marks mapped to the spoken language.

## Compute roadmap
*Written 2026-12-11; numbers are order-of-magnitude guesses.*

**Today.** Nearly every game renders one 0.4 s held vowel (about 60% of
the cost) and passes it through the ear (about 15%). A full E1 run
takes 25–45 min on an M1 (4 performance + 4 efficiency cores).

**Ahead, the work grows:**

| step | what changes | rough cost vs E1 |
|---|---|---|
| pitch calibration, E0-style checks | small sweeps | lighter |
| E2 (noise pushes words apart) | same kind of game | about the same |
| moving sounds (words as sequences) | longer audio; an ear for sounds that change over time | 2–5× per game |
| imitating whole words (E3) | searching a space of movements, not 200 held sounds | 10–100× per imitation |
| generations and etymology (E4+) | full populations learning anew, many times | × tens–hundreds of generations |
| tribes and contact | several populations, then merged | × number of tribes |
| live conversation (microphone) | one render at a time | fine (faster than real time) |

Stacked together, the etymology goal is roughly 100–10,000× today's
compute.

**Levers, in order:**
1. **Batch rendering** (exact): many independent utterances side by
   side using vector instructions or a GPU. Measured on this M1:
   about 1.3–1.5×, not the 5–20× first guessed. Worth having, but not
   a lever that changes what is feasible.
2. **A validated stand-in for synth + ear:** a fast model of what the
   ear perceives (with jitter and noise) for an articulation or
   movement. Expected 100–1,000×.
   - This is the biggest lever and the biggest risk. A simple
     token-reuse shortcut already shifted E1 results by several points
     (methods check M1).
   - It needs a registered check against the real pipeline, held to a
     stricter standard than M1. Real renders stay for spot checks,
     listening and validation.
3. **More hardware:** cloud machines with many fast cores, about 10×.

**Not a priority:** further speeding up E1-style runs, which are
usable as they are.

## Open questions
- **Agent mind:** keep the psychology-inspired model, use a learned model,
  or a hybrid? Not decided. Start with whatever is simplest that can learn.
- **Learning rule for rung 1:** naming-game style updates (like Steels'
  Talking Heads), evolutionary search over tract parameters, or gradients
  through a differentiable tract?
- **Sound comparison:** spectral features (MFCC) with DTW alignment is the
  likely starting point. Waveform cross-correlation is probably too
  sensitive to pitch.
- **Sound over time:** utterances are currently one held tract shape.
  Articulation over time (moving through several shapes) is probably
  needed before anything syllable-like can appear.
- **Meaning space:** what can agents talk *about*? Objects first, then what?
- **Scale:** the Python synth runs about 4x faster than real time at 8 kHz.
  Fine for small populations; revisit for tribes.

## Related work (survey 2026-12-11; see EXPERIMENTS.md for citations used in tests)
**Known results we have rediscovered:**
- **de Boer 1999/2000** (thesis; *J Phonetics* 28:441): imitation games
  produce human-like dispersed vowel systems; noise sets inventory size;
  systems survive population turnover. He exchanged formant values
  only, with no waveform or ear.
- **Wedel 2004** (ACL SIGPHON) and **Zuidema & de Boer 2009**
  (*J Phonetics* 37:125): contrast maintained by competition or
  confusion between categories. This is our E1-A4 shift mechanism.
  Z&dB already model *signals as trajectories* and get combinatorial
  phonology from confusability, which is **the direct precedent for
  multi-sound words: read before designing that experiment.**
- **Oudeyer 2005** (*J Theor Biol* 233:435): a shared discrete sound
  code self-organizes, with an ear model on top of de Boer's vowel
  model. No naming game.
- **Steels, Talking Heads:** shared vocabularies from language games;
  humans interacted with the agents (symbolic words, not audio).
- **Verhoef 2012:** human iterated learning of whistle sound systems
  becomes combinatorial.

**Closest modern and audio work:**
- **Eloff, Räsänen, Engelbrecht, Pretorius & Kamper** (arXiv
  2111.02827): RL agents communicate through eSpeak phones over a noisy
  acoustic channel. Fixed roles, no articulators.
- **Worgan 2010** (PhD, Southampton; read 2026-12-11): the first
  real-audio, Oudeyer-style population. Cook's waveguide tract, Lyon
  cochlea (13 bins per 10 ms, reduced to 4 hand-picked bins), 10 agents
  babbling and listening, utterances of 2–4 articulatory targets.
  - Articulatory prototypes converged; the auditory space "never
    converg[ed]".
  - No meanings, success measure, noise, calibrated ear, turnover or
    DTW; parameter-sensitive.
  - Borrow: same- vs different-population distance control, ear
    ablation (cochlea vs FFT), Hill-muscle effort cost (if ever needed).
- **Zuidema & de Boer 2009** details (preprint read 2026-12-11):
  - Words are equal-length trajectories in an abstract space. Distance
    is lockstep point-by-point (no time warping). A global
    distinctiveness score is hill-climbed.
  - Superficial combinatoriality emerges at low noise; at high noise,
    signals overlap instead.
  - Measure: phonemicity = log10(E/C) (endpoint vs interior dispersion),
    compared with random repertoires. Hand-built combinatorial
    repertoires score 0.50 / 0.83 / 0.93 for 4 / 9 / 16 words.
  - Open questions they leave: does it survive time-warped hearing,
    meaning-bearing feedback, real articulators and real noise?
- Pink Trombone has been used for inversion and imitation (Südholt et
  al. DAFx 2023; a differentiable version, arXiv 2611.17181) and as an
  RL gym (PynkTromboneGym). **No multi-agent or emergent-language use
  found.**
- Cheung, Yakpo & Coupé 2022: a naming-game model of contact and the
  origin of a creole's core lexicon (symbolic). This is the nearest to
  our contact and etymology goals.

**What seems uncommon here:** the full combination of a waveform
articulatory synth, an ear calibrated to human data, speech-shaped
noise, a population naming game, pre-registered tests, a live human
teaching agents through a microphone, and (planned) inspectable word
histories. Treat individual mechanisms as known unless shown
otherwise.

## References & leads
- Pink Trombone: https://github.com/zakaton/Pink-Trombone
- Python port: https://github.com/dkadish/pynktrombone
- Modular Pink Trombone: https://github.com/yonatanrozin/Modular-Pink-Trombone
- Differentiable vocal tract: https://github.com/davidmarttila/vocal-tract-grad
- samuel: https://vvolhejn.com/blog/2026-08-17-samuel, https://github.com/vvolhejn/samuel
- Iterated learning (Simon Kirby et al.): how transmission bottlenecks
  create linguistic structure
- Luc Steels, Talking Heads / naming games: robots agreeing on a vocabulary
  without generations
- Pidgins & creoles: how real contact languages form
| 2026-12-16 | E10: sound agents get E5 task networks (speaker and fetcher MLPs) on top of their words; heard words within a learning round come from a measured confusion table (re-measured from real audio every 100 iterations), not fresh audio | The ear is too slow for 4×10⁷ heard words; networks are the E5 learner (logged there) | Test arm only; a lit arm and a muted arm control it (E10) |
| 2026-12-17 | E11: categorical hearing. Agents learn K sound categories (online competitive learning), hear words as category strings using known 150 ms boundaries, remember strings, and copy the medoid string; no shift away after a misunderstanding | Categorical perception and self-organised sound systems (Kuhl 1991; de Boer 2000; Oudeyer 2005) | Test arms only; the old agent is the default and the control (E11) |
| 2026-12-17 | E13: exemplar entrenchment. When an agent settles on a word, each target moves 30% toward its other words' nearby targets | Exemplar models (Pierrehumbert 2001; Wedel 2006); speakers reuse practised gestures | Test arm only (E13), against unchanged agents |
