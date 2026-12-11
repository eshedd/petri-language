# Experiments

Structured, falsifiable steps toward the vision in [VISION.md](VISION.md).

## Ground rules
1. **Pre-register.** Each experiment's hypothesis, metric, threshold, and
   protocol are written here *before* it runs. A protocol changed after
   seeing results gets logged as a deviation, with the reason.
2. **Every experiment has a control**, a condition where the effect should
   *not* appear. A control that "succeeds" means the result is invalid.
3. **Multiple seeds.** Default is 10. Report the mean and spread, never
   one run.
4. **No Clever Hans.** Listeners must not succeed through side channels
   (speaker position, gaze, loudness, timing). Following Lowe et al. 2019,
   *On the Pitfalls of Measuring Emergent Communication*, measure both
   **positive signaling** (messages depend on what the speaker knows) and
   **positive listening** (the listener's behavior depends on the message).
5. **Minimal setup.** Each experiment includes only what it tests. The grid
   world and the `Mind` model come back in once they are the thing under
   test.

Code lives in `experiments/`. Shared pieces are in `experiments/lib/`.
Raw outputs go to `experiments/results/` (git-ignored); summaries get
recorded below.

## Assumptions register
Every assumption that shapes results gets an entry, a status, and the
evidence (or experiment) that would support or refute it. Statuses:
**unsupported**, **under test**, **supported** (with evidence), or
**refuted**.

### AS1: Human-like motor precision is about 5–10% jitter
- **Claim:** Speaker imprecision of about 5–10% of each control's range
  is "human-like", so it's a sensible default for agents.
- **Origin:** E0 exploratory sweep. K\* at 10 dB fell in the
  human-inventory range (≈ 5–15) at those jitter levels.
- **Status:** unsupported. **Test:** E0b.
- **Known weaknesses of the current argument:**
  1. *Capacity isn't inventory.* K\* is the *maximum* number of
     distinguishable sounds. Languages use fewer than the maximum and
     keep safety margins between categories (dispersion). Matching K\*
     to inventory size compares unlike quantities. If anything,
     human-like precision should give K\* ≥ typical inventory, not ≈.
  2. *Jitter is in control space, while human data is acoustic.*
     "% of Pink Trombone's tongue range" has no direct human
     counterpart. Human variability is measured in formants (Hz/Bark)
     and F0 (semitones).
  3. *Our ear isn't a human ear.* LPC + nearest-centroid is not human
     perception, so ear precision is a separate assumption from speaker
     precision.

## Roadmap
```
E0 (channel capacity) ─┐
                       ├─> E1 (naming game) -> E2 (dispersion) -> E3 (imitation) -> E4 (generations)
E5 (task incentive) ───┘   (text track, runs in parallel)
```
If E0 fails, bring in time-varying articulation (e.g. Samuel's synth)
before E1.

---

## E0: Can the channel carry information?
**Status:** pre-registered, not yet run.

**Question.** Before any agents exist, can a fixed ear reliably tell apart
enough distinct held articulations of the Pink Trombone port? Every later
experiment assumes it can.

**Hypothesis H0.** At 10 dB SNR, there is a set of **at least 8**
articulations that a fixed MFCC + nearest-centroid ear classifies with
**≥ 90% accuracy** on fresh renders. The criterion must hold for the
mean K\* over 10 seeds.

**Falsified if** mean K\* < 8 at 10 dB.

**Protocol (per seed).**
1. *Articulation* = (tongue index, tongue diameter, lips, velum), sampled
   uniformly over the Pink Trombone ranges, with lips kept open (≥ 0.3).
   Trachea and epiglottis are fixed. Pool: 150 random articulations.
2. Every render varies the things that shouldn't carry meaning:
   - pitch, uniform 100–250 Hz
   - tenseness, uniform 0.5–0.8
   - motor jitter, Gaussian at 2% of each articulator's range
   - white channel noise at the target SNR
3. *Ear*: 12 MFCCs (c0 dropped). Each render is RMS-normalized so
   loudness carries nothing. Features are the per-coefficient mean and
   std over time, standardized on calibration data.
4. *Calibration*: 4 renders per pool articulation, which give centroids
   and spreads. *Selection*: greedily build nested sets S₂ ⊂ S₃ ⊂ … ⊂ S₃₀.
   Each step adds the articulation that maximizes the minimum separability
   (centroid distance ÷ summed spreads) to the set so far.
5. *Test*: 6 **fresh** renders per articulation, with new seeds, nuisance
   and noise. Classify each by nearest centroid within Sₖ.
   K\* = largest k with accuracy ≥ 90%.
6. Repeat for SNR ∈ {clean, 20, 10, 5, 0} dB. Only 10 dB is
   confirmatory; the others are exploratory.

**Control.** The same test with shuffled test labels. Accuracy must sit
at chance (1/k), or the pipeline is leaking.

**Known limitations.**
- Held sounds only. This port has no constriction control, so it can't
  make fricatives, and there are no plosives either.
- A positive result says these sounds *can be told apart by a fixed
  ear*, not that agents will find them.

**Pre-run findings (smoke test, 2 seeds, pool of 30; not confirmatory).**
The pipeline check showed problems with the *instrument*, not the
hypothesis:
1. **The ear couldn't separate even 2 sounds when clean** (K\* = 1), yet
   did better at 10 dB (K\* = 2.5). Noise helping is a red flag.
2. **Cause, part 1: sample rate.** The pynktrombone tract advances one
   segment step per half-sample, so its acoustic length scales with the
   sample rate. The original Pink Trombone runs at 44.1/48 kHz. At the
   8 kHz used here (also `SAMPLE_RATE` in `pynktrombone/mouth.py`), the
   tract acts about 6× too long. Its resonances fall into the pitch range,
   and almost all energy sits below 500 Hz.
3. **Cause, part 2: pitch dominates.** Diagnostic with 12 articulations ×
   4 pitches. Ratio = between-articulation feature distance ÷ within-
   articulation (across pitch) distance; > 1 means articulation matters
   more than pitch.

   | render / ear | MFCC ratio | LPC-envelope ratio |
   |---|---|---|
   | 8 kHz / 8 kHz | 0.64 | 0.64 |
   | 48 kHz / 16 kHz | 0.78 | 1.04 |

   Even at the native sample rate, pitch moves the features about as much
   as articulation does.

**Amendment A1 (2026-12-10, agreed before the confirmatory run).**
The original protocol is now called **v1**. It is kept runnable
(`--protocol v1`) and reported for the record, but it is not the test of
H0. **v2** is the confirmatory protocol. Changes in v2:
1. **Pitch carries meaning** (design decision: preserve everything human
   languages use). Pitch (80–320 Hz, sampled on a log scale) and
   tenseness/voice quality (0.2–0.95) are now *part of the articulation*.
   They are no longer random noise.
2. **Noise sources** are now only motor jitter (2% of each range; pitch
   jittered in log space) and white channel noise.
3. **Sample rate fixed:** the synth renders at 48 kHz, its native design
   rate, and the ear listens at 16 kHz.
4. **Synth:** `experiments/lib/fastvoc.py`, a Numba port verified
   sample-for-sample identical to `pynktrombone`
   (`python -m experiments.tests.test_fastvoc`), about 170× faster.
5. **Two-channel ear:**
   - *Envelope:* LPC-envelope cepstra, 12 coefficients, mean and std over
     time. Covers vowel quality, nasality and breathiness.
   - *Pitch:* median log₂ F0 from an autocorrelation tracker.
   - *Loudness:* still normalized away.
6. **Distance:** Mahalanobis, using a pooled within-class covariance
   estimated from calibration renders only (with shrinkage). This replaces
   Euclidean distance on standardized features, so the data sets the
   weighting between channels rather than a hand choice.
7. **k_max raised from 30 to 40.** If K\* hits k_max, it is reported as
   "≥ k_max".

Unchanged: H0's threshold (mean K\* ≥ 8 at 10 dB, 90% accuracy on fresh
renders), pool of 150, 4 calibration and 6 test renders, 10 seeds, the SNR
sweep, the shuffled-label control.

Still out of scope for E0: duration (all sounds are held 0.4 s) and
anything time-varying.

**Status:** run 2026-12-10.

**Results (official, 10 seeds).**

| protocol | clean | 20 dB | 10 dB (confirmatory) | 5 dB | 0 dB | H0 |
|---|---|---|---|---|---|---|
| v1 (original, for the record) | 1.4 | 1.4 | 1.5 | 1.4 | 2.3 | falsified: instrument failure |
| **v2 (A1, confirmatory)** | ≥ 40 | ≥ 40 | **≥ 40** | ≥ 40 | ≥ 38.4 | **supported** |

- Shuffled-label control at k = 8 stayed at chance (0.11–0.15 vs 0.125)
  in every condition, so the pipeline isn't leaking.
- **H0 is supported, but every seed hit the ceiling.** In v2, K\* was
  capped at k_max = 40 down to 5 dB, and at 0 dB most seeds still
  reached 40. So the test says the channel is *not* the bottleneck at
  2% motor jitter, but it doesn't measure how wide the channel is.
- Interpretation: with precise motor control, a held-vowel channel with
  pitch and voice quality is very wide. The number that matters will be
  set by how precise the agents' motor control and perception are. That
  is an assumption we choose, so it belongs in the constraints table in
  VISION.md.

Outputs: `experiments/results/e0/*-v1`, `*-v2`; each run directory has
`results.json`, `accuracy_vs_k.png`, and `seed0_selected_set.wav` for
listening.

**Exploratory follow-ups (not pre-registered).** v2 protocol, 10 seeds,
k_max = 100, varying motor jitter, with and without voice (pitch +
tenseness). Mean K\* at 10 dB:

| motor jitter | full articulation | tract only (voice fixed) |
|---|---|---|
| 2% | ≥ 100 | 28.5 |
| 5% | 35.9 | 8.8 |
| 10% | 7.8 | 3.7 |
| 20% | 2.0 | — |

- **Speaker precision dominates.** Capacity is very sensitive to it: each
  doubling of jitter cuts K\* by about 3–5×. That's consistent with the
  rough (1/σ)^d scaling of packing distinguishable points into a
  d-dimensional control space.
- **Voice adds a lot.** Making pitch and voice quality meaningful roughly
  doubles to quadruples capacity at every precision level. That supports
  the decision to let pitch count.
- **Observation, not yet a finding:** K\* reaches the size of human
  vowel inventories (≈ 5–15, more with tones) at about 5–10% jitter.
  This is recorded as assumption **AS1** below. It is *unsupported* and
  must not be used as a default until E0b tests it.
- Shuffled-label control stayed at chance (0.09–0.16 vs 0.125)
  throughout.

**Conclusion and next step.** The channel is not the bottleneck for E1,
given reasonable precision. Precision is a free parameter that controls
capacity, so it goes in the imposed-constraints table and should be set
from human production/perception data rather than tuned. E0 is closed;
move to E1.

---

## E0b: Calibrate precision to humans (tests AS1)
**Status:** drafted. Human reference values are being collected (see
below), and they get fixed *before* any calibration run.

**Idea.** Calibrate in **acoustic space**, not control space. Pick the
jitter that makes the synth's token-to-token *acoustic* variability
match published human within-speaker variability. Then measure K\* at
that jitter. This fixes weakness 2 of AS1, and the inventory comparison
becomes a real prediction instead of a curve fit.

**Protocol sketch.**
1. Fix human reference values from the literature, with citations:
   within-speaker F1/F2 token-to-token variability for repeated vowels,
   within-speaker F0 variability (sustained vowels and lexical tones),
   and cross-linguistic inventory sizes.
2. Measure the synth's formants (LPC root-finding) and F0 for repeated
   renders of the same articulation, across a range of jitter values.
3. **Calibrated jitter** σ\* = the jitter whose median F1/F2 variability
   (in Bark) and F0 variability (in semitones) matches the human values.
   It is fit separately for tract controls and voice controls, since
   humans may be more precise in one than the other.
4. Run the E0 v2 protocol at σ\*.

**Hypotheses.**
- **H0b-1 (capacity bounds inventory):** at σ\*, tract-only K\* at
  10 dB ≥ the typical human vowel-quality inventory (median to be fixed
  from the literature in step 1). *Falsified* if K\* is below it, which
  would mean human-precision agents couldn't even support a typical
  vowel system.
- **H0b-2 (not wildly over capacity):** at σ\*, tract-only K\* at 10 dB
  ≤ 4× the largest commonly attested vowel-quality inventory. The 4×
  margin allows for unused capacity (weakness 1). *Falsified* if
  exceeded, which would suggest the synth or ear is far more precise
  than humans and that precision must be limited elsewhere (for
  example, the ear).
- AS1 counts as **supported** only if σ\* falls inside 5–10% *and* both
  H0b hypotheses hold. If σ\* lands outside that range, AS1 is
  **refuted** and σ\* replaces it as the default.

---

## E1: Do shared words form?
**Status:** drafted.

- **H1:** Two agents playing a naming game over 5 objects reach ≥ 80%
  communicative success within 500 games.
- **H1b:** In a population of 10, each object converges to one dominant
  word.
- **Control:** random success/failure feedback, which should stay near
  chance (20%).
- **Falsified if** real feedback does not clearly beat the control.

## E2: Does noise push words apart?
**Status:** drafted.

- **H2:** With channel noise, and with failing words being replaced, the
  acoustic separation between words for *different* objects grows over
  time.
- **Control:** no noise, or no replacement. Separation should stay at the
  level of the random initial words.

## E3: Can agents imitate, and does imitation spread words?
**Status:** drafted.

- **H3a:** Imitation accuracy rises with the amount of babbling. Compare
  self-babbling against a Samuel warm start.
- **H3b:** A population that imitates converges faster, and with fewer
  competing forms, than E1's population that only stores and reuses its
  own words.

## E4: Do words drift without communication breaking?
**Status:** drafted.

- **H4:** When children learn from a limited sample of adult speech
  (transmission bottleneck), words change measurably across generations
  while success stays ≥ 70%.
- **Control:** no bottleneck (children see all adult data). Drift should
  be smaller.

## E5: Does the task make talking pay off? (text track)
**Status:** drafted.

- **H5:** In a hidden-information task (one agent sees where the food is,
  the other must fetch it), agents with a discrete-symbol channel beat
  agents with a muted channel.
- **Also measure:** positive signaling and positive listening.
- **Falsified if** there is no gap. That means the task gives agents no
  reason to talk, so redesign it.
