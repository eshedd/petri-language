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
- **Status: refuted (narrowly) by E0b, 2026-12-10, and replaced.**
  Human-calibrated tract precision is **σ\* = 4.2%**, just below the
  claimed 5–10%. Using the ends of the human ranges instead of their
  midpoints gives roughly 3.5–5%. The substance behind the claim
  survived, though: at σ\*, tract-only capacity (K\* ≈ 11 at 10 dB)
  covers a typical vowel inventory without being wildly over it.
  **New default: tract jitter σ\* = 4.2%** (see E0b results).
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
     precision (AS3).

### AS2: Voice (pitch / tenseness) motor precision
- **Claim:** Pitch and tenseness jitter can use the same % as the tract.
- **Status:** unsupported. **Data gap:** no published within-speaker F0
  token-to-token variability was found for held vowels or lexical tones.
  Candidate route: compute it from Xu 1997 (Mandarin tones, 8 speakers ×
  6 tokens).
- Until resolved, experiments that need human-calibrated precision use
  tract-only capacity, or report results across a range of voice jitter.

### AS3: The fixed ear is roughly as discriminating as humans
- **Claim:** LPC envelope + pitch tracker + nearest centroid is not
  much more precise than human perception.
- **Status:** unsupported. Reference points: F1 discrimination ≈ 14 Hz
  for trained listeners (Kewley-Port & Watson 1994); F0 differences
  under ≈ 1.5–3 semitones matter little in speech ('t Hart 1981).
- **Test:** not yet designed. One approach: add calibrated perceptual
  noise to the ear's features so its discrimination thresholds match
  these values.

### AS4: Environmental (channel) noise, type and level
- **What it is:** noise added to the *audio before it reaches the ear*
  (`add_noise()`). It models the acoustic world: other talkers, wind,
  distance. It is distinct from the ear's *internal* noise
  (`perceive()`), which models neural/processing imprecision and was
  calibrated in E0c.
- **Claim built into E0, E0b and E0c:** "10 dB SNR white noise" is a
  representative listening condition.
- **Status: unsupported. It was a placeholder** chosen as "moderate
  noise" when E0 was drafted, with no source. White noise is also an
  unnatural spectrum for real backgrounds.
- **Design note:** environmental noise is a property of the agents'
  world, not a human constraint. It is still likely needed as the
  pressure that pushes words apart (E2).
- **Evidence (literature check, 2026-12-10):**
  - *Everyday SNRs.* Wu et al. 2018, *Ear Hear* 39:293,
    doi:10.1097/AUD.0000000000000486: "Most SNRs (62.9%) … were
    between 2 and 14 dB"; 7.5% were below 0 dB (20 older adults with
    hearing loss). Smeds, Wolters & Rung 2015, *J Am Acad Audiol*
    26:183, doi:10.3766/jaaa.26.2.7: speech-in-babble averaged about
    5 dB, with very few situations near or below 0 dB. Pearsons,
    Bennett & Fidell 1977 (EPA-600/1-77-025): about 100% sentence
    intelligibility at ≥ 10 dB; 94% at 0 dB in a 70 dB ambient. *All
    verified.*
  - *Vowel identification in noise.* Parikh & Loizou 2005, *JASA*
    118:3874, doi:10.1121/1.2118407 (full text): 11 /hVd/ vowels, 43
    talkers, 9 listeners untrained in phonetics, headphones. 98.5% in
    quiet; **about 90% at 0 and +5 dB** in speech-shaped noise or
    4-talker babble; 74% / 60% at −5 dB. *Verified.*
  - *White noise:* no verified human vowel-identification data found.
  - *Calibration-data conditions:* Whalen & Chen 2019 was recorded in a
    sound-attenuated booth (verified). In Kewley-Port & Zheng 1999,
    "ordinary" meant more uncertainty and phonetic context, not masking
    noise (verified from the abstract). Its noise/quiet details are
    behind a paywall: unverified.
- **Status: partly supported.** Natural noise is speech-shaped or babble,
  typically +2 to +14 dB SNR (about +5 dB in babble). "10 dB white
  noise" is replaced by amendment A3.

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

*Re-run note:* after the runner was restructured (render and hear in
one worker, with per-sound noise streams), the official runs were
repeated. Numbers moved within noise (v2 at 0 dB: ≥ 39.3; v1 at 10 dB:
1.7), and every conclusion is unchanged.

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
**Status:** pre-registered 2026-12-10. Human reference values below were
fixed before any calibration code was written.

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

**Human reference values (fixed).** "Verified" means the number was
checked against the primary source text.

| quantity | value | source | status |
|---|---|---|---|
| Within-speaker F1 token-to-token variability | SD ÷ mean ≈ 4.6–5.8% (SD 11–21 Hz) | Whalen & Chen 2019, *Front. Commun.* 4:49, doi:10.3389/fcomm.2019.00049, Table 1 and text | verified |
| Within-speaker F2 token-to-token variability | SD ÷ mean ≈ 2.3–3.8% (SD 27–62 Hz) | same | verified |
| Vowel-quality inventory size | 564 languages: 2–4 in 93, 5–6 in 287, 7–14 in 184; mean "just below 6"; range 2–14 | Maddieson, WALS ch. 2, wals.info/chapter/2 | verified |
| Tone | 527 languages: none 307, simple 132, complex 88 | Maddieson, WALS ch. 13 | verified (table; the prose says 526/306) |
| Contrastive nasal vowels | 64 of 244 languages (26%) | Hajek, WALS ch. 10 | not verified against source |
| F1 discrimination threshold (trained listeners) | ≈ 14 Hz | Kewley-Port & Watson 1994, *JASA* 95:485, via author's 1995 abstract | partly verified |
| F0 discrimination in speech | ≈ 1.5–3 semitones to matter communicatively | 't Hart 1981, *JASA* 69:811 | not verified against source |
| **Within-speaker F0 production variability** | **no usable published value found** | candidate: Xu 1997, *J. Phonetics* 25:61 (would need computing) | **gap** |

Caveats on the key source: Whalen & Chen is **one speaker**, with vowels
inside words (not held vowels), 100 tokens per word per day over 3 days.
Their percentages pool two words per vowel. It's the best direct
measurement found, but it is thin. A second source would strengthen
E0b.

**Calibration targets (fixed).**
- F1 variability (SD ÷ mean) = **5%**; F2 = **3%**. These are the
  midpoints of the Whalen & Chen ranges. Using percentages makes the
  targets independent of the synth's absolute formant scale.
- Synth formants are measured the same way for every render: LPC
  (order 18 at 16 kHz) root-finding on clean renders, F1 and F2 = the
  lowest two resonances above 200 Hz with bandwidth < 400 Hz.
  Variability is the median over 100 random articulations × 20 tokens
  each.
- σ\*_tract = the tract jitter minimizing the summed squared log-ratio
  between synth and target variability over F1 and F2. The remaining
  F1/F2 mismatch is reported.
- **Voice jitter is not calibrated** because of the F0 data gap, which
  is logged as AS2. E0b therefore uses **tract-only** K\* (voice fixed,
  as in the exploratory `--fix-voice` runs).

**Hypotheses.**
- **H0b-1 (capacity covers a typical inventory):** at σ\*_tract,
  tract-only mean K\* at 10 dB ≥ **6**, the mean vowel-quality
  inventory (WALS ch. 2). *Falsified* if lower, which would mean
  human-precision agents couldn't support a typical vowel system.
- **H0b-2 (not wildly over capacity):** at σ\*_tract, tract-only mean
  K\* at 10 dB ≤ **56** (4× the largest attested inventory, 14). The
  4× margin allows for unused capacity (weakness 1). *Falsified* if
  exceeded, which would suggest the synth/ear is far more precise than
  humans and that precision must be limited elsewhere (e.g. the ear,
  AS3).
- AS1 counts as **supported** only if σ\* falls inside 5–10% *and* both
  H0b hypotheses hold. If σ\* lands outside that range, AS1 is
  **refuted** and σ\* replaces it as the default.

**Status:** run 2026-12-10 (`python -m experiments.e0b_calibrate`).

**Results.**
- **Calibration:** **σ\*_tract = 4.2%** reproduces the human targets
  almost exactly (F1 4.94% vs 5%, F2 3.03% vs 3%).
  - One jitter value fits *both* formants. That wasn't guaranteed: the
    synth's ratio of F1 to F2 variability matches the human ratio, which
    is mild independent evidence that the synth's articulation-to-
    acoustics mapping is human-like.
  - Sensitivity: the ends of the human ranges (F1 4.6–5.8%,
    F2 2.3–3.8%) map to σ ≈ 3.5–5%.
  - The robust diagnostic (MAD-based) gives σ\* = 4.8%. Occasional
    formant mislabelling inflates SD/mean a little, so this is close to,
    and slightly above, the registered estimate.
  - The synth has a variability floor of 0.19% (F1) and 0.09% (F2) at
    zero jitter, from aspiration noise. That's negligible.
- **Capacity at σ\*** (tract only, 10 seeds, k_max 100):

  | SNR | clean | 20 dB | **10 dB** | 5 dB | 0 dB |
  |---|---|---|---|---|---|
  | mean K\* | 57.3 | 31.2 | **11.2 ± 4.1** | 7.6 | 6.5 |

  - **H0b-1 (K\* ≥ 6): supported.** **H0b-2 (K\* ≤ 56): supported.**
  - The shuffled control stayed at chance.
  - Note the per-seed spread at 10 dB (3–16): capacity depends a lot on
    which articulations happen to be in the candidate pool.
- **AS1: refuted** (σ\* = 4.2% is outside 5–10%), as the pre-registered
  rule specifies. **σ\* = 4.2% becomes the default tract jitter.**

**Deviations / unregistered details.**
- The rule for failed measurements (an articulation needs ≥ 10 of 20
  tokens with both formants) wasn't pre-registered. It never triggered:
  token failure rate was 0% at every σ.
- Same random jitter directions across σ values (common random numbers),
  to reduce noise in the curve. Not specified in advance; it doesn't
  change any expected value.

**Caveats.**
- The human anchor is one speaker (Whalen & Chen 2019), with vowels in
  words rather than held.
- Voice precision is uncalibrated (AS2), so these numbers are
  tract-only.
- Ear precision is not human-calibrated (AS3). K\* could fall further
  with a human-like ear.

Outputs: `experiments/results/e0b/<run>/` (`results.json`,
`calibration.png`).

---

## E0c: Calibrate the ear to human discrimination (tests AS3)
**Status:** pre-registered 2026-12-10. Targets were fixed before any
calibration run.

**Idea.** Replace the engineering ear (LPC envelope) with a
psychoacoustic one, and set its *internal noise* so its just-noticeable
differences (JNDs) match human ones. Then re-measure capacity.

**The auditory ear (protocol v3).**
- Excitation pattern: 31 roex auditory filters spaced 1 ERB apart,
  50 Hz–7.5 kHz (Patterson 1982; ERB per Glasberg & Moore 1990), in dB,
  averaged over the held sound. Loudness is normalized.
- Pitch: SIFT tracker (Markel 1972), in semitones.
- Independent Gaussian internal noise on every channel (σ_dB) and on
  pitch (σ_st), drawn fresh on every hearing.

**Measuring the ear's JNDs.**
- Klatt-style synthetic vowels, as in the human studies. Five Peterson &
  Barney (1952) male vowels at F0 = 120 Hz, with F1, F2 or F0 shifted up
  by known amounts.
- Ideal-observer 2AFC: the JND is the shift that gives 75% correct,
  i.e. d′ = 0.954 in internal-noise units. It's computed analytically
  from noise-free percepts.
- Report the median over the five vowels.

**Human targets (fixed; all verified against abstracts).**

| | formants (F1, F2) | F0 |
|---|---|---|
| **Ordinary listening (confirmatory)** | **0.28 Bark** (Kewley-Port & Zheng 1999, *JASA* 106:2945, doi:10.1121/1.428134) | **provisional:** 0.25% (Klatt 1973 optimal steady-F0 value, doi:10.1121/1.1913333). No verified ordinary-condition value |
| Optimal, trained (reference) | F1 14 Hz, F2 1.5% (Kewley-Port & Watson 1994, doi:10.1121/1.410024) | 0.25% (Klatt 1973) |

Bark uses Traunmüller (1990): z = 26.81 f / (1960 + f) − 0.53.

**Calibration.**
1. Fit σ_dB to the F1 and F2 targets (summed squared log-ratio), with
   the pitch channel off.
2. Then fit σ_st to the F0 target, given σ_dB.
3. Report the remaining mismatches, and the F0 JND from the spectral
   channel alone. If that alone is already below the F0 target, the
   pitch channel can't fix it, and that gets reported.

**Hypothesis H0c.** With the ordinary-listening ear and E0b's tract
jitter σ\* = 4.2%, tract-only mean K\* at 10 dB ≥ **6** (mean vowel
inventory, WALS ch. 2). *Falsified* if lower: a human-like speaker and
listener couldn't support a typical vowel system.
- Also reported (not a test): K\* with the trained-listener ear, and the
  comparison with E0b's engineering-ear K\* (11.2).
- Expectation, stated for honesty: K\* will fall, because the ear gets
  coarser.

**Instrument notes (decided before calibration).**
- *Pitch tracker.* The plain autocorrelation tracker is pulled by strong
  formants: on /i/ (F1 ≈ 2·F0) it read 124.5 Hz for 120 Hz, and a 10%
  F1 shift produced a fake 0.6-semitone pitch change. That would let
  the ear "hear" formants through the pitch channel. SIFT at 4 kHz with
  LPC order 6 was chosen on instrument tests:
  - fake pitch change from formant shifts ≤ 1.3 cents
  - no false "unvoiced" readings on Pink Trombone
  - 1.3% gross errors
- The E0/E0b ears are unchanged, so those results stay reproducible.

**AS2 link.** Voice jitter is still uncalibrated, so H0c is tract-only
and the F0 calibration is provisional.

**Status:** run 2026-12-10 (`python -m experiments.e0c_ear`).

**Results.**

*Calibration.* One σ_dB can't match F1 and F2 exactly. The ear is
relatively better at F1 and worse at F2 than humans.

| ear | σ_dB | σ_st | F1 JND (ear / human) | F2 JND (ear / human) | F0 JND (ear / human) |
|---|---|---|---|---|---|
| ordinary (confirmatory) | 8.17 dB | 0.034 st | 0.24 / 0.28 Bark | 0.31 / 0.28 Bark | 0.25% / 0.25% |
| trained (reference) | 3.60 dB | 0.034 st | 10.0 / 14 Hz | 2.05% / 1.5% | 0.24% / 0.25% |

The spectral channel alone gives an F0 JND of 5.2% (ordinary) and 2.1%
(trained), so pitch discrimination comes almost entirely from the pitch
channel, as intended.

*Capacity* (tract only, jitter 4.2%, 10 seeds), mean K\*:

| ear | clean | 20 dB | **10 dB** | 5 dB | 0 dB |
|---|---|---|---|---|---|
| ordinary | 7.8 | 2.6 | **2.1** | 1.3 | 1.4 |
| trained | 21.6 | 5.6 | 3.8 | 3.4 | 2.6 |
| *(E0b engineering ear, for comparison)* | 57.3 | 31.2 | 11.2 | 7.6 | 6.5 |

- **H0c (K\* ≥ 6 at 10 dB): FALSIFIED** (K\* = 2.1). The shuffled
  control stayed at chance.

**Interpretation: the combined model is implausibly pessimistic.** Taken
at face value, a human-precision speaker and listener couldn't keep
more than about 2 held vowels apart at 10 dB SNR. That conflicts with
ordinary experience of understanding vowels in moderate noise, so at
least one component is probably mis-modelled. Candidates, roughly in
order of evidence:
1. **Synth realism: Pink Trombone's resonances are broad.** LPC-measured
   bandwidths are 138 Hz (lowest resonance) and 174 Hz (second) for
   Pink Trombone, against 74 / 102 Hz for the Klatt calibration vowels
   (synthesized at 60 / 90 Hz). Flatter spectra mean less contrast per
   formant shift than in the stimuli the ear was calibrated on. *To do:*
   compare against published human formant bandwidths (not yet
   verified), and check whether the Pink Trombone's loss parameters
   (wall/lip reflection) are physically reasonable.
2. **Double-counted uncertainty.** "Ordinary listening" thresholds
   already include costs from stimulus uncertainty and context. E0 adds
   its own uncertainty on top (many candidate categories, channel
   noise). The trained-ear numbers bound this effect: even that ear only
   reaches 3.8.
3. **Channel noise type.** White noise at 10 dB SNR puts a lot of noise
   power in the high-frequency channels, where vowels have little
   energy. Speech-shaped or babble noise would be more realistic.
4. **Frequency weighting of the ear.** The ear is relatively too good at
   F1 and too poor at F2 compared with humans (see calibration table).
   That's a sign its spectral weighting differs from human hearing.

**Diagnosis follow-up 1: Pink Trombone formant bandwidths (2026-12-10).**
- Measured directly from the tract's impulse response
  (`experiments/lib/tract_response.py`, validated on a known 60 Hz
  resonator, which read back as 60.2 Hz).
- 60 random articulations, velum closed. Median bandwidths:
  **B1 154, B2 159, B3 256 Hz.**

Human references (verified against the original pages):

| source | B1 | B2 | B3 |
|---|---|---|---|
| Fant 1972, STL-QPSR 13(2-3):28–52, Table I-C-II (closed glottis, 2 men, 8 vowels) | 29–72 | 35–61 | 42–155 |
| Fujimura & Lindqvist 1971, *JASA* 49:541 (closed glottis, B1) | 35 (semi-open) – 70 (close vowels) | | |
| Klatt 1980, *JASA* 67:971, Table I defaults (meant to include glottal losses) | 50 | 70 | 110 |

**The Pink Trombone is 2–3× too damped** even against Klatt's
speech-realistic values. The E0c calibration vowels (60/90/150 Hz) were
human-like, so the ear was tuned on sharper spectra than the synth
produces. That plausibly explains most of H0c's failure.

Loss decomposition (one loss switched off at a time):
- Lip reflection sets B1: −0.85 → −0.99 takes B1 from 154 to 47 Hz.
- Glottal reflection sets B2/B3: 0.75 → 0.99 takes B2 from 159 to 50 Hz
  and B3 from 256 to 64 Hz.
- Wall damping contributes moderately to all three.

Physics (Fant 1972): wall loss scales roughly as 1/F² and dominates B1
for low F1, while radiation scales as f². A frequency-independent lip
reflection can't reproduce both.

*Grid search* (40 articulations, target = Klatt defaults): glottal
reflection **0.90**, lip reflection **−0.97**, wall damping **0.999**
(unchanged) gives median **56 / 76 / 106 Hz**. Simple constants are
enough to match the medians. Matching per-vowel patterns would need
frequency-dependent losses.

**Amendment A2 (2026-12-10, registered before any re-run): human-like
tract losses.**
- The articulation renderer (`experiments/lib/synth.py`) now uses
  glottal reflection 0.90, lip reflection −0.97 and wall damping 0.999
  by default (median bandwidths 56/76/106 Hz, close to Klatt's
  50/70/110).
- `fastvoc` keeps the original Pink Trombone constants as *its*
  defaults, so the sample-exact equivalence test stays meaningful.
- Pass `losses=ORIGINAL_LOSSES` to `render()` to get the original
  sound.
- **Re-runs under A2, with the pre-registered hypotheses and thresholds
  unchanged:**
  - E0b: recalibrate σ\*_tract, then H0b-1 (K\* ≥ 6) and H0b-2 (≤ 56).
  - E0c: the ear calibration uses Klatt stimuli, so σ_dB and σ_st don't
    change. Re-run capacity at the new σ\*_tract and test H0c (K\* ≥ 6).
- Earlier results (original losses) stay in the record as they are.
- Stated expectation: sharper resonances should raise K\*.

**Re-runs under A2 (2026-12-10).**

*E0b:* σ\*_tract = **3.9%** (F1 5.04%, F2 2.98%). Tract-only K\* at
10 dB = **9.2 ± 3.5**, so **H0b-1 and H0b-2 are still supported**, and
AS1 stays refuted (3.9% is outside 5–10%). **New default tract jitter:
3.9%.**
- The robust diagnostic now diverges more: σ\* = 5.3%. With sharper
  resonances, formant mislabelling between tokens seems more common,
  which inflates SD/mean.
- The pre-registered estimate stands. The gap means the calibrated
  value is uncertain at about ±1.5 percentage points.

*E0c* (ear calibration unchanged; tract jitter 3.9%). Mean K\*:

| ear | clean | 20 dB | **10 dB** | 5 dB | 0 dB |
|---|---|---|---|---|---|
| ordinary | 9.1 | 3.8 | **2.4** | 1.6 | 1.8 |
| trained | 28.6 | 7.4 | 4.8 | 4.9 | 4.3 |

- **H0c: still FALSIFIED** (2.4 < 6). The shuffled control stayed at
  chance.
- Human-like bandwidths raised K\* only modestly (ordinary ear:
  2.1 → 2.4 at 10 dB; 7.8 → 9.1 clean). **Over-damping was not the
  main cause.**
- New observation: **in quiet, the ordinary ear clears the bar**
  (K\* = 9.1 ≥ 6). Capacity collapses as soon as white channel noise is
  added (9.1 → 3.8 at 20 dB). So the leading suspect is now the
  **channel noise model** (candidate 3). White noise has a flat
  spectrum, while vowel energy falls with frequency, so it swamps the
  F2–F3 region where many vowel contrasts live, even at 20 dB SNR.
  Natural backgrounds (speech-shaped noise, babble) are tilted toward
  low frequencies.

**Amendment A3 (2026-12-10, registered before running): grounded test
H0c′.**
- **Noise:** speech-shaped noise (SSN) with the long-term average
  spectrum of the agents' own speech. That's 500 random full
  articulations (A2 synth, rendered at 48 kHz, heard at 16 kHz),
  Welch-averaged. Noise is Gaussian, spectrally shaped, and drawn fresh
  for every presentation. This mirrors how speech-shaped noise is built
  from a talker's recordings in human studies (e.g. Parikh & Loizou
  2005).
- **Level:** **+5 dB SNR (confirmatory)**: the everyday babble average
  (Smeds et al. 2015), inside the typical range (Wu et al. 2018), and in
  the human benchmark's ≈ 90% zone. Sweep: clean, 20, 10, 5, 0, −5 dB
  (exploratory apart from +5).
- **Speaker / ear:** A2 synth, tract jitter 3.9% (E0b under A2), voice
  fixed (tract-only). Ordinary-listening ear (σ_dB = 8.169,
  σ_st = 0.0342) is confirmatory; the trained ear is a reference.
- **H0c′:** mean K\* (≥ 90% correct) at +5 dB SSN ≥ **6** (WALS ch. 2
  mean inventory, used as a floor; see provenance below).
- **Reference, not a test:** humans identify 11 natural vowels at about
  90% at 0 to +5 dB (Parikh & Loizou 2005). Our held, static sounds lack
  natural vowels' formant movement and duration cues, so K\* is
  *expected* to fall below 11.
- The original H0c (10 dB white noise) stays falsified, as recorded.

**H0c′ results (A3, 2026-12-10).** Speech-shaped noise from the agents'
LTAS, tract jitter 3.9%, A2 synth, 10 seeds. Mean K\*:

| ear | clean | 20 dB | 10 dB | **+5 dB** | 0 dB | −5 dB |
|---|---|---|---|---|---|---|
| ordinary (confirmatory) | 9.1 | 5.9 | 3.2 | **1.8** | 1.3 | 1.0 |
| trained (reference) | 28.6 | 17.9 | 9.2 | 6.3 | 3.1 | 2.0 |

- **H0c′ (K\* ≥ 6 at +5 dB SSN): FALSIFIED** (K\* = 1.8). The
  shuffled control stayed at chance.
- Speech-shaped noise is only slightly kinder than white noise
  (ordinary ear at 10 dB: 3.2 vs 2.4). **The noise type was not the
  main cause.**
- Against the human benchmark (11 natural vowels at ≈ 90% at 0 to
  +5 dB; Parikh & Loizou 2005), the ordinary-ear model is about 5× too
  pessimistic in noise. Missing dynamic and duration cues can't
  plausibly explain all of that.
- **Where the problem could be:** (a) the ear's behaviour *in noise*
  (it was calibrated only in quiet); (b) the speaker side (Pink
  Trombone vowels plus jitter); (c) the task (a greedy set of static
  articulations drawn from a random pool vs a language's dispersed
  vowel system).
- **Next diagnostic (proposed):** run the ear alone on human-like
  stimuli, i.e. Klatt vowels with Peterson & Barney formants, in the
  same speech-shaped noise. Measure identification accuracy and compare
  directly with Parikh & Loizou. If the ear reaches about 90% at +5 dB,
  the ear is fine and the problem is on the speaker/task side. If not,
  the ear's noise model is wrong.

**E0d: Ear-only benchmark (registered 2026-12-10, before running).**
Isolates the listener from the speaker, using human-like stimuli and a
direct human comparison.
- **Stimuli:** Klatt cascade vowels (`experiments/lib/klatt.py`) for
  the 10 Peterson & Barney (1952) male vowels (i ɪ ɛ æ ɑ ɔ ʊ u ʌ ɝ;
  F1–F3 as widely reproduced from their table, *not re-checked against
  the original*). Held for 0.4 s, F0 = 120 Hz.
  - Token-to-token variability: F1 × (1 + N(0, 5%)), F2 and F3 ×
    (1 + N(0, 3%)). These are the human within-speaker values (Whalen
    & Chen 2019; F3 assumed equal to F2).
- **Noise:** speech-shaped noise from the LTAS of this stimulus set (as
  in Parikh & Loizou 2005). SNRs: clean, 10, 5, 0, −5 dB.
- **Listener:** exactly the E0 v3 pipeline: auditory ear with internal
  noise, a Mahalanobis whitener and centroids learned from 4
  calibration presentations per vowel, nearest-centroid identification
  of 6 fresh test presentations per vowel. 10 seeds (600 test trials per
  SNR). Ordinary ear (σ_dB 8.169) is confirmatory; the trained ear
  (3.601) is a reference.
- **Human reference:** Parikh & Loizou 2005: 98.5% in quiet, ≈ 90% at
  0 and +5 dB (11 natural /hVd/ vowels, 43 talkers). Our stimuli are
  *easier* in one way (a single talker) and *harder* in another (no
  formant movement or duration cues).
- **H-ear:** ordinary-ear identification accuracy at +5 dB SSN
  ≥ **75%** (the human ≈ 90% minus an allowance for missing dynamic
  cues).
  - *Supported* → the ear is roughly human in noise, and H0c′'s
    shortfall comes from the speaker or task side.
  - *Falsified* → the ear's noise handling is too pessimistic.
- Chance is 10%. Shuffled-label control as before.

**E0d results (2026-12-10).** Identification accuracy over 10 vowels
(chance 10%), 10 seeds × 60 test trials. The shuffled control was at
chance throughout.

| ear | clean | +10 | **+5 dB** | 0 | −5 |
|---|---|---|---|---|---|
| ordinary (confirmatory) | 66.2% | 47.2% | **34.7%** | 20.7% | 14.7% |
| trained (reference) | 91.7% | 86.5% | 71.0% | 46.8% | 22.8% |
| human (Parikh & Loizou 2005) | 98.5% | – | ≈ 90% | ≈ 90% | 60–74% |

- **H-ear: FALSIFIED** (34.7% < 75%). The listener pipeline is far too
  pessimistic, **even in quiet**. So H0c′'s shortfall is at least
  partly in the listener, not only the speaker or task.
- Top confusions at +5 dB: ɛ→æ, ɑ→ʌ, ʊ→u, æ→ɛ, u→ʊ, ɪ→ɛ. These are
  neighbouring vowels, as in human confusion data.

*Exploratory follow-ups (not registered).* Accuracy at clean / +5 dB:

| condition | ordinary ear | trained ear |
|---|---|---|
| as registered (4 learning examples per vowel, human jitter) | 66 / 35% | 92 / 71% |
| 40 learning examples per vowel | 88 / 61% | 96.5 / **91%** |
| no production jitter | 74 / 37% | 98.5 / 81% |
| 40 examples, no jitter | 95 / 66% | 100 / 98% |

- **The amount of learning matters a lot.** Learning each category from
  4 examples is a severe handicap: ordinary ear in quiet goes 66% →
  88% with 40 examples. Humans have heard their vowels thousands of
  times. **This affects E0 too**: E0 learns each sound from 4 examples
  (`--cal-reps 4`), so every K\* so far is likely an underestimate for
  a well-practised listener. How much learning the listener gets is an
  unregistered design parameter, and it belongs with the memory
  constraint, not the ear.
- **The "ordinary" internal noise is too large for identification in
  noise,** even with ample learning (61% vs human ≈ 90% at +5 dB). The
  **trained-ear noise with ample learning matches the human benchmark**
  (96.5% vs 98.5% clean; 91% vs 90% at +5 dB).
- *Interpretation:* Kewley-Port & Zheng's "ordinary" threshold reflects
  higher task uncertainty and context load (memory, attention). That
  raises a discrimination threshold without being per-presentation
  sensory noise. Modelling it as Gaussian noise added to every percept
  probably double-counts difficulty in identification. This is a
  hypothesis, not yet tested.

**Amendment A4 (2026-12-10, registered before running): listener
calibrated on vowel identification in noise.**
- **Learning amount** is an explicit parameter: the listener learns
  each category from **L = 40 examples** (a well-practised listener;
  previously 4, unexamined). This applies to the E0d calibration and to
  E0 (`--cal-reps 40`). L = 100 is run as an exploratory sensitivity
  check.
- **Ear calibration:** with L = 40, the internal noise σ_dB is fitted
  (bisection, 20 seeds, common random numbers) so that E0d
  identification accuracy at **+5 dB SSN = 90%** (Parikh & Loizou
  2005). σ_st stays at 0.0342 (pitch JND, E0c).
- **Out-of-fit checks, reported, not pass/fail:** accuracy in quiet
  (human 98.5%) and at 0 dB (human ≈ 90%).
- The JND targets of E0c are **no longer the calibration targets.**
  The fitted ear's JNDs are reported for comparison.
- **H0c″:** with the A4 listener, the A2 synth, tract jitter 3.9%,
  voice fixed, and SSN from the agents' LTAS, **mean K\* at +5 dB ≥ 6**
  (10 seeds, the same E0 v3 pipeline). Reference: 11 vowels at ≈ 90%
  for humans.
- Because the human benchmark is now used to *set* the ear, E0d can no
  longer *validate* it. H0c″ tests the agents' sound space, not the ear.

**A4 results (2026-12-10).**

*Ear calibration (L = 40, 20 seeds):* fitted **σ_dB = 4.02 dB**
(σ_st = 0.0342). Identification of the 10 lab vowels:

| | clean | +10 | +5 (fit) | 0 | −5 |
|---|---|---|---|---|---|
| fitted listener | 97.1% | 96.2% | 90.1% | 71.2% | 39.5% |
| human (Parikh & Loizou 2005) | 98.5% | – | ≈ 90% | ≈ 90% | 60–74% |

- **Quiet (out of fit): matches** (97.1% vs 98.5%).
- **0 dB (out of fit): too low** (71% vs ≈ 90%). The model's accuracy
  falls faster with noise than human accuracy. Plausible reasons:
  natural vowels' dynamic and duration cues, which help most in noise,
  and multi-talker training in the human study. **Treat results below
  +5 dB as pessimistic.**
- **Fitted ear's JNDs:** F1 0.115 bark (11.2 Hz), F2 0.153 bark (2.3%),
  F0 0.24%. These lie between the trained-listener values (14 Hz,
  1.5%) and below the ordinary 0.28 bark, consistent with the E0d
  reading that the "ordinary" threshold includes task load rather than
  only sensory noise.

*H0c″ (agents' sound space; A2 synth, jitter 3.9%, voice fixed, SSN,
L = 40, 10 seeds).* Mean K\*:

| clean | 20 dB | 10 dB | **+5 dB** | 0 dB | −5 dB |
|---|---|---|---|---|---|
| 40.3 | 27.2 | 12.9 | **9.5 ± 1.6** | 4.3 | 2.4 |

- **H0c″: SUPPORTED** (9.5 ≥ 6; per-seed range 6–11). The shuffled
  control stayed at chance.
- Against the reference: about 9–10 static Pink Trombone vowels at
  ≥ 90% in everyday noise, vs 11 natural vowels for humans. Same order,
  slightly fewer, as expected without dynamic cues. Tract-only; pitch
  would add more.
- The E0 runner prints "[EXPLORATORY]" for any non-default flag. This
  run is the A4 confirmatory test.

*Sensitivity (exploratory, registered in A4): L = 100.* With more
learning, the fit needs more internal noise (σ_dB 4.50; JNDs F1
0.131 bark, F2 0.173 bark). Identification at 0 dB: 69.8%. Agents' K\*:
clean 40.4, 10 dB 12.3, **+5 dB 8.7 ± 1.3**, 0 dB 5.1. **The conclusion
does not depend on L:** the learning amount and the fitted noise trade
off, and K\* at +5 dB stays at about 9.

**Provenance of H0c's pass/fail bar (recorded 2026-12-10).** The parts
of the test that failed are mostly not from data:
- **"≥ 6"** is the mean *vowel inventory size* (WALS ch. 2). That's a
  count of categories in language descriptions, not a perceptual
  measurement. It says how many vowels languages *use* (with margins),
  not how many listeners *can* tell apart. Using it as a perceptual
  floor was a framing choice.
- **"10 dB white noise"** and **"≥ 90% correct"** are ungrounded
  placeholders from E0 (see AS4).
- By contrast, the inputs the model was *calibrated to* (Kewley-Port &
  Zheng 1999; Kewley-Port & Watson 1994; Klatt 1973; Whalen & Chen 2019)
  were, as far as known so far, measured in quiet, controlled
  conditions. That is being verified.
- **So H0c's failure is best read as a mismatch** between quiet-condition
  calibration data and an invented noisy test condition, not as
  evidence that the ear or the synth is wrong. In quiet, the
  human-calibrated ear supports K\* = 9.1. A grounded replacement for
  H0c's bar should come from vowel-identification-in-noise data.

**Listening check, A2 vs original losses (2026-12-10, informal, one
listener).**
- v1 (8 kHz) is clearly worse. "Now" sounds **breathier** than
  "original" on /i/.
- Measured: aspiration noise is +2.4 dB relative to voicing (−30.4 vs
  −32.8 dB); harmonics-to-noise in 0–1 kHz is 53 vs 57 dB. With
  aspiration off, both are clean, so the breathiness comes entirely
  from glottal aspiration. Mechanism not established.
- **Ear limitation:** the auditory ear averages 31 ERB bands and does
  not resolve harmonics, so it **cannot perceive breathiness**. That's
  irrelevant while tenseness is fixed. It must be addressed before
  voice quality is open to agents (it is contrastive in languages such
  as Gujarati).
- **To verify:** whether the pynktrombone port's aspiration (steady
  noise, `pynktrombone/glottis.py:119`) matches the original Pink
  Trombone, which modulates aspiration with the glottal cycle (from
  memory; unchecked).

**AS3 status: supported, with limits (A4).** The listener (σ_dB 4.02,
L = 40) matches human vowel identification in quiet and at +5 dB SSN,
and its JNDs are within the human range. It is pessimistic in heavier
noise (0 dB: 71% vs ≈ 90%).

**Instrument notes added during the run.**
- *Thread oversubscription:* each worker process started its own BLAS
  thread pool, which made the ear ~100× slower. `experiments/__init__.py`
  now pins numerical libraries to one thread. Speed only; no change to
  results.
- *Denormals:* far-tail roex weights were zeroed below 1e-10 (−100 dB).
  Inaudible, and avoids slow float handling.

---

## E1: Do shared words form?
**Status:** pre-registered 2026-12-10, before any code was written.
**Concluded 2026-12-11: supported under E1-A4** (H1 82%, H1b 91%; H1c
falsified, secondary). See the E1-A4 results and the summary at the end
of this section.

**Question.** Can agents with the calibrated mouth, ear, noise and memory
(E0b, A2–A4) agree on names for things, with nothing but a shared
situation and success/failure feedback?

**World (held fixed for E1):**
- A2 synth, tract jitter 3.9%, voice fixed (pitch 140 Hz, tenseness
  0.6). Pitch waits for AS2.
- A word is **one held articulation** (tongue index, tongue diameter,
  lips, velum). There are no sequences yet (that's Phase 3).
- Channel: speech-shaped noise at **+5 dB** (A3).
- Listener: auditory ear with σ_dB 4.02, σ_st 0.0342 (A4).

**Agents.** Each agent has:
- **Babble repertoire.** 200 random articulations of its own, each
  rendered once and heard by its own ear (clean). This is how it maps
  sound to movement for imitation (de Boer 2000): to imitate a sound,
  pick the repertoire item whose self-heard percept is nearest. It is
  private and differs per agent.
- **Lexicon.** Object → its current articulation for it (or none).
- **Perceptual memory.** Per object, the most recent **L = 40** percepts
  heard for it (FIFO). That's the memory limit, consistent with A4.
- **Recognition.** Nearest centroid of its memories, in internal-noise
  units (Euclidean distance on `noise_scaled` percepts, i.e. d′). Only
  objects with at least 1 memory are candidates. If it has none, it
  guesses at random.

**One game:**
1. A random speaker, hearer and object are drawn.
2. If the speaker has no word for the object, it **invents** one: a
   random item from its repertoire.
3. The speaker produces it with motor jitter. The audio is rendered,
   noise added, and the hearer perceives it with internal noise.
4. The hearer guesses an object. Success = correct guess. Both learn
   the outcome, and **the object is then revealed** (joint attention).
5. The hearer stores the percept under the revealed object.
6. The hearer **re-aligns its own word** for that object: it imitates
   the centroid of its memory for that object (nearest repertoire
   item). Speakers don't change their word.

**Design choices this imposes** (recorded, to be revisited): discrete
objects; joint attention after each game; imitation through
self-babbling; production follows perception memory; FIFO memory of
40. Nothing pushes words for *different* objects apart. Whether that
happens anyway is left to observe (E2 asks directly).

**Measures:**
- *Communicative success:* fraction of successful games in a sliding
  window of 100 games.
- *Test success:* after training, learning is frozen and every ordered
  speaker–hearer pair plays 20 games per object, with the usual noise.
- *Per-object communicability:* the fraction of objects with test
  success ≥ 80%.

**Hypotheses** (10 seeds each; means over seeds):
- **H1 (2 agents, 5 objects):** windowed success ≥ **80%** within
  **500 games**, and test success ≥ 80%.
- **H1b (10 agents, 5 objects, 10,000 games):** population test success
  ≥ **80%** over all ordered pairs. That means one shared word per
  object, not a private dialect per pair.
- **H1c (capacity, 10 agents, 20 objects, 40,000 games):** the number of
  objects communicable at ≥ 80% lies between **5 and 15**. E0 predicts
  about 9.5 distinguishable held sounds at +5 dB. Agents choose their
  words and have no explicit pressure to disperse them, so somewhat
  fewer is plausible.
- **Control (all three):** the revealed object is replaced with a random
  one (joint attention broken). Test success must stay within 10
  points of chance (20% for 5 objects, 5% for 20).
- **Falsified if** H1 or H1b misses its threshold, or the control does
  not stay near chance. H1c is secondary: a miss is reported but does
  not falsify E1.

**Outputs:** success curves; for each seed, a map of each agent's words
in formant space (F1/F2 via `formants.py`); and audio of the final
shared word for each object.

**Amendment E1-A1 (2026-12-10, registered before any E1 run).**
- **Why:** a pre-build check found that at +5 dB SSN the SIFT pitch
  tracker misreads a fixed 140 Hz voice 36% of the time (error
  > 0.5 st; maximum 20 st, which is about 600 internal-noise units).
  Clean, it is always within 0.1 st. Under the registered rule
  (Euclidean distance in internal-noise units), tracker failures would
  dominate recognition. That's an instrument artifact; humans track
  pitch well at +5 dB. The registered rule also differs from the
  listener calibrated in A4, which learns its metric from experience.
- **Change:**
  - **Recognition and imitation use a learned metric,** as in A4 and
    E0. Each agent estimates the pooled within-object covariance of its
    own memories and shrinks it toward the internal-noise covariance
    (diag σ_dB², σ_st²) with a prior weight of F = 32 pseudo-
    observations: Σ = (ν·S + 32·Σ₀)/(ν + 32), where ν is the residual
    degrees of freedom. Distances are Mahalanobis under Σ.
  - Channels the agent finds unreliable (pitch, here) are down-
    weighted by experience, and with no experience the metric is
    internal-noise units.
- **Clarifications** (unchanged intent):
  - H1's "within 500 games" means the success window over games
    401–500.
  - In test games, each speaker's 20 tokens per object are rendered
    once and heard by every hearer with independent channel and
    internal noise.
  - A speaker with no word for an object counts as a failure.
  - In the control, the hearer stores the percept under a uniformly
    random object and re-aligns that object's word.
- Hypotheses and thresholds unchanged.

**E1 results, as registered with E1-A1 (2026-12-11).** 10 seeds per
condition. Results in `experiments/results/e1/20261211-032900`.

| condition | final window | test success | communicable objects | chance |
|---|---|---|---|---|
| H1 (2 agents, 5 obj, 500 games) | 30.1% | 26.8% ± 9.5% | 0.3 / 5 | 20% |
| H1b (10 agents, 5 obj, 10k games) | 28.4% | 26.1% ± 7.4% | 0.1 / 5 | 20% |
| H1c (10 agents, 20 obj, 40k games) | 7.9% | 8.4% ± 1.5% | 0.1 / 20 | 5% |
| controls | 18–21% / 6% | 19–20% / 5% | 0 | |

- **H1, H1b: FALSIFIED. H1c** (secondary): outside 5–15. Controls at
  chance. Real feedback beats the control only slightly.
- **Diagnosis** (exploratory, 2 agents, 4 seeds, run before the full
  results arrived):
  1. **Imitation collapses words.** Hearers imitate the centroid of
     *noisy* memories by matching against *clean* self-heard babble.
     Noise fills spectral valleys, so one bland central vowel becomes
     nearest to everything, and all words drift to it. In one seed,
     all 5 objects shared one word (F1/F2 495/2114). This is a design
     flaw: a person imitates the vowel, not the noise.
     - With **re-alignment off**, words stay spread and success is
       51–81%.
     - With the **self-model heard through the same channel** (5 noisy
       hearings averaged), collapse disappears (spread ≈ random) but
       success is 49–78% (2 agents) and 33–48% (10 agents, 3000
       games).
  2. **No repair after failure.** Two objects sometimes end up with
     near-identical words, and nothing in the design ever separates
     them. This gap was flagged in the registration ("nothing pushes
     words apart").
- **Compute:** the run took 5.2 h, not the estimated 30 min. The
  cause was not the code. A profile gives 5.8 ms per game (render
  3.5, hearing 0.8, agent bookkeeping ≈ 1). The `pmset` log shows the
  Mac idle-slept 8 min into the run (25 sleep entries overnight) and
  computed only in brief maintenance wakes. Long runs now use
  `caffeinate -i`.

**Amendment E1-A2 (2026-12-11, registered before running; informed by
the exploratory diagnosis above).**
1. **Self-model heard in the agents' environment** (fixes the imitation
   collapse). Each repertoire item's self-percept is the mean of 5
   hearings of jittered productions through the channel (+5 dB SSN,
   internal noise). Previously it was one clean hearing.
2. **Repair: "try another word" (option A).** After a failed game, the
   speaker drops its word for that object with probability **p = 0.2**
   and invents a new one (a random repertoire item) the next time it
   needs it.
   - p is a free parameter with no human data behind it.
   - Exploratory sensitivity: p = 0.05 and 0.5, on H1 and H1b only.
3. **Fresh seeds 10–19.** Seeds 0–3 informed the diagnosis.
4. Runs use `caffeinate -i`.
- Hypotheses, thresholds, control and everything else are unchanged
  from E1 / E1-A1.
- Nothing yet pushes words apart directly: separation can only come
  from failures that trigger reinvention.

**E1-A2 results (2026-12-11).** Seeds 10–19. Mean test success
(± sd over seeds); controls in brackets.

| | H1 (2 agents, 5 obj) | H1b (10 agents, 5 obj) | H1c (10 agents, 20 obj) |
|---|---|---|---|
| chance | 20% | 20% | 5% |
| E1 as registered (A1) | 26.8% | 26.1% | 8.4% |
| **E1-A2, p = 0.2 (confirmatory)** | **54.5 ± 14.7%** [19.6] | **31.0 ± 6.7%** [18.0] | **8.3 ± 2.2%** [4.5] |
| p = 0.05 (exploratory) | 57.6 ± 14.7% [21.1] | 38.4 ± 9.2% [19.3] | – |
| p = 0.5 (exploratory) | 43.6 ± 13.5% [19.1] | 20.3 ± 4.5% [16.0] | – |

- **H1, H1b, H1c: FALSIFIED.** Controls at chance.
- The fixes roughly doubled pair success (27% → 55%). Populations barely
  improved (26% → 31%), and 20 objects did not improve at all.
- **More reinvention is worse,** most clearly in populations (H1b: 38%
  at p = 0.05, 31% at 0.2, chance at 0.5). Each reinvention throws
  away a word others had started to learn. This repair mechanism
  trades consensus for separation, and in populations it loses more
  than it gains.
- Wall time: 43 min (confirmatory) + 13 + 12 min (sensitivity), on an
  M1 with 4 performance + 4 efficiency cores. No sleep.

**E1-A2 diagnosis (exploratory, 2026-12-11; `experiments/e1_diagnose.py`).**
Each agent's final words were rendered 20× through the channel. A
reference listener measured cross-validated single-token d′ between
words. (A first version used plain distances between 10-token means,
which carry a noise floor of about 2.5 d′. It was corrected before
interpreting.)

| median d′ | H1 (2 agents) | H1b (10 agents) |
|---|---|---|
| same object, different agents (*disagreement*) | 1.4 | 1.5 |
| same agent, different objects (*crowding*) | 3.6 | **2.0** |
| random articulations (reference) | 4.1 | 4.0 |
| different-object pairs with d′ < 2 (confusable) | 23% | **49%** |
| per-object success vs nearest other word (Spearman ρ) | +0.74 | +0.38 |
| per-object success vs disagreement (ρ) | −0.03 | +0.11 |

- **Agents largely agree on each object's word.** Disagreement is
  small, and it doesn't predict failures.
- **The failure is crowding:** words for *different* objects end up
  much closer together than random sounds. In populations, half of
  the word pairs are confusable. Failures track how close an object's
  word is to its nearest neighbour.
- So the residual collapse persists in populations even with the
  noise-matched self-model. "Try another word" can't counter it:
  reinvention breaks agreement faster than it creates separation.
- *Imitation precision is not the bottleneck* (exploratory, 30
  targets): imitation error is about 1.3 d′ with 200 babble sounds and
  about 1.0 with 2,000, after subtracting the noise floor (2.6
  uncorrected).

**Why do words crowd together? Three exploratory checks (2026-12-11).**
1. *Pull toward the centre of the sound space?* **Mostly no.** Final
   words lie only slightly closer to the centre of random sounds than
   random sounds do (median cross-validated d′ 2.4 vs 2.7, H1b), yet
   much closer to each other (2.0 vs 4.1). They clump somewhere, not
   at the middle. (`e1_diagnose.py`)
2. *Does imitation itself pull words together?* **No.** 24 independent
   chains of pure imitation (no population, averaging or reinvention)
   stay spread out over 30 imitations: median d′ between chains 4.5 →
   4.3; pairs < 2: 12% → 17%. (`e1_imitation_chain.py`)
3. *Are memories blurred mixtures of different words?* **No, not at
   the end.** Replaying all 10 seeds (replays verified identical):
   - Each memory's spread is 1.05× (H1) / 1.07× (H1b) that of repeated
     tokens of one word.
   - But an agent's memories for different objects are close: median
     d′ 2.9 (H1) and **0.9 (H1b)**; 38% and **66%** of pairs < 2.
   (`e1_memory_blur.py`)
- **Conclusion so far:** groups settle on near-identical words for
  most objects, and memories faithfully hold that shared vocabulary.
  The crowding is in the agreed words themselves, not in imitation
  error or listener blur.
4. *When does the merging happen?* **Almost immediately** (replays of
   all 10 seeds; medians over agents and seeds; `e1_memory_blur.py`):

   | games | 200 | 500 | 1,000 | 2,000 | 5,000 | 10,000 |
   |---|---|---|---|---|---|---|
   | H1b success (last 200) | 23% | 28% | 28% | 30% | 31% | 34% |
   | crowding d′ (pairs < 2) | 1.48 (60%) | 1.56 (64%) | 1.36 (72%) | 1.24 (72%) | 0.86 (69%) | 0.86 (66%) |
   | agreement d′ (same object, across agents) | −0.38 | 0.14 | −0.25 | −0.11 | −0.13 | −0.21 |
   | memory blur | 1.00 | 1.06 | 1.09 | 1.09 | 1.08 | 1.07 |

   (Too few memories to measure at game 50. H1 for contrast: crowding
   3.2 → 2.9, 29% → 38% of pairs < 2, by game 500.) Within about 200
   games, the group shares near-identical words for most objects, with
   no mixing in memory.
5. *Does the starting metric collapse imitation?* **No.** The prior
   metric weights pitch about 13,800× more than each spectral channel,
   but one agent imitating 50 different random words picked 36 distinct
   babble sounds under it vs 37 under a learned metric.
   (`e1_early_metric.py`)
6. *Game-by-game trace of the first 300 games (seed 16;
   `e1_trace.py`).* **No bug found:** every game follows the design,
   and no word is ever copied from one object to another.
   - **In mouth-shape space, words don't collapse:** agents use 4–5
     distinct babble items, as far apart as random pairs (0.67–0.80 vs
     0.79).
   - **Perceptually they converge.** Using the agents' self-model
     percepts (5-hearing averages; distances corrected for an
     estimated noise floor of about 3.6 d′, an approximation),
     an agent's words go from ≈ 2.4 d′ apart at game 50 (random babble
     ≈ 2.7) to ≈ 1.3 at game 300.
   - The "clean pitch" idea is not supported: clean-pitch sounds make up
     34/39/51/36% of words vs 38% of babble.
   - *Note:* the first uncorrected reading of these distances repeated
     the noise-floor error from the first diagnosis.
- **How** the shared words merge is not established. It happens within
  about 200–300 games, without memory mixing, imitation drift, a
  collapsing starting metric or a code bug. Agents end up with
  *different mouth shapes that sound alike*. Diagnosis paused here,
  with diminishing returns.

**Methods check M1: faster rendering (registered 2026-12-11, before
the outcome comparison).** Both changes are opt-in (`--fast`). They
become the default only if both checks pass.
- **Changes:**
  - (a) *Fast start:* the tract starts at the target shape instead of
    rest, so 0.03 s is discarded instead of 0.15 s.
  - (b) *Token reuse:* up to 50 jittered renders are kept per
    repertoire item and drawn at random afterwards. Channel and internal
    noise stay fresh for every hearing.
- **Exact changes, no check needed:** incremental per-object memory
  statistics (game outcomes verified identical on two runs), and a
  single job queue.
- **Check 1, ear level (done, 200 articulations):** normal vs fast-start
  percepts differ by a mean d′ of 0.17 (max excess 0.5), below the
  0.29 between two normal renders and far below the JND (0.95). Caveat:
  the fast and normal renders shared an aspiration seed. *Passed.*
- **Check 2, outcome level:** E1 **H1, H1b and H1c** at p = 0.2, seeds
  10–19, `--fast` vs the exact E1-A2 run. H1c was added (2026-12-11,
  before running) because it reuses cached tokens most.
  - The comparison is between sets of runs, not seed by seed: token
    reuse changes how random numbers are consumed, so trajectories
    diverge. With 10 seeds, it detects differences of about 5 points or
    more, not smaller biases.
  - **Pass if,** for test success (real and control, each condition),
    |Δ mean| ≤ 2·SE of the difference **and** ≤ 5 percentage points.
    For H1c, the number of communicable objects must also agree within
    2·SE.
  - Wall time is reported.

**M1 check 2 result (2026-12-11): FAILED.** `--fast` vs exact, seeds
10–19, p = 0.2. Test success in pp:

| | exact | fast | Δ | 2·SE | verdict |
|---|---|---|---|---|---|
| H1 real | 54.5 | 47.0 | −7.5 | 13.0 | **fail (> 5 pp)** |
| H1 control | 19.6 | 19.4 | −0.3 | 2.9 | pass |
| H1b real | 31.0 | 26.5 | −4.5 | 5.7 | pass |
| H1b control | 18.0 | 18.2 | +0.2 | 0.7 | pass |
| H1c real | 8.3 | 7.4 | −0.9 | 1.9 | pass (communicable 0.1 vs 0.0, pass) |
| H1c control | 4.5 | 4.5 | −0.1 | 0.1 | pass |

- H1 fails the 5-point limit, though it is within 2·SE, so it may be
  noise.
- **All three real-condition differences point the same way** (fast
  lower). That is a hint of a real bias, but it isn't established.
- **`--fast` stays opt-in and is not used for results.** Which part
  (fast start or token reuse) causes the difference is unknown.
- Wall time: 25 min fast vs 43 min exact for the same work.

**Amendment E1-A3 (2026-12-11, registered before running): "avoid
confusable productions" (B′).**
- **Evidence** (literature check, 2026-12-11):
  - Buz, Tanenhaus & Jaeger 2016, *J Mem Lang* 89:68,
    doi:10.1016/j.jml.2015.12.009. Speakers hyperarticulate when a
    competitor is present, and "the size of the hyper-articulation
    effect was nearly doubled when partners occasionally misunderstood"
    (VOT +4.9 ms → +12.8 ms, about 5–14%). This "did not change the
    target of production, but rather reduced the probability of …
    confusable productions". It is specific to the competitor that
    caused trouble and persists across trials.
  - Schertz 2013 (via Buz et al.): the effect is targeted at the
    contrast; amplitude and duration are not raised overall.
  - Seyfarth, Buz & Jaeger 2016, *JASA* 139:EL31: the direction is
    whichever increases distance from the competitor.
  - *Counter-evidence:* Ohala 1995: no contrastive exaggeration after
    feedback in a repetition task.
  - *Population level:* Wedel, Kaplan & Jackson 2013 (*Cognition*
    128:179) and Blevins & Wedel 2009 (*Diachronica* 26:2):
    correlational and model-based.
  - Vowel evidence is thin: one F1-only effect (LabPhon19 abstract).
- **Mechanism:**
  - Speakers do not move their word. Instead they **self-monitor**:
    each token is heard by its speaker through the same channel (+5 dB
    SSN, internal noise) and recognized with the speaker's own memory
    and metric. The check is skipped if the speaker has no memory of
    the object.
  - *Competitor present (always on):* if the speaker would itself
    recognize its token as another object, it re-produces once.
  - *After a misunderstanding:* when a hearer guesses o′ for o, the
    speaker marks (o, o′) as trouble. It then re-produces up to **3**
    times when a token of o is self-recognized as o′. This is
    persistent: no decay data exist, which is recorded as an assumption.
  - After the allowed re-productions, the last token is said. The same
    rule applies in test games.
  - Separation, if any, must **emerge**: hearers store the trimmed
    tokens, their memory centroids shift, and imitation follows
    (Blevins & Wedel's mechanism).
- **"Try another word" off** (p = 0; it hurt populations). Imitation
  and self-model as in E1-A2.
- **Fresh seeds 20–29.** Hypotheses, thresholds and control unchanged.
  The re-production rate is reported.
- **Expected cost:** about 1.7–2.2 renders per game (estimate 75–95
  min); `caffeinate`; progress via `experiments.progress`.

**Amendment E1-A3b (2026-12-11, before any E1-A3 result): staged
testing.** The first E1-A3 launch was stopped at 0% progress, with no
results seen, because the estimated 95–115 min was too long.
- **H1c is gated:** it runs only if H1b is supported. That's about 75%
  of the compute. H1c is secondary, and naming 20 objects can't succeed
  where 5 fail.
- **Controls use 3 seeds** (20–22) instead of 10. All 7 earlier control
  batches were within ~3 points of chance. The control criterion is
  unchanged: within 10 points of chance.
- Real conditions keep 10 seeds (20–29). Thresholds unchanged.
- **Default from now on:** secondary hypotheses are gated on the
  primary ones.

**E1-A3 results (2026-12-11).** Seeds 20–29 (controls 20–22). 13 min.

| | H1 (2 agents) | H1b (10 agents) |
|---|---|---|
| test success, E1-A3 | **63.4 ± 12.3%** | **42.8 ± 10.7%** |
| (E1-A2 for comparison) | 54.5% | 31.0% |
| control | 21.3% | 19.9% |
| re-productions per checked token | 0.82 | 1.27 |
| confusable different-object word pairs (d′ < 2) | 20% (A2: 23%) | 44% (A2: 49%) |
| crowding, median d′ (random ≈ 4.1) | 4.0 (A2: 3.6) | 2.3 (A2: 2.0) |

- **H1, H1b: FALSIFIED** (bar 80%). H1c not run (gated, E1-A3b).
  Controls at chance.
- Self-monitoring raised success substantially (+9 and +12 points), but
  **words barely spread apart** (confusable pairs 49% → 44% in
  populations). The gain comes mostly from trimming confusable tokens
  at the moment of speaking, not from emergent separation of the words.
- **Hypothesis for the missing separation (untested): discrete
  imitation erases small shifts.**
  - Trimming moves a hearer's memory centroid only a fraction of the
    token spread.
  - Imitation then snaps to the nearest of 200 babble sounds, and
    imitation error is about 1 d′. Small shifts are lost at every
    imitation, so they can't accumulate.
  - Blevins & Wedel's mechanism assumes continuous production targets.
  - The 200-item repertoire was our design choice, not a human
    constraint.

**Exploratory check: does continuous imitation let screening
accumulate? (2026-12-11; `e1_continuous_imitation.py`).**
- **Setup:** 48 pairs of close words (A, B), B fixed. A is passed down
  10 imitations. The speaker either screens tokens it would hear as B
  (E1-A3 rule, competitor marked) or doesn't. Imitation is discrete
  (nearest of 200 babble) or continuous (8 hill-climbing trials, each
  heard 4× in the channel). Evaluation noise is shared across
  conditions.

| imitation | screening | d′(A,B) gen 0 → 5 → 10 | change |
|---|---|---|---|
| discrete | off | 1.0 → 2.9 → 2.5 | +1.45 ± 0.26 |
| discrete | on | 1.0 → 2.6 → 3.1 | +1.87 ± 0.26 |
| continuous | off | 1.0 → 2.5 → 2.7 | +1.81 ± 0.27 |
| continuous | on | 1.0 → 2.4 → 2.9 | +1.92 ± 0.28 |

- Paired effects: screening, discrete **+0.42 ± 0.29**; screening,
  continuous **+0.11 ± 0.28**; continuous vs discrete without
  screening +0.36 ± 0.25. None is clearly different from zero.
- **The "discrete imitation erases small shifts" hypothesis is not
  supported.** Continuous imitation doesn't make screening more
  effective.
- In chains, close words drift apart mostly through imitation error,
  whether or not anyone screens. Screening's directed push is at most
  small (≲ 0.4 d′ over 10 generations).
- A smaller first run (12 pairs, evaluation noise not shared) showed
  the same pattern, with large noise.

**Exploratory ceiling check (2026-12-11; `e1_ceiling.py`).**
- **Setup:** 10 agents, 5 objects, +5 dB SSN, A4 ear, seeds 40–49.
  "Separated" sets are greedy max-min picks from 150 random sounds
  (closest pair median d′ 6.0); random sets have closest pair median
  1.3.

| setup | test success | seeds ≥ 80% |
|---|---|---|
| (a) separated words, shared, fixed | **96.6 ± 1.3%** | 10/10 |
| (b) separated start, then full E1-A3 dynamics (10,000 games) | **90.0 ± 5.0%** | 9/10 |
| (c) random words, shared, fixed | 74.0 ± 9.8% | 2/10 |
| *E1-A3, invented from scratch (for reference)* | *42.8%* | *0/10* |

- **The ear, memory and recognition are not the bottleneck.** With good
  words, 10 agents reach 97% at +5 dB.
- **E1-A3's dynamics mostly keep a good vocabulary good** (90%; mild
  erosion).
- **They don't find one.** From scratch they end well below even random
  shared words (43% vs 74%).
- **E1's failure is therefore a search problem.** Good vocabularies are
  (nearly) stable, but nothing steers agents toward them while words
  are being invented and spread.

**Amendment E1-A4 (2026-12-11, registered before running): shift
away from the confused word (option B).**
- **Motivation:** the ceiling check showed E1 is a search problem. Good
  vocabularies work (97%) and are mostly stable (90%), but nothing
  steers agents toward them.
- **Evidence and its limits:** short-term experiments show speakers
  enhancing the contrast with a just-confused competitor (Buz et al.
  2016; Seyfarth et al. 2016; direction = whichever increases distance),
  but as trimming of confusable tokens, not a moved target. A lasting
  shift of the word itself is supported only by historical/model work
  (Blevins & Wedel 2009; Wedel, Kaplan & Jackson 2013). **This is the
  less-grounded part of the design.**
- **Mechanism (on top of E1-A3 screening):**
  - Each agent keeps a persistent per-object *contrast offset* in
    percept space, initially zero. Its word for an object is the babble
    item nearest to (memory centroid + offset), under its own metric.
  - After a failed game where the hearer guessed o′ for o, the speaker
    adds a step of **0.5** whitened units (half a token's spread) to
    o's offset, pointing away from its own percept of o′ (memory
    centroids if it has memories of both, else self-model percepts of
    its words; no step if they coincide).
  - Offsets never decay (no decay data; assumption).
- "Try another word" off. **Fresh seeds 30–39** (controls 30–32).
  H1c gated on H1b. Hypotheses and thresholds unchanged.
- **Reported:** results, plus crowding and confusable-pair share
  (`e1_diagnose`) and mean offset size.

**E1-A4 results (2026-12-11).** Seeds 30–39 (controls 30–32). About
11 min.

| | H1 (2 agents) | H1b (10 agents) |
|---|---|---|
| test success | **82.2 ± 9.3%** | **91.1 ± 4.7%** |
| seeds ≥ 80% | 6/10 | 10/10 |
| control | 16.8% | 20.3% |
| confusable different-object pairs (d′ < 2) | 2% (A3: 20%) | **0%** (A3: 44%) |
| crowding, median d′ (random ≈ 4.0) | 5.1 | 6.2 |
| disagreement, median d′ | 1.5 | 1.4 |
| mean accumulated offset (whitened units) | 4.6 | 13.1 |

- **H1: SUPPORTED. H1b: SUPPORTED.** Controls at chance. H1c now runs,
  per E1-A3b.
- The words now spread apart: an agent's words are *further apart than
  random sounds* (6.2 vs 4.0 d′). Agreement between agents is about the
  same as before (~1.4).
- H1 passes with a thin margin (mean 82%, 6/10 seeds ≥ 80%; pairs get
  only 500 games).
- **Note:** offsets in populations grow large (~26 steps on average).
  Words are likely pushed toward the edges of the reachable sound space
  (adaptive dispersion), which is not yet inspected. Possible
  follow-ups: listening to them, and checking a step-size sensitivity.

**E1-A4 H1c result (2026-12-11).** Run after H1b was supported
(E1-A3b gating). Seeds 30–39 (controls 30–32). 51 min.
- **Objects communicable at ≥ 80%: 2.1** (per seed 1, 2, 2, 2, 1, 2,
  3, 4, 3, 1). Registered range 5–15: **H1c FALSIFIED** (secondary; E1
  stands on H1 and H1b).
- Overall test success **45.1 ± 2.2%** (chance 5%). Final window 46.0%,
  so success is stable at the end. Control 5.1%.
- **Interpretation (unregistered):**
  - 45% over 20 objects is roughly what ~9 reliably named objects
    would give. That is similar to E0's ~9.5 distinguishable sounds.
  - The group doesn't name ~9 objects well and drop the rest. Instead
    it spreads partial recognizability over all 20.
  - H1c's "objects at ≥ 80%" count therefore understates what gets
    through. A transmitted-information measure (bits per word, from a
    confusion matrix) would be the right metric. Not computed;
    suggested for future registrations.
  - Mean accumulated offset 25.8 whitened units: words get pushed a lot
    with 20 competitors, though success doesn't oscillate.
- **E1 conclusion:** with a contrast-shift pressure (E1-A4), agents
  build a shared vocabulary of held sounds that works reliably for 5
  objects (pairs 82%, populations 91%). With 20 objects they hit the
  limit of single held sounds and don't concentrate on a reliable
  subset.

**Exploratory: are E1-A4 vocabularies over-dispersed compared with a
human vowel system? (2026-12-11; `e1_vowel_compare.py`).** Prompted by
the concern that the shift rule just spreads words as far apart as
possible.
- **Human reference:** Peterson & Barney male /i ɛ ɑ ɔ u/. PB has no
  pure /e o/, so this is the closest five-way set. 100 agent
  vocabularies per design (H1b, every agent).

| 5-word set | closest pair (bark) | mean pair (bark) | words at a range limit | closest pair heard (d′) | median pair heard (d′) |
|---|---|---|---|---|---|
| human /i ɛ ɑ ɔ u/ | 1.97 | 4.47 | — | 6.2* | 10.0* |
| agents, E1-A4 (shift) | 1.59 | 5.71† | 35% | 3.7 | 6.5 |
| agents, E1-A3 (screening only) | 0.00 | 2.15 | 18% | −0.6 | 2.0 |
| random 5 sounds | 0.59 | 3.33 | 26% | 0.9 | 4.5 |

\* Human tokens are Klatt-synthesized with human jitter, so the d′
comparison mixes synthesizers. Formants are the primary measure.
† Inflated by formant-tracker misreads (F1 > 9 bark in some renders,
including 6% of random sounds).
- **Over-dispersion is not supported.** The agents' closest pair is
  *less* separated than the human system's (1.59 vs 1.97 bark), and far
  below the maximally dispersed sets of the ceiling check (closest pair
  ≈ 6.0 d′ vs 3.7 here).
- The vocabularies sit in the same range as a human system: "clear
  enough", not "as far apart as possible".
- There is a mild pull to the synthesizer's limits (35% of words vs 26%
  for random sounds).
- Visually (listening page), A4 vocabularies span front/back and
  high/mid. The PT reachable space has few low-back vowels, so no agent
  word sits near /ɑ/.
- The missing effort cost (H&H's hypo side) remains a real gap in
  realism. It just isn't producing extreme vocabularies at 5 words.

## E0e: An ear for sounds that change over time
**Status:** pre-registered 2026-12-11 after the user's go-ahead. Code:
`experiments/e0e_dynamic_ear.py`, `experiments/lib/ear_dyn.py`,
`experiments/lib/klatt.py` (`vowel_track`), `experiments/lib/hillenbrand.py`.
- **Disclosure:** a smoke test (3 calibration seeds, 3 bisection steps,
  1 stage-2 seed) ran before registration, and its output was seen: C1
  met at 8.4 dB; OF/FF 78/74% in quiet and 64/65% at +5 dB. The criteria
  below are exactly as drafted before it.
- Implementation details were fixed before the smoke test and not
  changed after it: listener = whitener from token-mean patterns + DTW;
  category score = mean of the 5 nearest exemplars.
- **Checks done:** a flat track reproduces the static Klatt vowel (max
  difference 1.8e-12). A moving track is followed within a few percent
  up to 70% of the vowel (m28oo F2 992 → 1,440 Hz measured vs 1,470
  target; 1,486 vs 1,672 at 80%, where the change is fastest).
- **Data:** 527 men's tokens with complete tracks (45 talkers). Human
  identification of these natural tokens: 94.5%.

**Why:** the A4 ear averages a sound into one excitation pattern plus
one pitch. Glides blur into one vowel, and order is lost ("ai" = "ia").
Multi-sound words need an ear that keeps time.

**Evidence (literature check, 2026-12-11):**
- *Formant movement matters to listeners.* Hillenbrand et al. 1995
  (*JASA* 97:3099, doi:10.1121/1.411872): "Vowels can be separated with
  a high degree of accuracy if duration and spectral change information
  is included." Hillenbrand & Nearey 1999 (*JASA* 105:3509,
  doi:10.1121/1.424676): original-formant synthesis was "identified
  with substantially greater accuracy than the FF [flat-formant]
  signals". Natural speech 95.4% vs original-contour synthesis 88.5%
  (via Hillenbrand, Clark & Baer 2011). The FF figure was not verified.
  - The data are public: formants every 10% of vowel duration, and
    labels from 20 listeners (readme mirrored with permission at
    github.com/santiagobarreda/hillenbrand_et_al_1995).
- *Consonants in noise.* Miller & Nicely 1955 (*JASA* 27:338): 16
  consonants, white noise, 8–91% from −18 to +12 dB, full confusion
  matrices. Phatak & Allen 2007 (*JASA* 121:2312): speech-weighted
  noise. **Deferred:** our synthesizer has no frication noise, so agents
  can't produce half of these consonants. Revisit if agents gain
  fricatives.
- *Temporal resolution.* Auditory temporal window ERD ≈ 7–13 ms (Moore
  et al. 1988; Plack & Moore 1990). Spectro-temporal sensitivity is
  low-pass, about 16 Hz and 2 cycles/octave (Chi et al. 1999). Gap
  detection 2–3 ms and duration Weber fractions were not verified.
- *Model precedent.* Auditory preprocessing plus a "simple
  dynamic-time-warp speech recognizer" predicts normal-hearing
  listeners' phoneme recognition in speech-shaped noise (Jürgens & Brand
  2009, *JASA*, doi:10.1121/1.3224721; after Holube & Kollmeier 1996).
- *Speaker normalization* (Ladefoged & Broadbent 1957; Smith et al.
  2005: recognition tolerates formant scaling of ~0.6–2.8×) is noted,
  **not added**. The mic demo showed agents lack it, but no experiment
  yet requires it.

**Proposed design:**
- **Representation:** the A4 excitation pattern per frame (25 ms
  frames, 10 ms hop: the existing settings, coarser than the ~8 ms
  window but fine for transitions of 50+ ms) plus a pitch track. A
  token is a sequence.
- **Internal noise:** independent Gaussian per frame and channel.
  σ_frame is fixed by one criterion: for held vowels the new ear must
  reproduce the A4 ear's calibrated performance (C1 below). No other
  free parameter.
- **Comparison:** DTW over frames with a learned per-channel metric (as
  in E1-A1), following Jürgens & Brand 2009. Categories are exemplar
  memories (DTW to each stored token); the centroid method is to be
  decided at implementation and fixed before registration.

**Proposed tests (Klatt synthesis, human jitter as in E0d, +5 dB
speech-shaped noise and quiet, L = 40):**
- **C1, backward compatibility:** held Peterson & Barney vowels at
  +5 dB are identified at 90 ± 3% (the A4 fit point). This sets
  σ_frame.
- **C2, formant movement helps** (prediction, no fitting): Hillenbrand
  1995 men's /hVd/ vowels resynthesized from their formant tracks
  (original contour, OF) vs the same with flat formants at the
  steady-state point (FF). Accuracy OF > FF by > 2 SE, in quiet and at
  +5 dB.
- **C3, absolute level** (secondary): OF accuracy in quiet within 10
  points of the human 88.5% for original-contour synthesis.
- **Falsified if** C1 can't be met or C2 fails.

**To do before registration:** download the Hillenbrand data (public;
kept in its own folder as untrusted data); check that the Klatt
synthesizer can follow formant tracks; a timing test.

**E0e results (2026-12-11).** 0.7 min.
- **C1 MET:** σ_frame = **8.03 dB** gives 90.2% for held Peterson &
  Barney vowels at +5 dB (L = 40, 20 seeds).
- **Stage 2,** Hillenbrand men (527 tokens, 9-fold by talker, 5 seeds):

| | original contour (OF) | flat formants (FF) | OF − FF |
|---|---|---|---|
| quiet | 80.0% | 75.4% | **+4.7 ± 0.8** |
| +5 dB SSN | 67.3% | 64.2% | **+3.1 ± 1.0** |

- **C2 SUPPORTED:** formant movement helps the ear, in quiet and in
  noise (> 2 SE both), with no tuning beyond C1.
- **C3 SUPPORTED (secondary), narrowly:** 80.0% vs human 88.5% for
  original-contour synthesis (tolerance 10 points).
- **Caveats:**
  - The size of the human OF − FF advantage was not verified ("FF"
    percentage unknown), so only the direction is tested.
  - The ear is somewhat worse than humans on these vowels (80 vs 88.5%
    in quiet), consistent with A4 being pessimistic below +5 dB.
  - No human data in noise exists for these stimuli.
  - Pitch is not part of the time-aware ear yet. Agents' pitch was
    fixed in E1, so this is not needed until pitch is allowed to vary.
- **Consequence:** the time-aware ear (σ_frame 8.03 dB, DTW, 5-nearest
  exemplars) is the calibrated ear for multi-sound words. It keeps
  held-vowel performance identical to A4 at the fit point.

## E0f: How many moving words can the channel carry?
**Status:** DONE 2026-12-11 (results below). Registered before the
confirmatory run. The 2-target condition was added at Ethan's suggestion before registration.

**Question:** do words that move between articulatory targets carry more
distinguishable words than held vowels, under the same synth, ear and room
noise? E0 measured held vowels at K* ≈ 9.5 at +5 dB (H0c″) before any
agents existed. This is the same step for moving words, and it decides
whether E6's capacity question is worth asking, and with how many targets.

**Design check (exploratory):** the tract reaches its targets. Over 25
random 3-target words per length, the median remaining distance to the
target at the end of a segment was 4% of the move at 100 ms, 1% at 150 ms
and 0% at 200 ms or more (F1/F2 bark; moves > 1 bark only).

**Disclosure:**
- Two quick smoke runs (2 seeds, pool 40, k_max 20) were used for timing.
  Their outputs were meant to be hidden, but one progress line showed a
  held-word K* from the first: clean 20 (= k_max), +5 dB 9, for one seed.
  No moving-word values were seen.
- One full-size job was timed on seed 99 (not a test seed): 125 s on one
  core. Results were not printed.

**Design** (E0 v3 / H0c″ protocol, changed only where needed):
- **Conditions:** words of **1 (held), 2 or 3 targets**, all exactly 42
  control blocks (448 ms). Segments are 448, 224 and 149 ms. Targets are
  independent random voiced articulations, lips open, no closures.
- Per seed and condition: a pool of 150 random items. Rendered with
  `render_sequence`, the tract settling on the first target before
  recording.
- Fixed voice (140 Hz, 0.6). Tract jitter 3.9%, drawn independently for
  each target of each token.
- Environment: clean, and +5 dB speech-shaped noise (agents' LTAS).
- **Ear: E0e for all conditions** (σ_frame 8.03 dB per frame, DTW,
  whitener fitted on token-mean patterns of calibration tokens).
- L = 40 calibration tokens and 6 test tokens per item; 10 seeds (0–9).
- **Nested sets:** greedy max-min separability as in E0. Separability for
  items i, j = mean DTW distance between the first 5 calibration tokens of
  each, divided by the sum of their within-item mean DTW distances.
  k_max = 60.
- **Classification:** each test token goes to the item (among the first k
  selected) whose 5 nearest calibration exemplars have the smallest mean
  DTW distance. K* = the largest k with accuracy ≥ 90%. A shuffled-label
  control is stored as in E0.
- Code: `experiments/e0f_moving_capacity.py`.

**Hypotheses:**
- **H0f (primary):** at +5 dB, mean K*(2-target) exceeds K*(held) by
  more than 2 paired SE across seeds.
- **Secondary:**
  - (a) K*(3-target) exceeds K*(2-target) by more than 2 paired SE at
    +5 dB;
  - (b) K*(3) − K*(held);
  - (c) whether any condition reaches K* ≥ 20 (E1 H1c's size);
  - (d) the clean condition;
  - (e) *backward check:* K*(held) under the E0e ear vs 9.5 ± 1.6 from
    the static ear (H0c″). This is reported, not a criterion: the ears
    agree only on the vowel benchmark, and items here are 448 ms rather
    than 400 ms.
- K* hitting k_max = 60 for any seed is flagged; its mean is then a
  lower bound.
- **Falsified if** H0f fails. That would mean two targets give no
  capacity gain, so E6 should not use 2-target words. If (a) passes
  anyway, E6 uses 3 targets; if not, the word format needs rethinking.
- **If H0f holds and (a) fails,** E6 uses 2 targets (smaller search, no
  measured benefit from a third).

**Cost:** 30 jobs, about 2 min each on one core; about 11 min total.

### E0f results (2026-12-11; run `experiments/results/e0f/20261211-184818`, 12.4 min)
K* per condition; mean ± SD over 10 seeds, paired SE for differences.

| | held (1) | 2-target | 3-target |
|---|---|---|---|
| **+5 dB SSN** | 10.7 ± 0.9 | 27.5 ± 4.9 | 41.7 ± 7.2 |
| clean | 44.9 ± 3.8 | ≥ 60 (all seeds at k_max) | ≥ 60 (all seeds at k_max) |

At +5 dB, per seed:
- held: 9–12;
- 2-target: 21–34;
- 3-target: 32–56 (none at k_max).

- **H0f SUPPORTED:** 2-target minus held = +16.8 ± 1.7 at +5 dB; better
  on 10/10 seeds.
- **(a) yes:** 3-target minus 2-target = +14.2 ± 3.1 at +5 dB (9/10
  seeds). By the registered rule, **E6 uses 3 targets.**
- (b) 3-target minus held = +31.0 ± 2.6.
- (c) Both moving formats reach K* ≥ 20 at +5 dB on every seed; held
  never does.
- (d) Clean: moving words saturate the test (lower bound only).
- (e) Backward check: held K* 10.7 ± 0.9 under the E0e ear vs 9.5 ± 1.6
  under the static ear. Consistent.

**What this does and doesn't say:** K* is a *channel ceiling*. It counts
the best-separated subset of 150 random items, with 40 clean-label
examples per item and no imitation, so agents will reach less (E1 got
about 9 objects' worth against a held ceiling of about 10). The capacity
is there for movement to use, about 2.5× (2-target) to 4× (3-target)
the held ceiling in everyday noise. Whether agents can find and copy
such words is the next check (movement copying, E3 revived).

### E0f-T: does the gain survive human-like timing variation?
**Status:** DONE 2026-12-11 (results below). Registered before the run. This is a robustness
check on E0f, prompted by our own scrutiny: every E0f token switched
targets at exactly the same moments, which flatters only moving words.

**Evidence for the timing level** (literature check, 2026-12-11):
- Careful repeated words (6 repetitions): vowel duration CV 9–11%
  (Redford & Oh 2017, *J Phonetics* 63, §3.2.1).
- /s/ duration CV 9.4% over 5 repetitions (Munson 2004, *JSLHR* 47,
  Table 2).
- Read speech: residual vowel SD 21.4 ms, "about 15 percent" (van
  Santen 1993, an upper bound).
- Chosen: **CV 0.10 (human level) and 0.20 (double, stress test).**

**Design:** E0f unchanged except:
- each segment's duration is multiplied on every token by an
  independent lognormal factor with mean 1 and the given CV, rounded to
  whole control blocks (10.7 ms);
- held words get the same factor on their single segment, so word
  length varies;
- +5 dB only.

The code change was verified: with CV 0 it reproduces the pre-change
quick run exactly. Smoke runs (quick, CV 0.2) were for timing only and
their numbers were not printed.

**Hypotheses** (at +5 dB, paired over seeds 0–9):
- **T1 (primary):** at CV 0.10, K*(2-target) − K*(held) > 2 SE.
- **T2:** the same at CV 0.20.
- **Decision rule for E6's word format, at CV 0.10:** 3 targets if
  K*(3) − K*(2) > 2 SE; otherwise 2 targets.
- **Reported:** the K* for each condition vs E0f (zero jitter), i.e.
  how much of the gain timing variation costs.
- **If T1 fails:** E0f's capacity gain depends on unrealistically exact
  timing. E6 is then not built until timing is handled, for example by
  agents copying timing too.

### E0f-T results (2026-12-11; runs `e0f/20261211-190545-tcv0.1`, `e0f/20261211-191606-tcv0.2`)
K* at +5 dB, mean ± SD over seeds 0–9 (E0f zero-jitter values for
comparison):

| timing CV | held (1) | 2-target | 3-target |
|---|---|---|---|
| 0 (E0f) | 10.7 ± 0.9 | 27.5 ± 4.9 | 41.7 ± 7.2 |
| **0.10 (human)** | 8.7 ± 1.6 | 23.7 ± 2.9 | 31.2 ± 4.2 |
| 0.20 (double) | 5.2 ± 1.2 | 11.7 ± 4.4 | 16.1 ± 3.3 |

- **T1 SUPPORTED:** at CV 0.10, 2-target minus held = +15.0 ± 1.1
  (10/10 seeds).
- **T2 SUPPORTED:** at CV 0.20, +6.5 ± 1.8 (8/10 seeds).
- **Decision rule:** at CV 0.10, 3-target minus 2-target = +7.5 ± 1.8,
  so **E6 uses 3 targets.**
- Ratios over held: 2.7× / 3.6× at CV 0.10, and 2.2× / 3.1× at CV 0.20.
  The relative gain survives human-like timing variation.

**Post hoc finding: an ear flaw.** Held vowels lost capacity too (10.7 →
8.7 → 5.2), although a held vowel's identity doesn't depend on its
length.
- A check on pure-noise sequences of the same sound shows that the E0e
  DTW distance grows with length mismatch alone: lengths 45 vs 45, 41,
  36 and 27 frames give mean distances 3.89, 3.93, 4.09 and 4.49.
- **Cause:** the symmetric step pattern weights diagonal steps 1 but
  normalizes by n + m. The standard symmetric form (Sakoe & Chiba 1978)
  weights the diagonal 2, which makes the normalized cost insensitive
  to length.
- The flaw was in E0e from the start. E0e's calibration used held
  vowels of equal length, but its Hillenbrand tokens varied in length.
- **Consequence:** E0f-T's absolute K* values are probably *too low* for
  every condition, and the ear punishes timing more than humans would.
  The registered verdicts compare conditions under the same ear, and
  they stand as run.
- **Fix before E6:** switch to diagonal weight 2, then re-validate E0e
  (C1–C3) and re-run E0f/E0f-T.

### E0e-A1: fix the ear's length bias, re-validate, re-run E0f
**Status:** DONE 2026-12-11 (results below). Registered before any run
with the fixed ear.

**Change (one line):** the DTW match step is weighted 2 instead of 1
(Sakoe & Chiba 1978 symmetric form), so the n + m normalization gives a
true per-frame average. Check on pure-noise sequences of the same sound
(lengths 45 vs 45/41/36/27 frames): mean distance 6.83 / 6.82 / 6.85 /
6.87 (+0.6%), vs +16% with the old weighting. Nothing else changes.

**Plan, with criteria unchanged from E0e and E0f/E0f-T:**
1. **E0e re-run:**
   - Stage 1 re-fits σ_frame by the same bisection for C1 (held P&B
     vowels 90 ± 3% at +5 dB).
   - Stage 2 tests C2 (onset-to-offset tracks beat flat ones by > 2 SE,
     quiet and +5 dB) and C3 (secondary, within 10 points of human
     88.5%).
   - **If C1 can't be met or C2 fails,** the fixed ear is not adopted,
     and E6 waits for a rethink of the ear.
2. **If C1 and C2 hold:** re-run E0f (H0f, secondary (a)–(e)) and
   E0f-T (T1, T2, the 3-vs-2 decision rule) with the new σ_frame, same
   seeds and hypotheses. Outputs are tagged `-a1`.
   - The original results stay above as the record.
   - **The A1 results supersede them** for decisions (E6 word format,
     capacity figures).

### E0e-A1 results (2026-12-11)
**Ear re-validation** (`e0e/20261211-192440-a1`):
- **C1 MET:** σ_frame = 9.19 dB gives 90.0%.
- **C2 SUPPORTED:** onset-to-offset tracks vs flat tracks, quiet 76.9% vs
  67.3% (+9.6 ± 0.8); +5 dB 60.5% vs 55.5% (+5.0 ± 1.5).
- **C3 FALSIFIED (secondary):** 76.9% vs human 88.5%, 11.6 points short
  (the original ear: 80.0%).

**E0f / E0f-T re-runs** (σ 9.19; `e0f/*-a1`). K* at +5 dB, mean ± SD over
seeds 0–9:

| timing CV | held | 2-target | 3-target | 2 − held | 3 − 2 |
|---|---|---|---|---|---|
| 0 | 8.8 ± 1.2 | 14.5 ± 3.0 | 10.1 ± 1.4 | +5.7 ± 1.2 | −4.4 ± 1.1 |
| 0.10 | 8.8 ± 2.0 | 11.0 ± 2.7 | 9.4 ± 2.7 | +2.2 ± 0.9 | −1.6 ± 1.2 |
| 0.20 | 7.7 ± 1.3 | 10.8 ± 1.2 | 9.2 ± 2.8 | +3.1 ± 0.4 | −1.6 ± 1.1 |

Clean: held 38.4 ± 4.6; both moving formats ≥ 60 on every seed.

- **Registered verdicts:**
  - H0f SUPPORTED;
  - T1 SUPPORTED (narrowly: +2.2 vs 2 SE = 1.8);
  - T2 SUPPORTED;
  - secondary (a) "3 beats 2" FAILED in all three.
- **By the decision rule, E6 uses 2 targets.**
- Backward check: held 8.8 vs 9.5 ± 1.6 (static ear). Consistent.

**Interpretation: the moving-word capacity depends on an unvalidated
property of the ear.**
- Both ears agree that 2-target words beat held vowels in noise (6/6
  registered tests).
- But the size of the gain differs several-fold between two ears that
  differ only in DTW step weighting: at human timing, 2.7× vs 1.25×.
  And 3-target words go from best to worst.
- **A likely mechanism (not yet tested):** with weight 2, warping costs
  nothing extra per frame. Without a slope constraint, the alignment can
  stretch and squash freely, which erases the order and segment
  information that multi-target words carry. The old weighting
  penalized warping implicitly, but in a length-biased way.
- Both ears were validated only on single vowels (held, or one glide);
  neither on multi-part sounds. **Until the ear's handling of sequences
  is checked against human perception, moving-word capacity figures
  are not trustworthy, and neither is the 2-vs-3 decision.**
- What we can say: movement adds some capacity in noise, from about
  1.25× to 4× depending on the ear.

## E0g: Does the time-aware ear hear sequences like a human? (one-listener ABX)
**Status:** DONE 2026-12-11 (results below). Registered before any human
response was collected.

**Why:** the two DTW variants (v1: match weight 1, σ 8.03 dB; A1: match
weight 2, σ 9.19 dB) disagree several-fold on moving-word capacity. No
published human data on vowel sequences in noise can separate them
(literature check, 2026-12-11): all vowel-order data are in quiet, where
both ears are at ceiling. The closest model–human comparison (Jürgens et
al. 2007, an auditory model plus DTW on logatomes in noise) found the
model 4.6–13 dB worse than humans. So: one human, our sounds, our noise.

**Stimuli:**
- 1,800 candidate ABX trials, 6 categories:
  - held vs held;
  - 2-target, one target differs;
  - 3-target, middle differs;
  - 3-target, an end differs;
  - 3-target vs the same word with its middle dropped (2-target);
  - 2-target vs one of its own targets held.
- "Differs" means perturbed by a random step of 0.05–0.45 in unit
  articulation space (tongue position and height, lips, velum).
- Production: tract jitter 3.9%, timing CV 0.10, +5 dB speech-shaped
  noise. Audio is 16 kHz, exactly the ear's input, RMS-normalized.
- X is a fresh token of A or B (random). Which word is "A" is random.

**Selection** (from ear predictions only):
- Keep trials of moderate difficulty for a nearly noise-free ear (mean
  of both variants at σ 2 dB: 55–95%).
- Per category, take 25 of the trials where the variants disagree most
  at σ 2 dB, balanced by direction (13 v1-better, 12 A1-better; 14/11
  for one category).
- 150 test trials in a fixed random order, plus 6 easy practice trials
  (2-target vs held) with feedback. Test trials get no feedback.
- Each trial plays once (as the ear hears once). Page:
  `experiments/e0g_abx.py serve`, local only; only clicks and response
  times are logged.

**The ears' task:** X goes to whichever of A, B is nearer by DTW (single
noisy percepts; whitener fitted on 60 random words × 8 tokens).
Predictions use 200 internal-noise draws per trial on the σ grid
0–15 dB (step 0.5).

**Analysis:**
- **Primary:** for each variant, take the largest σ at which its mean
  predicted accuracy is ≥ the human's (σ = 0 if the human beats it even
  noise-free). Fit y ~ logistic(a + b·logit p_ear) on the human's
  responses.
  - **Verdict:** A1 if logLik(A1) − logLik(v1) > 2, v1 if < −2,
    otherwise inconclusive.
- **Secondary:**
  - human accuracy overall and per category vs each ear;
  - matched σ vs the C1-calibrated σ (v1 8.03, A1 9.19);
  - whether the human beats an ear even with zero internal noise.

**Power (simulated, before collecting data):** with the simulated
listener following either variant at 65–76% accuracy, the right variant
was picked decisively in 98–100% of 200 sessions, and the wrong one
decisively in 0%.
- Noise-free accuracy on the chosen set: v1 95%, A1 65%.
- A human scoring well above 65% therefore already counts against A1's
  single-listen hearing.
- Design history (disclosed): two earlier selections were rejected
  after simulated power checks.
  - The first compared ears at their C1 σ: it couldn't detect an
    A1-like listener (11–21%).
  - Hence matched-accuracy comparison, and selection at σ 2 dB.

**Consequences, fixed now:**
- The winning DTW variant becomes the ear for sequences (E6 and the
  copying check). The E0f/E0f-T result under that variant is the one
  used.
- If the matched σ differs from that variant's C1 σ by more than 2 dB,
  the internal-noise level depends on the assumed memory and decision
  rule. That gets resolved (and recorded) before E6.
- **If inconclusive:** later experiments run under both ears and report
  both.
- **If the human beats both ears noise-free:** the ear's representation,
  not its noise, is the bottleneck, and needs work before E6.

**Limits:** one listener, who knows the project (forced choice with no
feedback limits what that knowledge can do); no replay; headphones
assumed.

### E0g results (2026-12-11; `experiments/results/e0g/`, git-ignored, responses local)
Ethan, 150 test trials:
- **69.3% correct**; practice 6/6.
- First half 68%, second half 71%; "A" responses 45%; median response
  time 403 ms.

| category (25 each) | human | v1 @ matched σ | A1 @ matched σ |
|---|---|---|---|
| held vs held | **48%** | 67% | 52% |
| 2-target, one differs | 64% | 70% | 64% |
| 3-target, middle differs | 60% | 71% | 64% |
| 3-target, end differs | 72% | 70% | 72% |
| 3 vs 2, middle dropped | **84%** | 79% | **52%** |
| 2-target vs held | **88%** | **69%** | 88% |

- **Primary: INCONCLUSIVE.** logLik(A1) − logLik(v1) = +1.02 (A1 −91.34,
  v1 −92.36), inside ±2.
- **Secondary:**
  - **A1:** the human beats A1 even with zero internal noise (69.3% vs
    65.3%).
  - **v1:** the matched σ is **2.5 dB**, vs the C1-calibrated 8.03 dB,
    a gap well over 2 dB.
  - **Per category** (about ±10 points each):
    - neither ear matches the human everywhere;
    - A1 cannot hear a dropped middle (52% vs human 84%), as the
      free-warping explanation predicted;
    - v1 under-hears 2-target vs held (69% vs 88%), and over-hears
      differences between held vowels, which the human heard at chance.
- *Exploratory, not registered:* plain likelihood without the free
  mapping favours v1 (−138 vs −268). This is unfair to A1, whose σ = 0
  predictions are nearly deterministic.

**Consequences, as registered:**
1. Inconclusive, so the two variants can't be ranked on this evidence.
2. v1's matched σ is far below its C1 value. **The ear's internal-noise
   level depends on the assumed memory and decision rule, and this must
   be resolved before E6.**
   - The C1 calibration (40-exemplar memory, 5-nearest) put all
     listener limits into sensory noise. Single-listen comparison says
     sensory noise is much smaller.
   - The rest presumably lives in memory and categorization.
3. A1's single-listen hearing is worse than human even noise-free; its
   unconstrained warping loses sequence information humans use.

**Bottom line:** neither ear version is human-like on sequences. The
capacity figures for moving words (E0f, E0f-T, under both ears) are
not to be relied on until the ear is revised and re-validated against
both human data sets (vowel identification and this ABX).

## E0h: Revise the ear with both human data sets
**Status:** REGISTERED 2026-12-11, before any fitting. The model family
and checks are fixed below.

**Why:** E0g showed neither DTW variant hears sequences like a human.
- v1 tracks order but over-hears held-vowel differences.
- A1 loses dropped middles.
- The C1-calibrated internal noise (8–9 dB) is far above the 2.5 dB
  that single-listen comparison implies.

**Revised ear:**
1. **Alignment:** match steps cost 2c, stretch/squash steps cost
   (1 + κ)c, normalized by n + m.
   - **Both earlier ears are in this family** (verified on 300 random
     triples, 300/300 identical decisions):
     - κ = 0 is A1;
     - κ = 1 ranks every alignment exactly as v1 (all costs × 2).
   - So the "length bias" fixed in E0e-A1 and a warping penalty are one
     knob, and human data choose it.
2. **Noise in two places:**
   - sensory σ_s on every percept;
   - memory σ_m on stored exemplars as well (their total noise is
     √(σ_s² + σ_m²)).
   - ABX (sounds a second apart) uses σ_s only.
3. **Lapse rate ℓ** in ABX fits (random guessing on a fraction of
   trials, standard in psychophysics). It is given equally to every
   model compared.

**Fitting** (Ethan's 150 E0g responses, plain binomial likelihood):
- Grid: κ ∈ {0, 0.25, 0.5, 1, 2, 4}, σ_s ∈ 0–8 dB (step 0.5),
  ℓ ∈ 0–0.4 (step 0.05).
- Predictions: 200 internal-noise draws per trial, common across κ.
  Whiteners are refitted per σ_s on E0g's calibration words.
- Code: `experiments/e0h_ear_fit.py`.

**V1 (primary), held-out ABX:**
- Stratified 5-fold cross-validation (fixed seed). Each model's free
  parameters are fitted on 4/5 and scored on the held-out 1/5:
  - revised: κ, σ_s, ℓ free;
  - A1: κ = 0, σ_s and ℓ free;
  - v1: κ = 1, σ_s and ℓ free.
- **Adopt the revised ear only if** its summed held-out log-likelihood
  beats both A1 and v1 by more than 2.

**If adopted:**
- **C1:** κ and σ_s fixed at the full-data fit; σ_m fitted by bisection
  (0.25–200 dB) so held P&B vowels reach 90 ± 3% at +5 dB.
  - If the ear is below 90% even with σ_m = 0, C1 fails and the
    revision is not adopted.
- **V2:** C2 must hold (onset-to-offset tracks beat flat ones on
  Hillenbrand men by > 2 SE, quiet and +5 dB). C3 is reported.
- **If C1 and V2 hold:**
  - re-run E0f and E0f-T (registered hypotheses and the 2-vs-3 rule)
    with κ, σ_s, σ_m;
  - these become the capacity estimates and decide E6's word format.

**V3, a second listening session (conditional):** only if the ear is
adopted, and only if a simulated power check shows it can falsify the
revised ear.
- Trials: representative pairs, not selected for v1/A1 disagreement.
- Registered separately before Ethan listens.
- It tests generalization beyond the E0g trial set. V1 can't, because
  E0g's trials were picked where the two old ears disagree.

**If not adopted:** no ear is validated for sequences. Later
experiments report results under each candidate ear.

**Limits:** one listener; 150 trials for 3 fitted ABX parameters; the
κ grid is coarse (6 values).

### E0h results, V1 stage (2026-12-11; `experiments/results/e0g/e0h_fit.json`)

| model | held-out logLik (5-fold) | full fit |
|---|---|---|
| **revised** | **−96.31** | κ 0.25, σ_s 2 dB, lapse 0.15 (logLik −92.97) |
| A1 (κ 0) | −99.90 | σ_s 2 dB, lapse 0.35 |
| v1 (κ 1) | −105.50 | σ_s 1 dB, lapse 0.40 (grid edge) |

- **V1 as registered: ADOPT** (margin +3.59 over the better old ear).
- **Post hoc baselines (not registered), same folds:**
  - a constant 69% for every trial scores **−94.82**;
  - per-category rates score **−91.67**.
- **So no ear, including the revised one, predicts which trials Ethan
  got right better than his average score alone.** The registered
  criterion compared ears only with each other, without a null model.
  That was a design gap in the registration.
- The revised ear is the least bad of the three, not a validated model
  of human sequence hearing.
- Category pattern at the revised fit (human vs ear):
  - held 48% vs 61%;
  - middle dropped 84% vs 66%;
  - 2-target vs held 88% vs 70%.
  - Humans don't hear small held-vowel differences in noise, but
    easily hear changes in a word's movement structure. The ears are
    flatter on both counts.

**Paused before C1/V2 and the E0f re-runs.** Running them would turn
an unvalidated ear into capacity figures. The decision on how to
proceed goes to Ethan.

## E0i: Spectral-change features, and the ear used from here on
**Status:** REGISTERED 2026-12-11, before fitting. Ethan approved running
E0i, the copying check and E6 in succession overnight, with every
decision rule fixed in advance.

**Why:** E0h's best ear can't predict Ethan's trial-level ABX responses
better than his average score. Its failures point one way: humans
under-hear static spectral detail and over-hear changes in movement
structure.
- Human hearing is especially sensitive to spectral change.
- Standard speech recognition adds regression "delta" features
  (frame-to-frame change over ±2 frames) for this reason.

**Ear family:** the E0h ear plus w × deltas of the whitened frames,
appended to each frame. Internal noise propagates into the deltas.
w = 0 is the E0h revised ear.
- Grid: κ ∈ {0, 0.25, 0.5, 1, 2, 4}, w ∈ {0, 0.5, 1, 2, 4}, σ_s 0–6 dB
  (step 0.5), lapse 0–0.4.
- 200 draws per trial; the same folds as E0h.
- Code: `experiments/e0i_delta_fit.py`.

**Primary (stricter bar):** the delta ear's summed held-out
log-likelihood beats the **per-category-rate baseline** (−91.67 on these
folds) by more than 2.
- **Pass:** the delta ear is the validated ear.
- **Fail:** "best available" = whichever of the delta ear and the E0h
  revised ear has the higher held-out log-likelihood, labelled
  **unvalidated**. All later results carry that label.

**Then, with the chosen ear (κ, w, σ_s fixed at its full-data fit):**
1. **C1:** σ_m fitted by bisection so held P&B vowels reach 90% at
   +5 dB. If that's unreachable even at σ_m ≈ 0, the run proceeds at
   σ_m = 0.25, flagged. **V2:** C2 is reported, also flagged if it
   fails.
2. **E0f and E0f-T** re-run with the chosen ear (same hypotheses, seeds
   and the 2-vs-3 rule at CV 0.10). Their verdict sets E6's number of
   targets.
   - If 2-target words don't beat held vowels at CV 0.10 (T1 fails),
     E6 runs with 2 targets anyway as an exploratory, flagged run.

### E0i results and chosen ear (2026-12-11; `e0g/e0i_fit.json`, `e0e/20261211-221745-e0h`)
- **E0i FAILED.**
  - Delta ear, held-out logLik −92.90, with best fit w = 0 (deltas
    unused).
  - E0h revised ear −92.79.
  - Baselines: per-category −91.67, constant −94.82.
- **Chosen ear (registered rule: best available, UNVALIDATED):** κ 0.25,
  w 0, σ_s 3.5 dB.
  - The E0i grid (different draws, σ grid to 6 dB) put σ_s at 3.5 dB
    rather than E0h's 2 dB.
  - It now beats the constant-rate baseline, but not the per-category
    one.
- **C1 MET:** σ_m = 12.32 dB gives 90.0% (96.9% with σ_m = 0).
- **V2/C2 FAILED (flagged):**
  - quiet: onset-to-offset +3.7 ± 0.8;
  - +5 dB: +0.9 ± 0.6.
  - So the chosen ear barely benefits from vowel movement in noise,
    unlike humans. C3 failed (68.7% vs 88.5%).
- **Every result below that uses this ear is labelled "unvalidated
  ear".**

### E0f / E0f-T under the chosen ear (unvalidated ear; `e0f/*-e0i`)
K* at +5 dB, mean ± SD over seeds 0–9:

| timing CV | held | 2-target | 3-target | 2 − held | 3 − 2 |
|---|---|---|---|---|---|
| 0 | 10.3 ± 1.3 | 18.2 ± 5.1 | 23.2 ± 5.4 | +7.9 ± 1.6 | +5.0 ± 2.5 |
| **0.10** | 8.9 ± 1.9 | 17.9 ± 5.9 | 18.0 ± 5.0 | **+9.0 ± 1.8** | **+0.1 ± 2.5** |
| 0.20 | 7.5 ± 1.9 | 14.0 ± 3.9 | 14.5 ± 3.8 | +6.5 ± 1.4 | +0.5 ± 1.9 |

Clean: held 41.1; both moving formats ≥ 60.
- H0f, T1 and T2 SUPPORTED.
- 3 vs 2 not supported at CV 0.10, so **E6 uses 2 targets** (the rule).
- Across the three ears tried (v1, A1, chosen), 2-target words beat held
  vowels in noise in every registered test. At human timing the gain is
  1.25–2.7×; under the chosen ear it is 2.0×.

## E3c: Can agents copy moving words through the chosen ear?
**Status:** REGISTERED 2026-12-11, before any non-smoke run. A smoke run
(1 seed, placeholder ear, numbers hidden) checked the code and timing.
Results are labelled "unvalidated ear".

**Design:** `experiments/e3c_copying.py`, `experiments/lib/seq_agent.py`.
- Seeds 0–4. Conditions: k targets (k from E0f-T's rule under the chosen
  ear) and k = 1 (held control).
- 10 random original words per seed and condition. Production as
  E0f-T: tract jitter 3.9%, timing CV 0.10, 450 ms, +5 dB SSN.
- **Chains of 4 generations.** Each copier is a fresh agent:
  - its own babble: 200 random k-target words, each heard 5× through the
    channel, giving its learned metric;
  - it hears 5 tokens of the previous word (stored with memory noise);
  - it imitates by (a) the babble item nearest by the objective, or
    (b) that plus 30 accept-if-better local-search steps (step 0.08
    unit), each judged on one fresh self-heard production.
- **Reference listener:** own babble metric, 10 memory exemplars of each
  original. It identifies 10 fresh tokens of every word at every
  generation (closed set of 10).

**Hypotheses** (for the moving condition, with the method chosen by the
rule below):
- **Method rule:** E6 uses local search if search minus babble-only, in
  gen-1 identification relative to gen 0, exceeds 2 SE; otherwise
  babble-only.
- **H3a:** gen-1 copies are identified as their original at ≥ 2/3 of
  gen-0 accuracy (mean over seeds).
- **H3b:** gen-4 copies keep ≥ 50% of the original's articulatory path
  length (median per seed, then mean).
- Reported: the held control under both methods; all generations.
- **E6 runs whatever the outcome.** If H3a fails, E6's results are also
  flagged "copying doesn't preserve words".

### E3c results (2026-12-11; `e3c/20261211-225247`, 3.4 min; unvalidated ear)
Identification by the reference listener (closed set of 10; chance 0.10),
mean ± SE over 5 seeds:

| condition | gen 0 | gen 1 | gen 4 |
|---|---|---|---|
| k=2, babble | 0.37 ± 0.03 | 0.18 ± 0.02 | 0.12 |
| k=2, search | 0.31 ± 0.06 | 0.16 ± 0.04 | 0.13 |
| k=1, babble (held) | 0.28 ± 0.05 | 0.20 ± 0.03 | 0.12 |
| k=1, search (held) | 0.21 ± 0.04 | 0.14 ± 0.03 | 0.12 |

- **Method rule:** search − babble = +0.06 ± 0.13, not > 2 SE → E6 uses
  babble-only.
- **H3a FALSIFIED:** gen-1 relative identification 0.48 (needs ≥ 0.67).
  E6 results therefore carry the flag "copying doesn't preserve words".
- **H3b SUPPORTED as registered (1.12), but uninformative** (post hoc
  note): the copies are near-random babble words, and random 2-target
  words have about the same path length as the originals. The criterion
  could not distinguish copying from replacement.

**Post hoc observations (not registered):**
- Gen 0 is already poor: 10 *random* words are identified at only
  28–37%. E0f's K* ≈ 18 at 90% used greedy *max-min-selected* words from
  a large pool, so it measures the channel's best case, not what random
  vocabularies get. Under the chosen ear (memory noise σ_m 12.3 dB on
  top of σ_s 3.5 dB, +5 dB SSN), random words sit far too close
  together.
- Copies fall to near chance in 1–2 generations, for moving and held
  words alike. Local search did not help.

## E6 (moving-word naming game): registration
**Status:** REGISTERED 2026-12-11, superseding the E6 draft and hold
below. Results are labelled "unvalidated ear".

**Design:** `experiments/e6_moving_naming.py`.
- 10 agents, 20 objects, 20,000 games (half of E1's H1c, for compute).
  Seeds 0–4, the moving condition (k from E0f-T) and held (k = 1) paired
  on seeds.
- **Ear:** the chosen ear; recognition by 5-nearest-exemplar mean DTW
  over a FIFO memory of 40 per object.
- **Hearer:** stores every token. On the 1st, 11th, 21st… store of an
  object, it re-imitates that object's word toward its last 10
  exemplars, by the E3c-chosen method (search = 10 steps).
- **Speaker:**
  - invents a random babble word when it has none;
  - self-monitors with 1 redraw, or 3 after a misunderstanding with that
    competitor (E1-A3).
  - **Shift away, sequence version:** after a misunderstanding (o heard
    as o′), b(o, o′) rises by 0.1 (cap 0.5). The speaker then takes 5
    local-search steps on its word for o, minimizing
    D(word, mem o) − Σ b·D(word, mem o′), over the 2 largest b.
- **Test:** each speaker says each object 5 times (with self-monitoring);
  every other agent recognizes.
  - Test success = mean over speaker × hearer × object.
  - "Communicable" means per-object success ≥ 80%.

**Hypotheses:**
- **H6a (primary):** test success, moving minus held, > 2 paired SE.
- **H6b:** target reuse in the moving condition, compared with random
  vocabularies of the same size and k.
  - Measure: targets per cluster, from single-linkage clustering in
    unit articulation space at 0.10.
  - Criterion: agents minus random > 2 SE.
- Reported: communicable objects, last-1,000-game success, path
  length, run time.

### E6 results (2026-12-12; `e6/20261212-011840`, 146 min; unvalidated ear; flag: copying doesn't preserve words)
20 objects, so chance test success is 5%.

| condition | test success | communicable objects | last-1,000 games | best object |
|---|---|---|---|---|
| moving (k=2) | 9.1% ± 0.9% | 0 | 9.0% | 19–33% |
| held (k=1) | 11.6% ± 1.3% | 0 | 11.7% | 29–49% |

- **H6a FALSIFIED:** moving − held = −2.5% ± 0.9% (held slightly
  better).
- **H6b SUPPORTED as registered, but uninterpretable** (post hoc note):
  targets per cluster 1.07 vs random 1.01 (+0.06 ± 0.03). No vocabulary
  formed (no object communicable in any run), so there is no language
  whose parts could be reused. The small excess probably reflects
  agents converging on a few babble regions, not combinatorial reuse.
- **No language formed in either condition.** Game success rose from
  chance (5–6%) to about 9–12% over 20,000 games and was still creeping
  up. For comparison, E1-A4 (held vowels, older ear, 40,000 games) reached
  45%. The held condition here is far below that, so the shortfall is
  in this setup (the chosen ear's noise, the sequence pipeline, half
  the games), not in moving words as such.

**Interpretation:** E6 tested nothing about moving words, because the
game never got off the ground. E3c shows why: with the chosen ear, even
a fresh random vocabulary is hard to tell apart (28–37% for 10 words),
and imitation loses most of a word in one step. The bottleneck is
upstream of E6.

### E6-D: Why did no language form? (diagnostic; held words, memory noise on/off)
**Status:** REGISTERED 2026-12-12, before the full run. **Disclosure:** the
timing smoke test (1 seed, 300 games, `e6/*-e6d-smoke-quick`) printed its
scores before this registration: σ_m 0 → 40%, σ_m 12.3 → 25%. Those are
too short to count; they are reported here only so the leak is on record.

**Question:** E6's held condition reached 12% (20 objects), against E1-A4's
45%. Is the cause the chosen ear's memory noise (σ_m 12.3 dB), or
something else in the sequence game (DTW ear, per-agent whitener,
local-search shift rule)?

**Design:** `e6_moving_naming.py` diagnostic mode (`--sigma-m 0 12.3158
--objects 5 --games 10000 --k 1`). Same code as E6, held words only.
- World of E1-A4 H1b: 10 agents, 5 objects, 10,000 games. Reference:
  E1-A4 H1b reached 91.1 ± 4.7% (summary ear, different code).
- Two arms, paired on seeds 0–4: σ_m = 0 and σ_m = 12.32 (chosen ear).
  Everything else as the chosen ear (σ_s 3.5, κ 0.25, w 0).
- Measure: test success, as in E6 (5 tokens per speaker × object).

**Pre-set reading** (bar 80%, as E1 H1b; difference by paired SE):
- **A, memory noise is the main cause:** σ_m 0 ≥ 80%, σ_m 12.3 < 80%, and
  σ_m 0 − σ_m 12.3 > 2 SE.
- **B, the sequence game itself fails:** both arms < 80%. Next step:
  check the pieces that differ from E1-A4.
- **C, the setup works at 5 objects:** both arms ≥ 80%. E6's failure is
  about scale (20 objects, 20,000 games), not noise or code.
- Any other pattern is reported as is, without a verdict.

**E6-D results (2026-12-12; `e6/20261212-073324-e6d`, 30 min).** Held
words, 10 agents, 5 objects, 10,000 games, seeds 0–4.

| memory noise σ_m | test success | per seed | communicable | last 1,000 games |
|---|---|---|---|---|
| 0 dB | **89.6 ± 3.7%** | 97, 92, 97, 79, 83% | 4.0 / 5 | 89.4% |
| 12.32 dB (chosen ear) | **57.3 ± 3.7%** | 56, 51, 72, 52, 55% | 1.0 / 5 | 57.9% |

- Difference: +32.3% ± 3.5% (paired SE).
- **Reading A: memory noise is the main cause.** Without it, the
  sequence game code with the time-aware ear matches E1-A4 H1b (91.1%).
  With the chosen ear's memory noise, it fails even at 5 objects.
- So the sequence pipeline (DTW ear, per-agent whitener, local-search
  shift rule) is not what broke E6. The chosen ear's σ_m is.
- **Not shown:** whether σ_m 12.3 dB is wrong, or right for humans but
  standing in for experience the agents lack (e.g. a lifetime of learned
  categories). Also not shown: whether moving words beat held ones once
  the noise is lower.

**What C1's 90% contains (reading, 2026-12-12; Parikh & Loizou 2005,
§II.A.1 and §IV).** C1 fits the ear's noise so that held synthetic
vowels reach 90% at +5 dB. The human figure comes from a different task:

| | humans (P&L 2005) | C1 model task |
|---|---|---|
| tokens | natural /hVd/ words (Hillenbrand 1995) | Klatt steady-state, flat formants |
| talkers | 43 (20 men, 23 women), mixed at random | one (P&B male means) |
| vowels | 11 | 10 |
| listeners | 9 untrained students; short practice in quiet; no feedback | 40 learned tokens of the one talker |
| quiet / +5 / 0 / −5 dB SSN | 98.5 / ≈90 / ≈90 / 74% | (A4 ear) 97.1 / 90.1 / 71.2 / 39.5% |

- **Human accuracy is flat from +5 to 0 dB** (≈ 90% at both). Tripling
  the noise power costs humans nothing, so most of their 10% error at
  +5 dB is not caused by the noise. The model's accuracy, which is
  driven by noise, falls 19 points over the same step.
- Likely sources of the human error that the model doesn't share:
  mixed men's and women's voices (multi-talker contexts cost 10–15% in
  identification reviews; not checked for vowels in noise), untrained
  listeners without feedback, and 11 response options.
- **So σ_m = 12.3 dB is a stand-in.** It turns talker variability and
  task load into memory noise inside a single-talker world. That is
  the double-counting suspected in E0d. The agents' world has one tract
  shared by all agents, so the stand-in doesn't correspond to a
  constraint they face.
- What is grounded directly: σ_s = 3.5 dB, fitted to single-listen ABX
  data from one listener (E0h/E0i), although the full ear did not beat
  the baselines there.

**E6-D2: memory-noise sweep (registered 2026-12-12, descriptive).**
Same design as E6-D (held words, 10 agents, 5 objects, 10,000 games,
seeds 0–4), σ_m = 3, 6, 9 dB, added to the 0 and 12.32 dB arms already
run. No hypothesis: it reports how test success falls with memory noise
(a cliff or a slope), so the σ_m chosen next can be judged by its cost.
No smoke run; the code is unchanged from E6-D.

**Search for a matched benchmark (2026-12-12).** Wanted: vowel
identification in noise, one talker, practised listeners, to re-fit σ_m.
None found that can be fitted. What turned up:
- **Shen & Pearson 2017** (JASA 141:1835; PMC5871221): Klatt steady-state
  vowels, one synthetic voice (F0 125 Hz), 5 vowels (/a i u æ ɜ/),
  sequences of 5, LTSS-matched noise, 6 listeners with > 4 h practice
  and feedback. 100 ms vowels at 1/s: performance "approached 100 RAU
  for an SNR of 5 dB". This is the closest match to the agents'
  situation, and it is at ceiling at +5 dB. That is consistent with small
  memory noise, but ceiling data can't fix a value. Only 5 widely spaced
  vowels, so it is easier than our tests.
- **Jin & Liu 2014** (Front Neurosci 8:305; PMC4212258): one female
  talker (Hillenbrand /hVd/), vowel nuclei with transitions removed and
  duration equalized at 170 ms, 12 vowels, 15 min training with feedback
  on *other* talkers. Native listeners scored only 88% in quiet. Their
  errors come from tokens stripped of the dynamic and duration cues
  their lifelong categories use, a category mismatch our agents don't
  have (they learn categories from the very tokens they hear). The
  per-SNR curves are in a figure, not read.
- No study found comparing one talker with many for vowels in noise.
  The 10–15% multi-talker cost is a review figure for word
  identification (not checked for vowels).

**Reading:** every human identification benchmark found folds in
something absent from the agents' world: many talkers, or categories
learned from other speech. The single-voice, practised case is at
ceiling at +5 dB. Nothing supports σ_m ≈ 12 dB for the agents; nothing
fixes a nonzero value either.

**E6-D2 results (2026-12-12; `e6/20261212-081923-e6d-sweep`, 36 min).**
Held words, 5 objects, seeds 0–4 (0 and 12.32 dB from E6-D):

| σ_m (dB) | 0 | 3 | 6 | 9 | 12.32 |
|---|---|---|---|---|---|
| total memory noise √(3.5²+σ_m²) | 3.5 | 4.6 | 6.9 | 9.7 | 12.8 |
| test success | 89.6 ± 3.7% | 89.8 ± 6.3% | 75.3 ± 5.6% | 74.5 ± 0.4% | 57.3 ± 3.7% |
| communicable (of 5) | 4.0 | 4.2 | 2.6 | 2.6 | 1.0 |

- **Flat up to 3 dB, then a drop by 6 dB**, a plateau to 9 dB, and a
  further drop at 12.3 dB. Not a smooth slope.
- The choice between 0 and 3 dB doesn't matter at this scale. Anything
  ≥ 6 dB costs about 15 points or more.

## E6-R: E6 re-run with memory noise 0
**Status:** REGISTERED 2026-12-12, before any run under this ear.
Results labelled "unvalidated ear".

**Ear decision (not a fit):** σ_s = 3.5 dB, κ = 0.25, w = 0, **σ_m = 0**
(`experiments/data/ear_e6r.txt`). Reasons, in the notes above:
- C1's 90% human target includes 43 mixed talkers and untrained
  listeners, and human accuracy is flat from +5 to 0 dB.
- The closest single-voice, practised-listener data are at ceiling at
  +5 dB.
- E6-D2: 0 and 3 dB give the same success at 5 objects.

**Chain** (all registered rules unchanged, re-applied under this ear):
1. **E0f-T, timing CV 0.10, +5 dB:** k = 3 if 3-target K\* − 2-target
   K\* > 2 SE, else k = 2.
2. **E3c** with that k: method rule and H3a/H3b as registered.
   - **New gate:** if H3a fails (gen-1 copies < 2/3 of gen-0
     identification), **stop**. E6 is not run, because a naming game
     can't test word form when copying loses words (lesson from E6).
3. **E6** with k and the method: design, H6a and H6b as registered.
   - **H6b is interpreted only if** the moving condition averages ≥ 1
     communicable object. Otherwise it is reported as uninterpretable,
     as in E6.
- Engineering only: E6 runs all 10 jobs at once (no slow tail). Each job
  has its own seeds, so results don't depend on this. An exact
  early-abandoning DTW was tried: bit-identical, no speed gain, removed.

### E6-R results (2026-12-12): stopped at the copying gate
**Step 1, E0f-T at CV 0.10, +5 dB** (`e0f/20261212-085921-tcv0.1-e6r`,
9.5 min):
- held K\* 20.7 ± 2.9; 2-target and 3-target both **60.0, the k_max
  ceiling**, in every seed.
- H0f SUPPORTED (+39.3 ± 1.0). 3 − 2 = 0 by ceiling, so the rule gives
  k = 2, but here the rule *couldn't* tell them apart.
- With memory noise 0, the channel holds at least 3× as many 2-target
  words as held vowels.

**Step 2, E3c with k = 2** (`e3c/20261212-090303`, 3.7 min).
Identification by generation (closed set of 10, chance 0.10):

| condition | gen 0 | gen 1 | gen 2 | gen 4 |
|---|---|---|---|---|
| k=2, babble | 0.89 ± 0.03 | 0.44 ± 0.05 | 0.24 ± 0.05 | 0.22 ± 0.04 |
| k=2, search | 0.92 ± 0.03 | 0.44 ± 0.05 | 0.26 ± 0.07 | 0.18 ± 0.02 |
| k=1, babble | 0.67 ± 0.02 | 0.38 ± 0.03 | 0.28 ± 0.05 | 0.17 ± 0.03 |
| k=1, search | 0.65 ± 0.05 | 0.37 ± 0.04 | 0.29 ± 0.03 | 0.22 ± 0.04 |

- Method rule: search − babble −0.02 ± 0.08 → babble.
- **H3a FALSIFIED** (0.50 < 0.67). **Gate: chain stopped; E6 not run.**
- H3b 0.99, uninformative as before.

**Reading (post hoc):**
- The ear is no longer the bottleneck. Random 2-target words are
  identified at 89% (held: 67%; under σ_m 12.3: 37%).
- **Imitation is now the bottleneck.** One copy loses half the
  identifiability, for held and moving words alike. Local search
  (30 steps, each judged on one noisy production) adds nothing.
- Likely cause, untested: a copier picks the nearest of only 200 random
  babble words. For 2-target words (8 articulatory dimensions) that is
  sparse coverage, and the registration's own evidence cites about 10³
  babbles in comparable models.

## E3d: Does more babbling fix copying?
**Status:** REGISTERED 2026-12-12, before any run (no smoke run; the
change only sets the copier's babble size).

**Question:** under the E6-R ear, one copy halves identification
(E6-R step 2). Is the cause the copier's sparse babble (200 random
words; comparable models use about 10³)?

**Design:** E3c exactly as registered, same seeds, k = 2 and k = 1, both
methods, ear `experiments/data/ear_e6r.txt`. One change: each **copier**
babbles **1,000** words (each heard 5×), which also sets its learned
metric. The reference listener keeps 200, so gen 0 is identical to
E6-R step 2.

**Hypotheses** (moving condition, method chosen by the E3c rule):
- **H3a** as registered: gen-1 relative identification ≥ 2/3.
- **H3d:** gen-1 relative identification exceeds E6-R step 2's value for
  the same method (0.50 babble, 0.48 search) by > 2 SE, paired on seed.
  Supported means babble amount matters.
- **Next step, fixed now:** if H3a passes, propose E6 with 1,000-word
  babble (not run automatically). If it fails, report and stop.

### E3d results (2026-12-12; `e3c/20261212-093328-b1000`, 11.5 min)
Gen 0 is identical to E6-R step 2, as designed.

| condition | gen 0 | gen 1 | gen 1 relative (vs 200 babble) | paired diff |
|---|---|---|---|---|
| k=2, babble | 0.89 | 0.45 ± 0.06 | 0.51 (0.50) | +0.01 ± 0.11 |
| k=2, search | 0.92 | 0.58 ± 0.06 | 0.62 (0.48) | +0.14 ± 0.04 |
| k=1, babble | 0.67 | 0.43 ± 0.04 | 0.64 (0.57) | +0.07 ± 0.09 |
| k=1, search | 0.65 | 0.41 ± 0.05 | 0.64 (0.58) | +0.06 ± 0.11 |

- Method rule: search − babble +0.11 ± 0.09, not > 2 SE → babble.
- **H3a FALSIFIED** (0.51). **H3d NOT SUPPORTED** for the chosen method
  (+0.01 ± 0.11). Per the registration: stop, no E6.
- **Unregistered observation:** with search, 1,000 babbles did help
  (+0.14 ± 0.04, relative 0.62, near the 2/3 bar). With babble-only
  they did not.
- **Likely cause, found on reading the code (post hoc):** `imitate`
  scores each babble item on its *first* self-heard percept only. The
  other 4 hearings are stored but unused. Each local-search candidate is
  likewise judged on one noisy production. Picking the best of 1,000
  single noisy scores rewards lucky noise (winner's curse), so more
  babble doesn't help babble-only. Search partly corrects this, because
  later steps re-test the current word against new candidates.

## E3e: Does judging on repeated self-hearings fix copying?
**Status:** REGISTERED 2026-12-12, before any run (no smoke run).

**Question:** E3d suggests copiers pick lucky noise, because each choice
is scored on one noisy self-percept. Does averaging fix it?

**Design:** E3d exactly (seeds, k = 2 and 1, both methods, copier babble
1,000, reference babble 200, ear `ear_e6r.txt`), with two changes in
`imitate`, whose defaults reproduce the original:
- each babble item is scored by its mean objective over **all 5** stored
  self-percepts;
- each local-search judgement (current word and candidate) uses the mean
  over **3** fresh productions.

Run: `e3c_copying --k 2 --babble 1000 --percepts 5 --judge 3`.

**Hypotheses** (moving condition, method by the E3c rule):
- **H3a** as registered: gen-1 relative identification ≥ 2/3.
- **H3e:** gen-1 relative identification exceeds E3d's for the same
  method (0.51 babble, 0.62 search) by > 2 SE, paired on seed.
- **If H3a passes:** propose E6 with these imitation settings, not run
  automatically. If it fails: report and stop.

### E3e results (2026-12-12; `e3c/20261212-101039-b1000-p5j3`, 13.5 min)

| condition | gen 0 | gen 1 | gen 2 | gen 4 | gen-1 relative (E3d) | paired diff |
|---|---|---|---|---|---|---|
| k=2, babble | 0.89 | 0.65 ± 0.06 | 0.54 ± 0.06 | 0.31 ± 0.07 | **0.73** (0.51) | +0.22 ± 0.08 |
| k=2, search | 0.92 | 0.69 ± 0.03 | 0.45 ± 0.08 | 0.33 ± 0.03 | 0.75 (0.62) | +0.12 ± 0.05 |
| k=1, babble | 0.67 | 0.48 ± 0.02 | 0.42 ± 0.04 | 0.38 ± 0.04 | 0.71 (0.64) | +0.08 ± 0.07 |
| k=1, search | 0.65 | 0.45 ± 0.05 | 0.38 ± 0.01 | 0.28 ± 0.04 | 0.70 (0.64) | +0.06 ± 0.11 |

- Method rule: search − babble +0.02 ± 0.06 → babble.
- **H3a SUPPORTED** (0.73 ≥ 0.67). **H3e SUPPORTED** (+0.22 ± 0.08).
  H3b 0.89 (uninformative, as before).
- Judging on averaged self-hearings was the missing piece: babble-only
  copying went from 0.51 to 0.73. The single-percept winner's curse
  read in E3d is consistent with this.
- Copies still degrade over a chain with no community (gen 4: 0.31 of a
  possible 0.89). In E6, hearers re-imitate toward a shared memory, so
  this one-way chain is a harsher test than the game.
- Per the registration: E6 with these settings is proposed, not run.

## E3f: Is a 200-word babble enough when judging is averaged?
**Status:** REGISTERED 2026-12-12, before any run.

**Why:** E3e's settings (1,000 babble × 5 percepts) cost about 25× more
per re-imitation in E6. Check whether the cheaper babble passes too.

**Design:** E3e exactly, except copier babble **200**
(`e3c_copying --k 2 --percepts 5 --judge 3`).

**Hypothesis:** H3a as registered (gen-1 relative ≥ 2/3, method by the
E3c rule).
- **Passes:** E6 will use 200 babble, 5 percepts, judge 3.
- **Fails:** E6 will use E3e's 1,000 babble.
- Either way E6 is proposed, not run automatically.

### E3f results (2026-12-12; `e3c/20261212-102356-p5j3`, 4.1 min)
- k=2 babble: gen 1 0.54 ± 0.05, relative **0.60 ± 0.03**; search 0.67 ± 0.04
  (rule: +0.06 ± 0.04 → babble). Held: 0.77 babble, 0.79 search.
- **H3a FALSIFIED** (0.60). Per the registration, E6 uses E3e's
  settings: 1,000 babble, 5 percepts, judge 3.
- Both babble size and averaged judging matter for 2-target words (E3d:
  1,000 × 1 → 0.51; E3f: 200 × 5 → 0.60; E3e: 1,000 × 5 → 0.73).

## E6-R2: the naming game with working copying
**Status:** REGISTERED 2026-12-12, before any run.

E6 exactly as registered (10 agents, 20 objects, 20,000 games, seeds 0–4,
moving k = 2 vs held, paired), with every setting fixed by earlier tests:
- ear `ear_e6r.txt` (σ_m = 0);
- babble-only imitation (E3e rule);
- 1,000 babbles, 5 self-percepts averaged, judge 3 (E3e/E3f).

`e6_moving_naming --k 2 --method babble --babble 1000 --percepts 5
--judge 3 --tag=-r2`.

- **H6a, H6b** as registered. H6b is read only if the moving condition
  averages ≥ 1 communicable object (E6-R rule).
- Also reported: success curves, communicable objects, and test
  success vs chance (5%) for each condition.
- Estimated 3–5 h, all 10 jobs at once.

### E6-R2 results (2026-12-12; `e6/20261212-181424-r2`, 415 min; unvalidated ear)
20 objects, so chance is 5%. ± is SD over the 5 seeds.

| condition | test success | communicable objects (of 20) | last-1,000 games |
|---|---|---|---|
| moving (k=2) | **63.3% ± 6.4%** | 6.8 (5–8) | 64.3% |
| held (k=1) | 46.3% ± 3.4% | 4.8 (3–6) | 46.5% |

Per seed, moving beat held in every seed (moving 55–74%, held 43–52%).

- **H6a SUPPORTED:** moving − held = +17.0% ± 2.7% (paired SE).
- **H6b SUPPORTED** (readable: moving averages 6.8 communicable
  objects): 1.11 targets per cluster vs random 1.01 (+0.10 ± 0.02).
  The excess is small; it says agents' words share targets somewhat
  more than random words do. It does not yet show reuse of parts as
  meaningful units.
- **Language formed** in both conditions, unlike E6. Every run has
  objects at 96–100% and objects near 0%.
- **Success curves** (mean success per 2,000-game bin):
  - moving: 18 34 46 54 61 62 63 60 58 63%. It levels off by about
    game 10,000.
  - held: 17 30 37 38 39 39 42 44 44 46%. It is still slowly rising
    at 20,000.
  - So the gap at 20,000 games is as registered. It is not shown
    that held would stay behind with longer runs.
- Fixing memory noise and imitation (E6-D, E3e) moved held from 11.6%
  to 46%, and moving from 9.1% to 63%.

## E3v: Can agents copy words whose length they must also guess?
**Status:** REGISTERED 2026-12-12. A smoke run (1 seed) checked the code
and timing; only its error count and final line were viewed, no scores.

**Why:** step 1 of the 2026-12-12 plan (VISION.md) replaces fixed-length
words with variable-length ones. A naming game is only worth running if
copying works (lesson from E6).

**Design:** `e3c_copying.py` with `--k 0`, `SEQ_SEG_S=0.15`, ear
`ear_e6r.txt`, imitation as E3e (copier babble 1,000, 5 percepts, judge
3).
- **Words:** 1–6 articulatory targets (uniform), each held 150 ms
  (timing CV 0.10), so 150–900 ms long. The same applies to originals,
  babble and the reference listener's babble (200).
- **Local search moves** (search method): nudge a target, insert a
  nudged copy of a neighbour, or delete a target, with equal
  probability.
- Seeds 0–4 as E3c, both methods. No held control: length is the thing
  under test.

**Hypotheses** (method by the E3c rule):
- **H3a:** gen-1 relative identification ≥ 2/3.
- **H3L:** gen-1 copies keep the originals' length ordering: Spearman
  ρ(original length, gen-1 length) ≥ 0.5 (mean over seeds).
  - Also reported: exact-length agreement, and mean length per
    generation (do copies drift shorter or longer?).
- **Gate:** if H3a and H3L both hold, the variable-length naming game is
  drafted for review, not run. If either fails: report and stop.

### E3v results (2026-12-12; `e3c/20261212-115242-var-b1000-p5j3`, 22 min, alongside E6-R2)

| method | gen 0 | gen 1 | gen 2 | gen 3 | gen 4 | gen-1 relative |
|---|---|---|---|---|---|---|
| babble | 0.99 ± 0.01 | 0.82 ± 0.02 | 0.60 ± 0.03 | 0.49 ± 0.04 | 0.43 ± 0.04 | **0.83 ± 0.02** |
| search | 0.98 ± 0.01 | 0.80 ± 0.03 | 0.62 ± 0.04 | 0.50 ± 0.03 | 0.44 ± 0.04 | 0.81 ± 0.03 |

- Method rule: −0.02 ± 0.04 → babble.
- **H3a SUPPORTED** (0.83). **H3L SUPPORTED:** length ρ = 0.98 (per
  seed 0.95–1.00); exact length copied 84% of the time.
- Mean length stays at 3.26–3.34 targets over 4 generations: no drift
  toward shorter or longer words without pressure.
- Variable-length words are *easier* to tell apart than fixed 2-target
  words: gen 0 0.99 vs 0.89, and gen 1 0.82 vs 0.65. Length itself is a
  cue. Caveat: originals were spread uniformly over 1–6 targets, which
  makes length maximally informative here.
- **Gate passed:** E7 (draft) goes to review. Not run.

## E7: Do words find their own length under an effort cost?
**Status:** REGISTERED 2026-12-12, after Ethan's review of the draft. A
smoke run (5 objects, 300 games, small babble) checked the code; only
its exit status and final line were viewed, no scores.

**Framing** (Ethan, 2026-12-12): a progression of environments, each
adding a pressure people live with, rather than a parameter sweep:
1. **Speaking costs effort** (this experiment).
2. **Time pressure:** tasks where a slow message arrives too late.
3. **Memory limits:** long, unstructured new words are hard to remember.
Each stage keeps the previous ones. Word length, and later structure,
should come out of these pressures, not be set.

**Review decisions (Ethan, 2026-12-12):**
- **Reduction through use is dropped.** Forcing words to try shorter
  forms assumes the answer. Nothing in the environment shortens or
  lengthens words except the effort cost acting on choices that agents
  already make.
- **λ set from the agent-free scale below** for now (λ = 0.9 makes
  dropping a target roughly cost-neutral). Grounding the cost in a task
  (time pressure) is the next stage.
- **20 objects** (my choice; Ethan had no preference): same world size
  as E6-R2, and 20 frequency ranks give the length–frequency test more
  points than 10.

**World:** E6-R2 exactly (10 agents, 20,000 games, ear `ear_e6r.txt`,
babble-only imitation, 1,000 babbles × 5 percepts, judge 3), plus:
- **Uneven object frequency:** object of rank r is chosen with
  probability ∝ 1/r (a world property; logged in the deviation log).
- **Words:** 1–6 targets × 150 ms (E3v). Invented words are random
  babble items, so they start at a mix of lengths (mean 3.5).

**Pressures:**
- **Effort:** every place an agent chooses a word adds λ × (number of
  targets) to its objective. That covers the babble pick in imitation
  and the shift away after a misunderstanding. The shift's local-search
  moves (nudge, insert, delete a target) are equally likely, so words
  can grow when that helps against confusion.
- **Confusion** still pushes words apart (shift away, E1-A4/E6).

**Conditions:** λ = 0 (speaking is free) and λ = 0.9 (primary, paired
on seeds 0–4). λ = 0.3 and 3 are run alongside as context, with no
hypotheses.

**Hypotheses** (λ 0.9 vs 0, paired SE over 5 seeds):
- **H7a, the cost bites:** mean word length at λ 0.9 is shorter than at
  λ 0 by > 2 SE. This is a check that the pressure does anything.
  - The draft's "more than one length" test is dropped: random babble
    already has lengths 1–6, so it would pass with no pressure at all.
- **H7b, abbreviation:** Spearman ρ(object frequency, word length),
  computed per agent and averaged, is < 0 at λ 0.9, and lower than at
  λ 0 by > 2 SE. This is the Zipf's-law-of-abbreviation test.
- **H7c, it still works:** test success at λ 0.9 is no more than 10
  points below λ 0 (mean difference − 2 SE > −10 points).
- Reported: length per object and over time, between-object length SD,
  test success (unweighted and frequency-weighted), communicable
  objects, success curves, and the context λ values.
- Not comparable with E6-R2 numbers: frequencies and word lengths both
  differ.

**Machine:** run on the second computer (thanos: Linux, Intel i9, 24
cores), all 20 jobs at once. All conditions run on the same machine, so
paired comparisons are unaffected; numbers can differ in detail from
the Mac because floating-point results differ between CPUs.
- 2026-12-12 20:31: the first launch (20 jobs at once) was stopped
  after 13 minutes, before any job finished, because memory was running
  out on thanos (about 0.8 GB per job and growing). It was relaunched
  unchanged except for 10 jobs at a time (`--procs 10`). No results from
  the stopped launch exist or were looked at.

### E7 results (2026-12-13; `e7/20261213-041549`, thanos, 462 min; unvalidated ear)
20 objects, chance 5%. Means over seeds 0–4. ρ is Spearman ρ(object
frequency, word length) per agent, averaged; negative means common
objects have shorter words.

| λ | mean length (targets) | length SD across objects | ρ(freq, length) | test success | freq-weighted | communicable |
|---|---|---|---|---|---|---|
| 0 | 3.16 | 2.12 | **−0.30** | 53.3% | 68.2% | 4.8 |
| 0.3 (context) | 1.97 | 1.32 | −0.27 | 47.4% | 60.4% | 5.4 |
| 0.9 | 1.17 | 0.40 | +0.15 | 38.9% | 57.5% | 4.0 |
| 3 (context) | 1.00 | 0.00 | undefined | 32.8% | 53.5% | 2.2 |

- **H7a SUPPORTED:** λ 0.9 words are 1.99 ± 0.10 targets shorter.
- **H7b FALSIFIED:** at λ 0.9, ρ = +0.15 (the wrong sign), +0.44 ± 0.09
  above λ 0. There, almost every word has collapsed to one target, so
  there is little length left to vary.
- **H7c FALSIFIED:** λ 0.9 test success is 14.4 ± 2.3 points below λ 0.
- **The agent-free scale misjudged λ.** It predicted λ ≈ 0.9 would make
  dropping a target cost-neutral. In the game, 0.9 drove words to one
  target, and even 0.3 halved their length. One-target words are held
  vowels, which hit the ~9-word ceiling (E1-A4 H1c). At λ 0.9 the ~8
  most frequent objects are understood 63–85% of the time and the rest
  14% or less. **Common objects claimed the few short words that work,
  and rare objects were left without a usable name.**
- **Not predicted (post hoc, needs its own test):** with no effort cost
  (λ 0), common objects already have shorter words. ρ = −0.30, negative
  in all 5 seeds (−0.14 to −0.42). Mean length also falls over the run
  (3.71 → 3.16) without any cost. A candidate mechanism: frequent
  objects are re-imitated more often, and each imitation picks the
  babble word that best matches a memory of many speakers' tokens, which
  may favour short words. Rare objects keep their invented random
  lengths for longer. This is shortening through use, and it came out of
  the existing rules, not one built in for it (the draft's
  reduction-through-use was dropped).
- **Interpretation:** an effort cost, at any level tried, trades away
  vocabulary size for shortness, and nothing here rewards being short
  except the cost itself. A task that makes slow messages fail (the
  planned time pressure) would let the agents find that trade-off
  themselves instead of us setting it with λ.

`SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m
experiments.e7_effort --effort 0 0.9 0.3 3`

**Scale for λ** (agent-free measurement, 2026-12-12, 120 random 1–6-target
words, ear `ear_e6r.txt`; DTW distance to 3 tokens of the word):
- same word, new token: median 41.0, the floor set by sensory noise;
- the word with one target deleted: 41.9 (+0.9 over the floor);
- a different random word: 44.2 (+3.2).
So λ ≈ 0.9 per target makes dropping a target roughly cost-neutral. λ
from 0.3 to 3 spans "speaking is cheap" to "short words win unless
confusable".

## D1: Do today's words already reuse pieces, and are their sounds human vowels? (diagnostic)
**Status:** DONE 2026-12-16. Exploratory diagnostic, no hypotheses, run
before designing agents that remember words as pieces (prompted by EM1:
Ethan found long words hard both to remember and to say).
`d1_pieces.py`; data: E7 and E7u λ 0 runs (100 agents × 20 words), EM1
population (6 × 8).

**1. Reuse of mouth shapes across one agent's words** (nearest target in
another word, vs random words of the same lengths = 1):

| source | distance ratio | distinct-sounds ratio |
|---|---|---|
| E7 | 0.97 | 0.81 |
| E7u | 0.90 | 0.76 |
| EM1 population | 1.01 | 0.97 |

Little or no reuse: words are made mostly of one-off sounds. Pieces
would have to come from the agents; they are not already latent.

**2. Human vowels.** Each target was rendered as a held vowel and F1/F2
measured (LPC at 16 kHz). Targets falling outside every Hillenbrand
vowel's 99% ellipse (men or women):
- random targets 31%;
- E7/E7u agents 30%;
- EM1 population 39%.

The agents' sounds are no more human-vowel-like than random mouth shapes.

**3. As a person would transcribe them** (each target → nearest English
vowel, repeats merged), EM1 population:
- The six agents' versions of one word often transcribe differently.
  - star: 6 different transcriptions (e.g. oh-oo-a-ee, ay-ee-oo,
    ee-er-ih-ee-ee-ee);
  - circle: 6 different;
  - diamond: 6 different.
- Short words agree more:
  - triangle "oh" for 4 of 6;
  - moon "ee" for 4 of 6;
  - square "uh" for 3 of 6;
  - cross "ee-oo" for 3 of 6.
- The agents still understand each other 97.7%, so their ears group
  together sequences that a person's vowel categories split apart.

**Caveats:**
- These are held renders of each target. In a word, each target lasts
  150 ms and may not be reached.
- Nearest-vowel labels flip near category boundaries.
- LPC formants on some synthetic shapes are implausible (F1 > 2 kHz):
  probably nasal or near-closed shapes. These count as "outside".

**Reading** (for the pieces design):
- Ethan's difficulty has a concrete cause. To human vowel categories, a
  long word is not one word but a family of different vowel sequences.
  The page played a random agent's version each time, so there was no
  single target to learn.
- About a third of single mouth shapes aren't English vowels at all,
  which fits "didn't know how to make the noise".
- Agents that store words as sequences of a few learned sound
  categories would have to agree at the level of those categories. That
  is what would make words both shareable piece by piece and learnable
  for a person.

## E8n: Does a learning bottleneck make the language easier to learn?
**Status:** DONE 2026-12-17: no, the reverse (H8n −0.112 ± 0.046): with
this learner a tight bottleneck makes words harder to learn and speeds
change. Registered 2026-12-16, before any non-smoke run.
- The probe's default-off path is bit-identical to the old code. With
  the probe on, the run itself is also identical; only the probe uses
  extra randomness.
- Tiny regression runs only; no results were read.

**Why:** EM1/D1: a person learns from a few examples, and long agent
words were hard to learn and say. In iterated-learning work (Kirby et
al. 2008), learners who see little data before they must speak select
for learnable languages. Our newborns re-copy their words all their
lives (E8f: generations change the language only as much as use does).
With a critical period (re-copying stops at an age; E8f's freeze), a
newborn's word is fixed from only the few tokens it heard by then.

**Design** (`e8_generations.py --learn`; E8f's world):
- k = 2, 6 agents, 5 objects, founding 1,500 games, one replacement
  every 150 games, **4 turnovers** (24 newborns), seeds 0–7, thanos.
- **tight:** turnover-frozen, newborns listen 50 games and stop
  re-copying at age 100, from about 4 heard tokens per word. (Their
  word refreshes at the 1st heard token, so in practice it is copied
  from 1 token.)
- **wide:** turnover-frozen, listen 100 and stop at 600, from about 24
  tokens per word (copied from the 10 latest at the 21st).
- **plastic:** E8f's turnover arm (re-copying lifelong), as reference.
- In every frozen arm, founders stop re-copying at the end of founding.
- **Learnability probe** at T0 and after each turnover: 3 fresh agents
  each hear 3 tokens per word from random current speakers.
  - **learn_hear:** they recognise the current speakers' tokens.
  - **learn_say:** they copy each word from those 3 tokens (babble
    lookup), and the current agents must recognise it.

**Hypotheses** (paired over seeds):
- **H8n:** learn_say gain (T4 − T0), tight − wide > 2 SE. The bottleneck
  makes words easier to pick up and say from 3 examples.
- **H8n-hear:** the same for learn_hear.
- **Reported:**
  - test success and ancestor intelligibility;
  - plastic arm;
  - D2's transcription agreement of the words at each check.

**Reading:**
- **If H8n holds:** a natural, human-like pressure (learning young from
  little data) pushes toward learnable words, without an effort cost.
- **If not:** with this learner, the bottleneck only adds noise.

`python -u -m experiments.e8_generations --k 2 --agents 6 --objects 5
--found 1500 --every 150 --turnovers 4 --seeds 8 --learn 3 --conds
turnover-frozen --quiet 50 --freeze 100 --tag=-e8n-tight` (and `--quiet
100 --freeze 600 --tag=-e8n-wide`; `--conds turnover --tag=-e8n-plastic`).

### E8n results (2026-12-17; `e8/20261217-023027-e8n-tight`, `-030703-e8n-wide`, `-032925-e8n-plastic`; thanos; unvalidated ear)
Means over 8 seeds at T0 → T1 → T2 → T3 → T4:

| arm | test success | founders understand | learn from 3, hear | learn from 3, say |
|---|---|---|---|---|
| tight | 95 → 90 → 86 → 84 → 83% | 95 → 83 → 68 → 57 → 43% | 92 → 84 → 76 → 75 → 73% | 93 → 85 → 78 → 80 → 74% |
| wide | 95 → 94 → 92 → 89 → 92% | 95 → 89 → 80 → 65 → 59% | 92 → 91 → 88 → 85 → 88% | 93 → 92 → 86 → 83 → 85% |
| plastic | 95 → 94 → 95 → 93 → 90% | 95 → 84 → 74 → 67 → 63% | 92 → 91 → 91 → 90 → 86% | 93 → 88 → 91 → 92 → 87% |

- **H8n NOT SUPPORTED, and reversed.** learn_say gain, tight − wide:
  −0.112 ± 0.046.
- **H8n-hear NOT SUPPORTED, reversed:** −0.156 ± 0.048.
- Through the tight bottleneck the language becomes *harder* to learn
  from 3 examples (learn_say −18.8 ± 4.0 points from T0 to T4), less
  shared (test −12.2 ± 3.7), and changes fastest (founders understand
  43% at T4, against 59% wide and 63% plastic).

**Reading** (the registered "if not" case): with this learner, the
bottleneck only adds noise.
- A newborn copies its word from about one token by babble lookup. That
  copy is a random nearby babble word, not a regularised one, so every
  generation adds error, and nothing makes the errors fall toward
  something easier.
- Iterated-learning effects need a learner that generalises, merging
  similar inputs into a simpler shared form. Categorical hearing (E11)
  is such a learner. So E8n's tight arm with pieces agents is the
  natural follow-up.
- Post hoc: the tight arm does give the fastest *change* (founders
  understand 43% after 4 generations). If the goal is a language that
  changes, a short critical period produces it, at a cost to sharedness.

**D1b (control, 2026-12-16; `d1b_stability.py`).** Each word was
transcribed (nearest English vowel per target, repeats merged; 5 renders
with motor jitter). Agreement, 1 − normalised edit distance, mean over
words:

| comparison | agreement |
|---|---|
| same agent, two renders | 0.73 |
| different agents, same object | 0.39 |
| different objects | 0.14 |

- D1's finding is not noise: the agents' versions of a word really do
  transcribe differently.
- Ethan's EM1 recordings, transcribed per 150 ms, agree with the agents
  at 0.24–0.49 per word, about the level at which agents agree with each
  other.
- Triangle: Ethan said "ee" while the agents mostly say "oh". He was
  still understood 57–69% of the time.
- Caveats: LPC on a human voice in a room is rough. Post hoc throughout.

**D2 (existing data, exploratory, 2026-12-16; `d2_existing.py`).** D1b's
transcription agreement applied to saved words.
- **Generations (E8f).** Agreement between agents' versions stays at
  0.33–0.42 at every checkpoint in every arm. Turnover − control at T2:
  +0.03 ± 0.03. Turnover does not make words more consistent for a
  human ear.
- **Frequency (E7 with Zipf frequencies).** More frequent words agree
  more across agents: Spearman ρ(rank, agreement) −0.21 ± 0.06 over 5
  seeds. The 5 most frequent words agree at 0.36, the 5 least at 0.27.
  The uniform-frequency control (E7u) shows no such trend (+0.13 ±
  0.15). This matches human languages, where frequent words are the
  most stable. Post hoc.
- **EH1's words.** Each word's renders transcribe consistently: these
  were medoid words, one agent's version.
  - Ethan's confused pairs agree no more than other pairs (0.17 vs
    0.16).
  - Circle and heart both transcribe as "oh" but were never confused;
    they differ in timing or cues outside vowel quality.
  - So his EH1 listening errors were not about vowel categories. Only
    3 errors; descriptive.

## E16a (pilot): How does an invented spoken language change over generations?
**Status:** REGISTERED 2026-12-17, before running. A quick smoke run (1 seed,
1 turnover, tiny schedule) checked for errors only; numbers not read; deleted. The first launch was stopped during setup (no
output) to add the changed-words fraction to the progress line, so the
early-stop rule can be applied mid-run; re-smoked for errors only.
**Type: NEW as far as searched** (`reports/Sound change contact and writing.md`).
No published sound-change model starts from agent-invented words. Built-in
categorical hearing (E11, K = 8) is a logged assumption here; if E15d
yields a stable emergent inventory, those agents get swapped in for later
stages.

**Design** (`e16_change.py`; seeds 0–3, thanos):
- 6 pieces agents (K = 8), 12 equally frequent objects. Founding 3,000
  games, then the oldest agent is replaced every 300 games by a newborn
  that only listens for 100 games. 10 full turnovers (21,000 games).
- **Logged:** every word change by any agent (old, new, cause: invent or
  copy); every 600 games, each agent's words (category strings) and each
  category's mouth shape.

**Measures** (`e16_analysis.py`):
- **Changed words:** an agent's word for an object counts as changed if it
  is farther (DTW over unit mouth shapes) from every founder's version than
  founders' versions were from each other (median for that object at T0).
  Fraction of agent × object words, at each turnover.
- **Shared drift (regularity across agents):** between consecutive
  snapshots, take each agent present in both; its category drift vector is
  the change in that category's mouth shape. Match categories across agent
  pairs by nearest mouth shape at the interval start. Regularity index =
  mean cosine between drift vectors of matched categories (different
  agents) minus the same for unmatched pairs, over intervals with non-zero
  drift.

**Early-stop rule:** at turnover 5, if changed words < 5% in every seed,
stop. The language is too static; the next step is a known driver of change
(verification: Kirby & Sonderegger 2015).

**Hypotheses:**
- **H16-change:** changed words at T10 ≥ 20% (mean over seeds).
- **H16-reg:** regularity index > 0 by > 2 SE over seeds. When a sound moves,
  other agents' versions of it move the same way, so change is shared, not
  private.
- **Reported:** understanding over turnovers; word changes by cause.

### E16a results (2026-12-17; `e16/20261217-173422-e16a`, thanos, 17–19 min per seed)
- **Early-stop rule:** at T5, changed words were 14%, 22%, 26% and 10%, so
  the run continued.
- **H16-change supported:** changed words at T10 were 0.21 (per seed 0.22,
  0.26, 0.24, 0.12).
  - Understanding stayed at 73–89%.
  - Word changes by cause: copy 1,757–2,249 per seed, invent 90–105.
- **H16-reg supported as registered:** regularity index +0.266 ± 0.014
  (per seed +0.27, +0.25, +0.24, +0.30).
- **Post hoc control, which reverses the reading** (`e16_crosspop.py`): the
  same index computed between agents of *different* populations, who never
  interacted, is +0.223 ± 0.009 (six population pairs, all +0.19 to +0.25).
  - So most of the "shared drift" comes from geometry of the sound space:
    nearby categories move the same way wherever they are. It does not come
    from agents hearing each other.
  - The communication-specific part (within − cross, paired by seed) is
    about +0.04 (per seed +0.05, +0.03, +0.03, +0.06): small but consistent.
- **The registration was flawed:** it lacked this control. The headline
  "change is shared across agents" is not supported in substance. Only a
  small communication effect remains.

## E15d: Does an emergent inventory stabilise? (last check on this question)
**Status:** REGISTERED 2026-12-17, before running. Smoke run (tupper arm, 2
agents, 40 games) checked for errors only; numbers not read.
**Type: verification** (Tupper 2014; de Boer 2000). **Agreed rule:** if no arm
holds an inventory, the emergent-inventory question is closed. Built-in
categorical hearing (E11) is then the logged assumption for later work.

**Design:** `e15c_game.py --arms ...`; E15c's game and measures, 12,000
games, seeds 0–3, thanos.
- **success (σ 0.7):** E15c's best arm, run 3× longer.
- **tupper (σ 0.7) and tupper (σ 1.0):** a listener learns from a heard
  sound only when the word was understood, the heard string has the same
  length as the listener's own word for that object, and the sound was
  heard as the same category the listener uses at that position. This is
  Tupper's discarding of tokens misclassified at the sound level.

**Early-stop rule:** at game 6,000, if every arm has fewer than 2 sounds used
in every seed, stop.

**Hypotheses** (per arm, 4 seeds):
- **H15d-stable:** sounds used at 12,000 ≥ 3 and ≥ 0.8 × sounds used at
  6,000, in every seed. The inventory has plateaued.
- **H15d-com:** test success, mean − 2 SE > 0.5.
- **The question counts as answered "yes"** only if some arm passes both.

### E15d results (2026-12-17; `e15c/20261217-172032-e15d`, thanos)
Final at game 12,000, 4 seeds.

| arm | sounds used at 6k → 12k | stable | test success | clusters | share |
|---|---|---|---|---|---|
| success σ 0.7 | 6.4 → 3.9 | no | 63.4% ± 8.1 | 8.6 | 0.27 |
| tupper σ 0.7 | 20.0 → 18.9 | **yes** | **74.9% ± 3.2** | **63.5** | **0.82** |
| tupper σ 1.0 | 9.3 → 3.3 | no | 63.1% ± 7.0 | 4.4 | 0.26 |

- **As registered, tupper (σ 0.7) passes both H15d-stable and H15d-com**, so
  the agreed rule reads "yes".
- **In substance it is not an emergent shared inventory.**
  - Its prototypes barely clustered: 63.5 of 64 clusters remain.
  - They are barely shared: share 0.82, where 1 means unchanged.
  - What stayed stable is a large, uncategorised, mostly private repertoire.
    About 19 sounds are in use, and they communicate 75% of the time.
- **The registration was flawed:** its "stable" test didn't require
  clustering or sharing.
- The arms that did cluster and share (success σ 0.7, tupper σ 1.0) kept
  shrinking.
- **Honest reading:** in our system, no arm produced a stable, shared,
  discrete inventory. Sounds either stay scattered and private, or cluster,
  get shared, and keep merging. The question is closed as agreed. Built-in
  categorical hearing (E11) is the logged assumption for later work, now
  justified by E13–E15d rather than assumed beforehand.

## E15c: Can communication hold a sound inventory that hearing-shapes-speaking would merge?
**Status:** REGISTERED 2026-12-17, before running. Smoke runs (2 agents, 40
games, success and pieces arms) checked for errors only; numbers not read.

**Type: verification.** Shared vowel inventories held by communication are
established (de Boer 2000; Tupper 2014 for discarding misheard tokens). New
here is only the setting: an articulatory synthesizer and words of several
sounds. Run as the foundation for later goals (sound change, contact), not
as a new finding.

**Why:** in E15b, when hearing reshaped speaking, sounds became shared but
merged to about one. In exemplar models, contrast survives through
communication. Tupper (2014): listeners discard misheard tokens from sound
learning. de Boer (2000): agents adjust after failed games.

**Design** (`e15c_game.py`):
- E13's naming game: 6 agents, 8 equally frequent objects, 4,000 games.
  Seeds 0–3, thanos.
- Agents: words remembered as strings of sound labels, edit-distance
  recognition and medoid copy (E11's machinery), with E15b's sound learning.
  K = 64 prototypes start at random babble pieces, with neighbourhood pull
  σ = scale · d_nn. Mouth shapes follow sounds.
- **Arms:**
  - **all (σ 1.0):** prototypes learn from every stored word (E15b's rule in
    the game);
  - **success (σ 1.0) and success (σ 0.7):** prototypes learn only from
    words the listener understood. Misheard words are still stored in word
    memory but don't shape sounds;
  - **pieces:** E11 agents (K = 8 built in), as the reference.
- **Measures** every 500 games: recent success; clusters (merge < 0.5
  d_nn); sounds used in words (distinct clusters); share (as E15b).
- **At the end:** test success (E13's test); D1b agreement (post hoc
  comparison only).

**Early-stop rule:** at game 2,000, if both success arms have fewer than 2
clusters in every seed, stop. Merger wins even with communication.

**Hypotheses** (final, paired over seeds):
- **H15c-inv:** sounds used, success (σ 1.0) − all > 2 SE, and success's
  mean is ≥ 3. Communication holds an inventory.
- **H15c-share:** share in the success (σ 1.0) arm, mean + 2 SE < 0.6.
  Agents' sounds converge.
- **H15c-com:** test success in the success (σ 1.0) arm, mean − 2 SE > 0.5
  (chance 12.5%).
- **Reported:** the σ 0.7 arm; pieces on every measure; success − pieces
  test success.

**Reading:**
- **All three hold:** a shared sound inventory emerges, with no built-in
  categories and no fixed count, from hearing that reshapes speaking plus
  the need to be understood. This is goal 1's critical-path result.
- **H15c-inv fails:** merger beats this contrast force. Try de
  Boer-style repulsion once, then accept categorical hearing as a logged
  assumption.

Remaining built-in assumptions: known 150 ms piece boundaries; the
ear-to-mouth lookup via the agent's own babble; listeners know whether they
understood.

### E15c results (2026-12-17; `e15c/20261217-161523-e15c`, thanos, 10–16 min per run)
Type: verification (de Boer 2000; Tupper 2014). Final values at game 4,000,
4 seeds; analysis `e15c_analysis.py`.

| arm | test success | sounds used | clusters | share | agreement |
|---|---|---|---|---|---|
| all (σ 1.0) | 33.9% | 1.4 | 2.1 | 0.25 | 0.72* |
| success (σ 1.0) | 26.6% | 1.6 | 3.7 | 0.28 | 0.54* |
| success (σ 0.7) | **70.3% ± 3.2** | **10.1** | 20.2 | **0.46** | 0.41 |
| pieces (K 8 built in) | 97.5% | 7.1 | 8 | 1.25 | 0.57 |

\*Collapsed arms agree trivially: their words are nearly one repeated sound.
Chance is 12.5%.

- **H15c-inv not supported:** sounds used, success (σ 1.0) − all: +0.25 ±
  0.11; the success arm's mean is 1.6 (below 3). At σ 1.0, learning only
  from understood words does not stop the merger.
- **H15c-share supported:** share 0.275 ± 0.008. That is convergence, but
  onto one or two sounds.
- **H15c-com not supported:** test success 26.6% ± 4.4.
- **Reported arm (not a registered test): success at σ 0.7.**
  - It holds the most: 10 sounds in use, 70% understood (+36.4 ± 0.6
    points over all) and share 0.46.
  - **But the inventory is still shrinking at game 4,000:** sounds used per
    seed went from about 22 at game 1,000 to 7–12, and clusters from 64 to
    about 20. Slower merger, not yet a stable inventory.
  - It trails built-in categories by 27.2 ± 3.3 points of understanding.
- **Reading:**
  - Communication slows the merger (narrower pull) but has not been shown to
    stop it within 4,000 games.
  - This matches Tupper (2014): competition without explicit discarding of
    misclassified tokens merges slowly.
  - What it would take to call it a stable inventory: a longer run that
    plateaus, or a contrast mechanism closer to de Boer's (merge or remove
    sounds after failures) or Tupper's (discard tokens misclassified at the
    sound level).

## E15a: Do shared sound categories emerge when hearing reshapes speaking?
**Status:** REGISTERED 2026-12-17, before running. One smoke run (2 agents,
40 exchanges) checked for errors and speed only.

**Why:** the literature review (`reports/Emergent language prior work.md`)
found that every model where shared categories emerge without being built in
lets what an agent hears reshape what it can produce; the strongest case is
Oudeyer (2005). Our agents speak from a frozen babble list (E13's habit could
not fix that). E11 built categories in (K = 8, k-means start, nearest-only
update). E15a removes those choices: many prototypes, random start, and a
neighbourhood update. Whether few shared clusters emerge is then the result.
E11a was stopped unfinished after 7.5 h (no-shift runs are far slower than
estimated; a 1,000-game probe showed 9–16% understood, chance 5%); not
analysed.

**Design** (`e15_babble_hearing.py`): babble-and-listen, no naming game.
- 6 agents; each starts with K = 64 sound prototypes at random pieces of its
  own single-target babble. A prototype's mouth shape is the babble target
  whose sound is nearest it (as in E11), so moving a prototype changes what
  the agent says.
- Each exchange: a random speaker says a random word of 1–6 pieces from its
  prototypes; one random listener hears it (real audio, E6 ear), cuts it into
  150 ms pieces (known timing, as E11) and updates.
- **Arms** (seeds 0–3, thanos, 20,000 exchanges):
  - neigh-S: all prototypes move toward each heard piece by
    0.05 · exp(−d²/2σ²), σ = 0.05 D (D: median distance between babble
    pieces);
  - neigh-L: the same with σ = 0.15 D;
  - winner: only the nearest prototype moves (E11's rule);
  - deaf: no updates (control).
- **Measures** every 2,000 exchanges:
  - clusters: groups of an agent's prototypes after merging any closer than
    0.05 D (starts at 64);
  - mouth shapes in use;
  - share: mean distance from each prototype to the nearest prototype of
    another agent, relative to exchange 0.

**Early-stop rule:** at exchange 10,000, if no arm is below 48 clusters,
stop. The mechanism is inactive at these settings, so the next step is to
re-think the settings, not to run longer.

**Hypotheses** (final, paired over seeds, each neigh arm vs deaf):
- **H15a-disc:** clusters, neigh − deaf < −2 SE, and neigh mean ≤ 16
  (a few categories from 64).
- **H15a-share:** share, neigh − deaf < −2 SE (agents' sounds converge).
- **Reported:** the winner arm; mouth shapes.

**Reading:** if both hold for either σ, shared categories emerge in our audio
system when hearing reshapes speaking. Next: put these agents into the naming
game and check E11's benefits, and the number of categories, without fixing
K. If neither holds, the mechanism doesn't work through our ear and synth at
these settings. Then either re-think the settings once or accept
categorical hearing as a logged assumption.
Remaining built-in assumptions: known 150 ms piece boundaries; the
ear-to-mouth lookup via the agent's own babble.

### E15a stopped; E15b registered (2026-12-17)
- **E15a was stopped at exchange 2,000**, ahead of its exchange-10,000 stop
  rule, because of a settings fault (mine). The widths were set relative to
  the overall spread of sounds (σ = 0.05 D and 0.15 D). In this
  high-dimensional space that is far below the distance from a heard piece
  to its nearest prototype, so the neighbourhood arms never moved
  (share exactly 1.00, the same as deaf). Winner moved (share 0.80). Not a
  result about the mechanism.
- **E15b** (`--nn-scale`) sets widths relative to d_nn, the median distance
  from a babble piece to the agent's nearest prototype (about 4.5, against
  D ≈ 9.2). The cluster merge threshold is 0.5 d_nn.
- **Disclosure:** one smoke run with the new setting was seen (seed 99, 2
  agents, σ = d_nn): clusters 64 → 10.5 at exchange 150 and 3.5 at 300;
  share 0.32. Because collapse to very few sounds looked likely, narrower
  widths were added before running. Also 6,000 exchanges with reports every
  500, since change is fast.
- **Arms** (seeds 0–3, thanos): neigh σ = 0.25, 0.5 and 1.0 d_nn; winner;
  deaf.
- **Hypotheses** (final, paired over seeds, vs deaf):
  - **H15b-disc:** for at least one width, clusters < deaf by > 2 SE and
    the mean lies between 3 and 16. That is a small inventory, not a
    collapse to one or two sounds.
  - **H15b-share:** share, neigh − deaf < −2 SE at that width.
  - **H15b-width:** mean clusters rise as the width narrows (0.25 > 0.5 >
    1.0), as Oudeyer found.
- **Early-stop rule:** at exchange 3,000, if every neigh arm has fewer than
  2 clusters, or none is below 48, stop.

### E15b results (2026-12-17; `e15/20261217-155250-e15b`, thanos)
Final values at exchange 6,000, 4 seeds per arm, paired against deaf.

| arm | clusters (of 64) | share | mouth shapes |
|---|---|---|---|
| deaf | 64 | 1.00 | 64 |
| winner | 64 | 0.70 | 63.8 |
| neigh σ 0.25 d_nn | 64 | 1.00 | 64 |
| neigh σ 0.5 d_nn | 63.6 | 0.89 | 64 |
| neigh σ 1.0 d_nn | 1.4 (2.0, 1.3, 1.3, 1.0) | 0.22 | 1.4 |

- **H15b-disc not supported.** No width ends with 3–16 clusters.
  - σ 1.0 passes through about 4 clusters (exchange 1,000), then merges to
    1–2 sounds.
  - Narrower widths barely move.
- **H15b-share:** at σ 1.0, share − deaf is −0.778 ± 0.010: agents' sounds
  converge strongly. It was registered "at that width" (the one meeting
  H15b-disc), and no width met it, so the condition is unmet. The
  convergence is real, but it converges on almost one sound.
- **H15b-width:** the order holds (64 > 63.6 > 1.4), but only as inert
  vs. collapsed. There is no graded inventory as in Oudeyer (2005).
- **Reading:**
  - When hearing reshapes speaking, sounds do become discrete and shared
    across agents in our audio system.
  - With attraction alone there is no stable inventory: everything merges.
    That is the exemplar-model "merger" prediction (Wedel 2006; Tupper
    2014).
  - What keeps contrast in those models is communication: de Boer's agents
    adjust after failed games, and Tupper's discard misheard tokens.
  - Next: the same agents in the naming game.

### E14 pilot results (2026-12-17; `e7/…-e14-default`, `…-e14-quiet`, Mac, 93 min)
- **Early-stop rule:** at game 2,500 the default arm's mean ρ was −0.20
  (below −0.10), so the run continued.
- ρ(freq, length) per seed (0–3):
  - default: −0.49, +0.33, −0.23, +0.08;
  - quiet: −0.24, +0.06, −0.68, +0.11.
- **H14-rep not supported:** default ρ −0.079 ± 0.179. The small world
  (8 objects) does not reproduce E7's brevity reliably, so the control
  can't speak to its cause.
- **H14 not supported:** quiet − default −0.108 ± 0.157.
- **Post hoc:** test success, quiet − default +8.2 ± 4.7 points (92.0% vs
  83.8%; under 2 SE). Mean length 2.82 vs 2.98.
- **Reading:** inconclusive about the cause. It also weakens E7's
  brevity claim (ρ −0.30 with 20 objects): with 8 objects it is within
  noise. Re-test only at E7's own scale (20 objects) if the claim matters.

## E14 (pilot): Does speaker noise cause E7's brevity?
**Status:** REGISTERED 2026-12-17, before running.
- `e7_effort.py` gains `--quiet-speaker` and `--report` (both off by
  default; when off the code path is unchanged; no regression run, since
  the change only adds options).

**Why:** E7 found, without any effort cost (λ 0), that frequent objects
get shorter words (ρ(freq, length) −0.30, negative in all 5 seeds).
Neural emergent languages are anti-efficient by default (Chaabouni et al.
2019), and Ueda & Washio (2021) found that speaker-side noise produces the
law of abbreviation. If our brevity comes from speaker noise, it is a known
mechanism; if not, it may be new (literature review, 2026-12-17).

**Design:** E7 at λ 0 with uneven frequencies (p ∝ 1/rank), 10 agents,
8 objects, 5,000 games, seeds 0–3, Mac.
- **default:** E7 as is.
- **quiet speaker:** no timing variation and no articulation jitter when
  speaking (TIMING_CV 0, JITTER 0). Channel noise (SNR 5 dB) unchanged.
- Progress every 500 games: recent success, mean length, ρ(freq, length).

**Early-stop rule (registered):** at game 2,500, if the default arm's mean
ρ is above −0.10, stop. The small world doesn't reproduce E7's brevity, so
the control can't speak to it.

**Hypotheses** (final, paired over seeds):
- **H14-rep:** default ρ < 0 by > 2 SE (the small world reproduces E7).
- **H14:** ρ(quiet) − ρ(default) > 2 SE. Removing speaker noise weakens
  brevity, so speaker noise is (part of) the cause.
- **Reported:** mean length and test success per arm.

**Reading:** H14-rep and H14 → E7's brevity is the known speaker-noise
mechanism. H14-rep without H14 → another mechanism (candidate:
re-imitation from many speakers' tokens favours short words), and E7's
brevity stays a candidate new result.

## E13 (pilot): Do shared sound categories emerge without being built in?
**Status:** REGISTERED 2026-12-17 as a pilot (3 seeds, 3,000 games), at
Ethan's request, to see whether anything happens at all.
- An unfinished smoke run was stopped; no numbers were read.

**Why:** Ethan's objection to E11/E12 is that categorical hearing is
built in: if categories are beneficial, shouldn't they arise without
being given? In exemplar models (Pierrehumbert 2001; Wedel 2006),
categories emerge from whole-token memory when production leans toward
the speaker's own typical forms (entrenchment). Today's agents copy a
single nearest babble word, and D1 found no shared sounds across words.

**Design** (`e13_entrench.py`):
- The naming game in the EM1 population's setting: 6 agents, 8 equally
  frequent objects, 3,000 games, 1–6 targets × 150 ms. Seeds 0–2, Mac,
  one thread per run.
- **whole:** today's E7 agents (λ 0).
- **entrench:** the same agents, plus one habit. Whenever an agent
  settles on a word (re-copy after storing, or after a
  misunderstanding), each of its mouth-shape targets moves 30% toward
  the mean of the targets in its *other* words that lie within 0.25
  (unit articulatory space).
- **pieces:** E11's agents (K = 8 built-in categories), as the
  reference.

**Measures:**
- test success;
- D1 reuse: distinct-sounds ratio and nearest-other-word distance ratio,
  vs random words of the same lengths (= 1);
- D1b transcription agreement between agents' versions of each word.

**Hypotheses** (pilot; 3 seeds, so power is low):
- **H13:** distinct-sounds ratio, entrench − whole < −2 SE. Sounds come
  to be shared across words.
- **H13-agree:** agreement, entrench − whole > 2 SE.
- **H13-com:** test success, entrench − whole, no worse than 5 points
  (mean − 2 SE > −0.05).
- **Reported:** the pieces arm on every measure, as the
  built-in-categories reference.

**Reading:**
- **If H13 holds:** sound categories can emerge from a small,
  human-like production habit. Then test whether they bring E11's
  benefits (copy structure, agreement).
- **If not:** at this scale and with this habit, categories don't arise
  on their own. Either the habit is too weak or too short-lived, or
  something like categorical hearing must be assumed (defensible:
  non-human animals hear speech categorically).

### E13 pilot results (2026-12-17; `e13/20261217-113609-pilot`, Mac, 56 min)
3 seeds, 3,000 games. Disclosures:
- Progress reports (every 500 games) were added and watched while the
  run went, at Ethan's request, so he could stop it early. The run was
  not changed or stopped on the basis of them.
- The first launch was stopped during babble (no numbers). Its orphaned
  workers ran about 8 minutes alongside this run (slower, no effect on
  results).

| arm | test success | distinct-sounds ratio | distance ratio | agreement |
|---|---|---|---|---|
| whole (today) | 96.3% | 0.96 | 1.03 | 0.38 |
| entrench | 85.3% | 0.88 | 0.94 | 0.35 |
| pieces (built-in K 8) | 96.2% | 0.23 | 0.06 | 0.62 |

(Random words of the same lengths score 1.00 on both reuse ratios.)

- **H13 supported, but small:** distinct-sounds ratio, entrench −
  whole: −0.084 ± 0.015. That is a tenth of the way to built-in
  categories.
- **H13-agree not supported:** −0.023 ± 0.040. Agents don't share the
  sounds they reuse.
- **H13-com not supported:** −0.110 ± 0.065. The habit costs about 11
  points of understanding; per seed −0.6, −12.0 and −21.8 points.
- **Trajectory (watched live):** reuse was largest at game 500
  (distinct 0.74 vs 0.86) and shrank as the agents re-copied words.
- **Post hoc: real clumps or shrinkage?** Not shrinkage. The overall
  spread of each agent's mouth shapes is unchanged (entrench 0.287,
  whole 0.280, uniform random 0.288; pieces 0.22).
- **Post hoc:** words in the entrench arm are shorter in two seeds
  (2.4, 2.3, 2.9 targets vs 3.0). The reuse baselines use the same
  lengths, so this doesn't produce the reuse effect.

**Reading:** a production-only habit gives weak, private sound reuse
that fades as words are re-copied, and it makes words more confusable.
Categories don't emerge from it at this scale. Untested: the habit in
memory as well as production (the full exemplar loop, where clumping
is predicted to compound).

## E12 (ON HOLD, not run): Does word structure emerge when meanings share features, with agents that hear in pieces?
**Status:** ON HOLD 2026-12-17 after discussion with Ethan, before any run.
- **Ethan's objections:**
  - The analogy rule forces one kind of structure (gluing parts in a
    fixed order). The form of combining should be learned, not given.
  - Categorical hearing is itself built in. Does it, or something
    that gives its benefits, arise without being given?
- **Plan:** first test whether categories emerge from whole-recording
  agents with a production habit that leans toward the average of
  remembered tokens (exemplar entrenchment). Structure would then come
  from a general features-to-word learner, not a composition rule.
- The code below exists behind a flag (default checked bit-identical).
  The design is kept for the record.
- The default path of `e9_features.py` is checked bit-identical to the
  old code on a quick run.
- One quick smoke run with pieces agents was checked for errors only.

**Why:** E9 asked whether words for colour × shape objects come to share
parts ("red-" + "-square"), and found nothing, with either analogy or
random invention. Two things stood in the way:
- Copying erased structure (E9s: one copy keeps 25%).
- Newborns had heard every object before they spoke, so analogy was
  almost never used after founding.

Pieces agents keep 75% through a copy (E11), and their words are
strings, so a shared part is exact. This test also adds a world where
newborns must speak before they have heard everything, the
"bottleneck" of iterated learning (Kirby et al. 2008), here with
structured meanings, which E8n/E11n lacked.

**Design** (`e9_features.py --pieces 8`; E9's world and schedule):
- 16 objects (4 colours × 4 shapes), equally frequent; 6 agents;
  founding 4,800 games; one replacement every 240 games; 4 turnovers.
- Pieces agents K = 8 (E11); words of 1–6 pieces × 150 ms.
- **Naming an unheard object:**
  - **random:** a random string.
  - **analogy:** E9's rule on strings. For each feature with known
    related objects, take the longest run of categories two related
    words share exactly (else a whole related word). Join the parts in
    the agent's own order; with one feature, add one random category.
- **Arms**, seeds 0–9, thanos:
  - **A:** analogy, turnover, newborns listen 160 games (E9);
  - **B:** random, turnover, listen 160;
  - **C:** analogy, no turnover (control);
  - **D:** analogy, turnover, newborns listen only 40 games. They hear
    about 8 tokens before speaking, so they must name objects they
    haven't heard.
- **Measures** at founding (T0) and after each turnover:
  - TopSim as in E9: Spearman of meaning distance against word distance
    over mouth-shape targets;
  - TopSim over category strings (normalised edit distance);
  - test success, founders' understanding, analogy count, word length.

**Hypotheses** (final check, paired over seeds):
- **H12 (main):** TopSim, A − B > 2 SE. Analogy with pieces agents
  gives structured words.
- **H12-str:** the same with string TopSim.
- **H12-gen:** in analogy runs, (final − T0) TopSim, A − C > 2 SE.
  Generations build structure beyond founding.
- **H12-tight:** TopSim, D − A > 2 SE. Forcing newborns to name unheard
  objects strengthens structure.
- **Reported:** TopSim at T0 (structure created at founding);
  comparison with E9 (analogy, every 240: +0.005).

**Reading:**
- **If H12 holds:** with structure-preserving copying, a simple analogy
  rule produces a language whose words have parts.
- **If H12-tight also holds:** the bottleneck builds it up across
  generations, as iterated learning predicts.
- **If H12 fails:** analogy is still too rarely used, or its parts
  don't survive use. The analogy count will tell which.

`SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m
experiments.e9_features --pieces 8 --seeds 10 --invent analogy|random
[--conds turnover control] [--quiet 40] --tag=-e12-...`

## E11: Words as pieces: agents that hear in categories
**Status:** DONE 2026-12-17: all three tests supported (K = 8: copy keeps
0.75; agreement +0.26; success +32 points); K = 4/16 similar.
Registered 2026-12-16 (overnight).
- Ethan asked for runs to be queued overnight, so I registered it with
  my defaults for the three open questions below:
  - yes, build categorical hearing in;
  - fixed K, with 4, 8 and 16 compared;
  - known 150 ms boundaries.
- These defaults are mine, not Ethan's choices. His answers may change
  a follow-up.
- **Smoke leak:** one smoke run (seed 300, 150 games) printed its test
  success. At 150 games it says nothing about the result; disclosed
  anyway.
- Code: `lib/pieces.py`, `e11_pieces.py`.
**Why:**
- D1/D1b: to human vowel categories, agents' versions of a long word are
  different sequences. Ethan could not hold or say them.
- E9/E9s/E9c: word structure does not survive copying, because copies
  are whole recordings matched by ear.
- People hear speech in a small learned set of sound categories and
  remember words as sequences of them (categorical perception: Kuhl
  1991; shared vowel systems self-organise in populations: de Boer 2000,
  Oudeyer 2005; combinatorial structure emerges under transmission:
  Zuidema & de Boer 2009, Verhoef et al. 2014).

**The agent** (a new class behind a flag; the default agent is
unchanged):
- **Sound categories:** K prototypes in the ear's feature space, one per
  150 ms piece.
  - They start from k-means on the agent's own babble.
  - Every piece it hears moves the nearest prototype a little toward it
    (online competitive learning, rate 0.05). Prototypes can be shared
    across agents only through hearing.
- **Mouth shape per category:** the babble mouth shape whose self-heard
  sound is nearest the prototype (babble lookup, per piece), updated as
  the prototypes move.
- **Hearing a word:** cut into 150 ms pieces, each labelled with its
  nearest category, giving a string such as 3-7-7-2.
  - This uses the known timing, a deviation to be logged. People
    segment from acoustic landmarks; our words have fixed-length targets.
- **Memory:** the last 40 strings per object (strings, not recordings).
- **Recognising:** as now (K-nearest), with edit distance between strings
  in place of DTW.
- **Speaking:** say the word's string, one category's mouth shape per
  piece.
- **Copying** (every 10th store): the word becomes the string closest to
  the last 10 heard (the medoid).
- **Inventing:** a random string of 1–6 categories. Self-monitoring
  redraws stay.
- **Change from the old agent:** the shift away after a misunderstanding
  is replaced by plain re-copying.

**Runs:**
- E7u's setting (10 agents, 20 equally frequent objects, 20,000 games,
  λ 0), seeds 0–9.
  - K = 8 primary (Mac);
  - K = 4 and 16 reported (thanos, after E10).
- Control: the existing E7u whole-recording agents, seeds 0–4. Pieces
  seeds 0–4 are compared with them by seed index; they share no random
  streams, so the comparison is paired by index only.
- Copy test (parts mode): E9s's word sets, seeds 0–4, both conditions,
  3 generations.
  - Each generation, one fresh pieces learner (K categories, own babble)
    is copied for each set.
  - It hears 10 renders of every word in the set, and its categories
  learn from all of them in random order. It then copies each word as
  the medoid of its 10 strings.
- Agreement (H11-agree) is computed after the runs with D1b's
  transcriber, on the saved words: mean pairwise agreement between
  agents' versions of each object's word.

**Proposed hypotheses** (paired over seeds where possible):
- **H11-com:** test success is no worse than whole-recording agents by
  more than 5 points.
- **H11-agree:** D1b's agreement between agents' versions of a word,
  pieces − whole > 2 SE.
- **H11-parts** (E9s's test, the E9c bar): one copy by a fresh pieces
  agent keeps ≥ half the source's structure (articulatory TopSim, and in
  sound), with no invented structure in holistic sets.
- **Reported:**
  - categories in use;
  - mouth shapes inside human vowel ellipses (vs random 31% outside);
  - word lengths;
  - D1 reuse (by construction here).
- **Human check after:** an EH1-style session with a pieces population.
  Does Ethan learn the words faster than EH1's 4 training rounds? Can he
  say them (EM1)?

**Open questions for Ethan** (defaults above):
1. Is categorical hearing an ability we're happy to give the agents?
   It's a big human-like step, but it is built in, not emergent; only
   the categories themselves emerge.
2. Should K be fixed, or should agents be able to add and drop
   categories?
3. Segmenting by known timing (simple), or making them find the piece
   boundaries (harder, more human)?


### E11 results, K = 8 and the copy test (2026-12-17; `e11/20261217-000145-e11-K8`, `e11/20261216-234125-e11-parts`, Mac; unvalidated ear)
Naming game, E7u's setting:

| agents | test success | communicable objects | word length | agreement between agents' versions |
|---|---|---|---|---|
| pieces, K = 4 (10 seeds, thanos) | 89.0% | 16.9 / 20 | 3.5 | 0.68 |
| pieces, K = 8 (10 seeds) | 90.1% | 18.2 / 20 | 3.4 | 0.60 |
| pieces, K = 16 (10 seeds, thanos) | 86.1% | 15.8 / 20 | 3.3 | 0.54 |
| whole recordings, E7u (5 seeds) | 57.7% | 6.6 / 20 | 2.5 | 0.34 |

For scale: two renders of the same agent's word agree at 0.73 (D1b).

Copy test (E9s word sets; source structured TopSim +0.795, holistic +0.089):

| copier | copy 1 | copy 2 | copy 3 | kept at copy 1 | kept at copy 3 | control |
|---|---|---|---|---|---|---|
| babble (E9s) | +0.201 | +0.146 | +0.110 | 0.25 | 0.14 | n/a |
| best of E9c (reuse40) | +0.248 | +0.172 | +0.091 | 0.31 | 0.11 | passed |
| pieces K = 4 | +0.484 | +0.433 | +0.423 | 0.61 | 0.53 | passed |
| **pieces K = 8** | **+0.600** | +0.523 | +0.500 | **0.75** | 0.63 | passed |
| pieces K = 16 | +0.630 | +0.537 | +0.470 | 0.79 | 0.59 | passed |

Registered tests (K = 8), all SUPPORTED:
- **H11-com:** pieces − whole test success **+32.4 ± 2.9 points.**
  Registered as non-inferiority: it is far better, not merely no worse.
- **H11-agree:** transcription agreement pieces − whole **+0.264 ±
  0.043.**
  - Disclosure: the first analysis run seeded renders with Python's
    salted `hash()`, so the numbers moved by about 0.01 between runs
    (+0.263, then +0.275).
  - The seed is now stable (`sum(ord)`), and the values here are from
    that run.
  - Verdicts were the same in all three runs.
  - D2's numbers used the same salted seeding; expect ±0.01 on
    re-running.
- **H11-parts:** copy 1 keeps 0.75 of the structure (bar 0.5), and the
  holistic control passed: no invented structure.

Reported:
- categories used 7.6 of 8;
- 72% of category mouth shapes lie inside a human vowel ellipse
  (random 69%, so no more human than random shapes).
- K = 4 and 16 naming games (`e11/20261217-002422-e11-K4-16`, thanos):
  - success 89.0% and 86.1%;
  - agreement 0.68 and 0.54.
- Fewer categories give more agreement: coarser pieces are easier to
  share.
- Copying keeps more structure with more categories (0.61, 0.75, 0.79).
- K = 8 is the best balance on communication.

**Reading:**
- Hearing in learned categories fixes the three problems the last week
  found, at once:
  - words stay structured through copying (0.75 vs 0.25);
  - agents' versions of a word agree to a human transcriber (0.59 vs
    0.33);
  - the population communicates far better (90% vs 58%, 18 of 20
    objects).
- The last of these was not predicted. Whole-recording agents probably
  drift apart per pair, while categories snap everyone's versions onto
  shared pieces.
- The categories are not more human-vowel-like than random mouth
  shapes. Shared pieces don't by themselves make human sounds. That
  needs another pressure, or human-like hearing priors.

**Caveats:**
- The control is the existing E7u run, paired by seed index only (5
  seeds). The two agents differ in more than categorical hearing:
  - single-target babble for the ear's metric;
  - no shift away after a misunderstanding;
  - known piece boundaries.
- The categories, the boundaries and string memory are built in (logged
  in VISION). Only *which* categories, and the words, emerge.
- Next checks:
  - a human session with these words (EH1/EM1 style);
  - an ablation to find which difference carries the communication gain;
  - whether the categories' structure survives generations.

**E11a (ablation; REGISTERED 2026-12-17 01:30, before running).**
- **Question:** is E11's communication gain (+32 points) from
  categorical hearing, or from dropping the shift away after a
  misunderstanding?
- **Run:** whole-recording agents (E7u exactly: λ 0, uniform, 20
  objects, 20,000 games, seeds 0–4, same random streams) with
  `--no-shift`: after a misunderstanding they plainly re-copy (babble
  lookup) instead of shifting away. Mac.
- The flag's default path is bit-identical to the old code (tiny
  regression run).
- **H11a:** test success, pieces K = 8 − whole-no-shift > 2 SE (paired
  by seed index). If supported, categories carry the gain beyond the
  dropped shift.
- **Reported:**
  - whole-no-shift − E7u (same seeds and streams): what the shift itself
    does;
  - transcription agreement (D1b).

**E11g (generations; REGISTERED 2026-12-17 ~02:00, before running).**
- **Smoke:** a tiny smoke run printed its numbers (3 agents, 2 objects;
  uninformative).
- **Question:** does a pieces language survive turnover, and does it
  stay more consistent to a human ear than a whole-recording language
  under the same turnover?
- **Run** (`e8_generations.py --pieces 8`; the default path is
  bit-identical to the old code):
  - E8's world: 6 agents, 5 objects, founding 1,500 games, one
    replacement every 150, **4 turnovers**, newborns listen 100 games;
  - words of 1–6 pieces × 150 ms; seeds 0–7; thanos;
  - arms: pieces (K = 8) turnover and control; whole-recording agents
    (variable length, `--k 0`) turnover and control.
- **Hypotheses** (paired over seeds):
  - **H11g-a:** the pieces language survives. Turnover T4 − T0 test
    success, mean − 2 SE > −10 points.
  - **H11g-b:** D1b transcription agreement at T4, pieces turnover −
    whole turnover > 2 SE.
- **Reported:**
  - ancestor intelligibility, turnover − control, per agent type (how
    much each language changes across generations);
  - agreement at every check.

**E11g results** (2026-12-17; `e8/20261217-025538-e11g-pieces`,
`-044820-e11g-whole`; thanos; unvalidated ear). Means over 8 seeds,
T0 → T4:

| agents, arm | test success | founders understand | transcription agreement |
|---|---|---|---|
| pieces, turnover | 98.5 → 95.3% | 97.8 → 91.6% | 0.64 → 0.54 |
| pieces, control | 98.5 → 97.9% | 97.8 → 95.6% | 0.62 → 0.65 |
| whole, turnover | 95.8 → 94.6% | 96.2 → 69.9% | 0.38 → 0.42 |
| whole, control | 95.8 → 94.3% | 96.2 → 75.9% | 0.37 → 0.39 |

- **H11g-a SUPPORTED:** turnover T4 − T0 −3.1 ± 0.8 points.
- **H11g-b SUPPORTED:** agreement at T4, pieces − whole (turnover),
  +0.119 ± 0.041.
- **Reported:**
  - founders' understanding, turnover − control, at T4: pieces −4.0 ±
    3.1, whole −6.0;
  - turnover slowly erodes pieces agreement (0.64 → 0.54) but not
    control (0.62 → 0.65).

**Reading:**
- A pieces language survives 4 generations, stays far more intelligible
  to its founders (92% vs 70%), and stays more consistent to a human
  ear than a whole-recording language.
- The price: it changes little (founders lose 6 points vs 26). Turnover
  adds only slow drift in how agents' versions transcribe.
- If change is a goal, the pieces language is very conservative. The
  tight bottleneck (E11n) is one way to bring change back.

**E11n (the bottleneck with pieces agents; REGISTERED 2026-12-17 ~04:45, before running).**
- **Why:** E8n found that a tight bottleneck makes a whole-recording
  language harder to learn. The likely reason is that the learner
  doesn't generalise. Pieces agents merge similar sounds into shared
  categories, which is the kind of learner iterated learning needs.
- **Run:**
  - E8n's design with `--pieces 8`: words of 1–6 pieces × 150 ms
    (E8n's words were k = 2);
  - tight (listen 50 games, stop re-copying at age 100) vs wide
    (listen 100, stop at 600);
  - 4 turnovers, seeds 0–7, thanos.
  - The probe uses pieces learners, which hear 3 tokens per word (their
    categories learn as they hear) and say the medoid string.
  - Frozen pieces agents still update their categories from what they
    hear, but stop re-copying words.
- **Smoke:** a tiny smoke run (3 agents, 2 objects) printed uninformative
  numbers; it ended with a harmless pool-shutdown broken pipe.
- **H11n:** learn_say gain (T4 − T0), tight − wide > 2 SE.
- **Reported:**
  - the learn_hear gain;
  - test success;
  - founders' understanding;
  - comparison with E8n's numbers. Not paired: the worlds differ in
    word form.


**E11n results** (2026-12-17; `e8/20261217-043841-e11n-tight`,
`-043730-e11n-wide`; thanos, 40 min; unvalidated ear). Means over 8
seeds, T0 → T4:

| arm | test success | founders understand | learn from 3, hear | learn from 3, say |
|---|---|---|---|---|
| pieces tight | 98.5 → 89.1% | 97.8 → 69.7% | 93.5 → 84.4% | 95.0 → 86.4% |
| pieces wide | 98.5 → 96.1% | 97.8 → 94.2% | 93.5 → 93.8% | 95.0 → 92.8% |

- **H11n NOT SUPPORTED, reversed again but smaller:** learn_say gain,
  tight − wide −0.064 ± 0.027 (E8n's whole-recording agents: −0.112).
- **Hearing:** −0.093 ± 0.018.
- Pieces languages are much more stable than whole-recording ones. With
  the wide bottleneck, founders still understand 94% after 4
  generations (E8n wide: 59%), and learnability from 3 examples holds
  at about 93%.
- Not paired with E8n: the word forms differ.

**Reading:**
- A tight critical period does not make the language easier to learn,
  even with a learner that generalises. It adds change and noise
  instead.
- Pieces agents shrink the damage and make the language far more
  stable.
- The classic iterated-learning result needs something these runs lack,
  probably a meaning space with structure for learners to generalise
  across (Kirby et al. 2008 used structured meanings). Here each of the
  5 objects is unrelated.
- An E9-style world (features shared across objects) with pieces agents
  and a bottleneck is the matching test.

## E10: The dark cave in sound: do the sound agents form direction words?
**Status:** DONE 2026-12-17: yes, all tests supported (REL dark − lit
+0.64 ± 0.02); sharing across agents weak. Registered 2026-12-16, before
any non-smoke run.
- One smoke run (seed 300, 200 iterations) checked for errors and
  timing only; its results were not read.
- Settings are E5's and E7's, except where listed under Design. Nothing
  was tuned.

**Why:** In text, the dark made the same learner switch from place names
to direction words (E5b, +0.57 ± 0.04). E10 asks whether this survives
when the symbols are the sound agents' own words, heard through their
ears. The words can be confused, they drift, and they are linked across
agents only by how they sound. It is also the first test where the sound
agents talk because a task pays, rather than through the naming game's
success signal (VISION "shared incentives").

**Design** (`e10_sound_cave.py`):
- 4 E7 sound agents (λ 0), each with 25 words.
- Every agent is both speaker and fetcher, with its own E5 networks:
  - **speaker:** food cell + fetcher cell → which of its words to say;
  - **fetcher:** (its cell in the lit arm; nothing in the dark) + which
    of *its own* words it heard the sound as → move.
- **No telepathy:** a fetcher files a sound under its nearest own word,
  and that is both what its network sees and what it stores the sound
  under (every 10th store re-copies that word, as always).
- **Two timescales,** because the ear is too slow for E5's 4×10⁷ heard
  words:
  - every 100 learning iterations (B = 2,000 episodes; random pairs),
    a sound phase;
  - each speaker produces each word 6 times if it used it > 1%, else
    once;
  - every other agent hears and recognises it, which gives a measured
    table of who hears what as what;
  - 10 of those tokens per pair, drawn by usage, are stored.
  - Learning episodes then draw the heard word from that table.
  - This is an approximation: within a round, sounds come from the last
    measured table, not fresh audio. Logged in VISION.
- **Start:** words are random babble items, and each word's memory starts
  with 3 of the agent's own productions, so recognition is defined.
- **Final evaluation:** a fresh table from 10 renders of every word, then
  20,000 episodes.
- **Arms:**
  - **dark** (the fetcher doesn't know its cell);
  - **lit** (it does);
  - **muted** (dark; the fetcher hears nothing useful; text-speed noise
    floor).
- 10 seeds, 4,000 iterations, thanos.

**Measures:** E5's, for each agent as speaker, averaged over agents:
- success, listen drop, name-ness, direction-ness, REL, symbols in use.
- **Shared sound:** each agent's most-used word for each ideal direction
  (N/S/W/E). The test compares the sound distance between agents' words
  for the *same* direction with that for *different* directions (a
  reference listener, 3 × 3 renders).

**Hypotheses** (paired over 10 seeds):
- **H10-pay:** success, dark − muted > 2 SE.
- **H10-lis:** listen drop (dark) > 2 SE.
- **H10 (main):** REL, dark − lit > 2 SE. The world, not the channel,
  decides the kind of word, as in text.
- **H10-dir:** REL, dark − muted > 2 SE.
- **H10-shared:** in the dark, different-direction distance −
  same-direction distance > 2 SE. Agents' words for the same direction
  sound alike, so the direction words are shared, not private
  conventions per pair.
- **Reported:**
  - the confusion-table peak;
  - word lengths;
  - symbols in use;
  - learning curves;
  - one seed's code drawn;
  - comparison with E5b's text values (cave REL +0.25, lit −0.31).

**Reading:**
- **If H10 and H10-shared hold:** direction words form in sound and are
  shared. Next: separate relations from commands, or add the effort
  cost (B).
- **If H10-pay fails:** the sound channel (confusions, drift) is too
  noisy for the task. Look at the confusion peak.
- **If H10 fails while H10-pay holds:** the sound channel changes which
  kind of word forms. That would be new, and would need its own test.

`SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m
experiments.e10_sound_cave` (thanos).

### E10 results (2026-12-17; `e10/20261217-002314-e10`, thanos, 124 min; unvalidated ear)
| arm | success | listen drop | name-ness | direction-ness | REL | words in use |
|---|---|---|---|---|---|---|
| dark | 95.0% | +70.5 | 0.36 | 0.81 | **+0.46** | 4.1 |
| lit | 91.5% | +61.2 | 0.57 | 0.38 | −0.18 | 5.6 |
| muted | 21.0% | +0.1 | 0.42 | 0.24 | −0.18 | 2.7 |

All registered tests SUPPORTED:
- **H10-pay:** +74.0 ± 1.1 points.
- **H10-lis:** swapping messages costs 70.5 ± 1.0.
- **H10:** REL dark − lit +0.64 ± 0.02.
- **H10-dir:** dark − muted +0.64 ± 0.03.
- **H10-shared:** sound distance between agents' words, different −
  same direction, +2.32 ± 0.19. This is clear but small: 43.3 vs 40.9,
  so same-direction words are about 5% closer.

Every seed agrees: dark REL +0.43 to +0.49, lit −0.11 to −0.27.
Reported:
- **Confusion-table peak:** 0.80 in both arms (a heard word is filed
  under the intended word about 80% of the time).
- **Word length:** words in use 3.3 targets in the dark, 3.4 lit.
- **The slots are private, as designed:** in seed 0, the four agents'
  "north" words are their slots 3, 20, 14 and 24. They are linked only
  by sound.

**Reading:**
- In sound, as in text, the world decides the kind of word: place names
  in the light, direction words in the dark.
- In sound the direction code is *cleaner* than in text: REL +0.46 vs
  E5b's +0.25, with about 4 words in use vs 7.3. Confusable sounds seem
  to push the population toward a few well-separated words, which suits
  a 4-way direction code. Post hoc reading; the two runs differ in more
  than the channel (population of 4, B = 2,000).
- The direction words are shared across agents in sound, but only
  weakly. Each pair could also work partly through its own learned
  mapping.
- Caveats:
  - A command ("go north") can't be told from a relation ("north of
    you"), as in E5b.
  - Within a round, sounds come from the measured table, not fresh
    audio (logged in VISION).

## E5b: In a dark cave, do place names turn into direction words? (text track)
**Status:** DONE 2026-12-16: yes (H5b +0.57 ± 0.04; all tests
supported). Registered 2026-12-16, before any non-smoke run.
- A smoke run (seeds 200–201, 30 iterations) checked the code for
  errors only; its numbers were not read.
- No tuning: every setting is E5's.

**Why:** E5 showed a task where talking pays, but with symbols to spare
the agents named places (guide-V25 REL −0.31). A name is useful there
because the fetcher knows where it stands and can work out the route.
E5b removes that: in the dark, the fetcher doesn't know its own cell.
A place name then can't guide it, and only "which way" can. Ethan's
question is what world gives relation words; this is the cave version
from VISION.md.

**Design** (`e5_task.py`): E5 unchanged except the fetcher's input.
- New arms:
  - **cave-V25:** guide with 25 symbols; the fetcher hears only the
    symbol, not its cell.
  - **cave-V5:** the same with 5 symbols (reported).
  - **cave-muted:** the noise floor.
- **guide-V25 and guide-muted** run again in the same launch. They use
  E5's random streams, so they should reproduce E5's numbers exactly;
  a mismatch is reported.
- Seeds 0–9, both learners (mlp primary, tab reported), 4,000
  iterations, Mac.
- Measures as E5, plus symbols in use: 2^H(m), the perplexity of the
  speaker's symbols.

**Hypotheses** (mlp, paired SE over 10 seeds):
- **H5b-pay:** cave-V25 success − cave-muted > 2 SE.
- **H5b-lis:** listen drop in cave-V25 > 2 SE.
- **H5b, names fail → direction words:** REL(cave-V25) −
  REL(guide-V25) > 2 SE. This is the same vocabulary and the same
  learner; only the fetcher's knowledge of where it is changes.
- **H5b-dir:** REL(cave-V25) − REL(cave-muted) > 2 SE, i.e. beyond the
  learner's prior.
- Reported: absolute REL (ideal direction code +0.68); symbols in use;
  cave-V5; tab; symbol meanings; one seed's code drawn as in E5.

**Caveat, stated now:** a blind, memoryless fetcher can only act on "go
this way", so a direction code is close to forced by the world. That is
the point (the world, not the learner, makes names fail). What the test
measures is whether learning finds such a code, how cleanly, and how
many words it uses with 25 available. A command ("go north") and a
relation ("the food is north of you") can't be told apart here. Telling
them apart needs a world where the same word is used by a listener who
isn't acting, a later step.

**Reading:**
- If H5b holds, a world where names fail gives direction words from the
  same learner. Then design the audio version: a cave or task world for
  the sound agents.
- If H5b fails (the code stays mixed or private), the learner, not the
  world, is the limit: networks this small don't share a symbol's
  meaning cleanly across situations.

`python -u -m experiments.e5_task --arms guide-V25 guide-muted cave-V5
cave-V25 cave-muted --tag=-e5b` (Mac).

### E9c results (2026-12-16; `e9s/20261216-200151-e9c`, thanos, 88 min; unvalidated ear)
Articulatory TopSim, mean over seeds (source structured +0.795, holistic
+0.089). The babble arm reproduces E9s exactly (+0.201 at copy 1).

| copier | copy 1 | kept | copy 3 | holistic copy 1 | control | fidelity (copy 1) |
|---|---|---|---|---|---|---|
| babble | +0.201 | 0.25 | +0.110 | +0.049 | n/a | 0.315 |
| refine40 | +0.192 | 0.24 | +0.116 | +0.051 | passed | 0.315 |
| reuse40 | +0.248 | 0.31 | +0.091 | +0.073 | passed | 0.315 |
| refine120 | +0.227 | 0.29 | +0.124 | +0.075 | passed | 0.313 |

Registered tests:
- **H9c-a NOT SUPPORTED:** refine40 keeps 0.24 (bar 0.5).
- **H9c-b SUPPORTED:** reuse40 − refine40 +0.056 ± 0.003.
- **H9c-c:**
  - reuse40 − babble +0.047 ± 0.017 (SUPPORTED);
  - refine40 −0.009 ± 0.017 (not supported);
  - refine120 +0.025 ± 0.019 (not supported).
- All three controls passed: no copier invents structure in holistic
  sets.

**Decision rule** (registered: "if none reaches 0.5, the loss is in the
channel or ear, not in the copier"): **none reaches 0.5.** Reusing parts
helps a little at one copy (0.31), but over three copies it keeps no more
than babble (0.11).

Fidelity in mouth shape is the same for every copier (unit DTW 0.31);
120 refining steps make no copy closer in mouth shape.

**Post hoc, in sound** (`e9c_sound.py`; E9e's calibrated measure; not
registered as a test). This corrects an earlier reading here, which said
"the ear, not the search, sets the limit".

| copier | copy-1 sound TopSim (source +0.540) | sound distance copy→source |
|---|---|---|
| babble | +0.262 | +0.855 |
| refine40 | +0.282 | +0.811 |
| reuse40 | +0.295 | +0.722 |
| refine120 | +0.303 | +0.730 |

Paired against babble:
- refine120: sound distance −0.126 ± 0.020, sound TopSim +0.040 ± 0.008;
- reuse40: −0.133 ± 0.014 and +0.033 ± 0.011;
- refine40: −0.045 ± 0.013 and +0.019 ± 0.011.

Holistic sets stay at +0.08 to +0.10.

**Reading:**
- The better copiers do make copies that *sound* closer, and keep
  somewhat more structure in sound: 56% of the source's sound TopSim
  for refine120, against 49% for babble.
- They do not make the gestures closer. Copies match by ear, using
  different mouth movements.
- So structure in sound is lost mostly in the copy's sound
  (−0.25 of +0.54) and only partly recoverable by a better search.
- The registered decision rule still applies: no copier reaches half in
  the registered (articulatory) measure.

### E5b results (2026-12-16; `e5/20261216-203717-e5b`, Mac, 67 min including a pause while the Mac slept)
guide-V25 and guide-muted reproduce E5's numbers exactly.

| learner, arm | success | listen drop | name-ness | direction-ness | REL | symbols in use |
|---|---|---|---|---|---|---|
| mlp, guide-V25 (lit) | 96.5% | +71.6 | 0.71 | 0.40 | −0.31 | 9.2 |
| mlp, cave-V25 | 100% | +74.9 | 0.39 | 0.64 | +0.25 | 7.3 |
| mlp, cave-V5 | 99.6% | +74.8 | 0.35 | 0.79 | +0.45 | 4.3 |
| mlp, cave-muted | 20.9% | +0.1 | 0.32 | 0.19 | −0.13 | n/a |
| tab, guide-V25 | 100% | +76.8 | 0.11 | 0.21 | +0.09 | 24.7 |
| tab, cave-V25 | 100% | +75.1 | 0.22 | 0.53 | +0.31 | 23.6 |
| tab, cave-V5 | 100% | +75.2 | 0.28 | 0.77 | +0.49 | 4.8 |

Ideal codes: direction +0.68, place names −0.70.

mlp, all registered tests SUPPORTED:
- **H5b-pay:** +79.1 ± 0.1 points.
- **H5b-lis:** swapping messages costs 74.9 ± 0.1.
- **H5b, names fail → direction words:** REL cave-V25 − guide-V25
  +0.57 ± 0.04.
- **H5b-dir:** REL − cave-muted +0.38 ± 0.05.
- tab (reported): the same four supported (H5b +0.22 ± 0.004). Its
  codes are cleaner in the cave, though it still uses nearly all 25
  symbols.

Post hoc (one seed's code drawn, as for E5):
- mlp seed 1, cave-V25: wherever the fetcher stands, W ≈ "go right",
  V ≈ "go left", K ≈ "go up", O ≈ "go down". Those four symbols carry
  82% of use.
- Seed 0 is the same with E (up), P (left), M (down), D (right), plus
  a few diagonal-ish extras.
- In the lit world the same learner said T ≈ "the food is along the
  top".

**Reading:**
- **The world decides the kind of word.** The same learner, the same 25
  symbols and the same task give place names when the fetcher knows
  where it is, and direction words when it doesn't.
- This answers "what world for relations" at the text level: a world
  where names can't do the job.
- As registered, the cave nearly forces this. A blind, memoryless
  fetcher can only use "go this way". So the result shows that learning
  finds a shared, mostly 4-word direction code. It does not show that a
  relation ("north of you") emerged distinct from a command ("go
  north").
- Next, if wanted:
  - the audio version (a cave task for the sound agents, with the
    reward replacing naming-game success);
  - or a text world where a listener who isn't acting must use the same
    words, to separate relations from commands.

## EM1: Do sequence agents understand Ethan's voice, before and after teaching?
**Status:** DONE 2026-12-16: 49% before, 64% after teaching, group −1.8
points. Registered 2026-12-16, before any session. Exploratory in
spirit (one person, one population), like the 2026-12-11 microphone
sessions, but the measures are fixed here. Follows EH1: Ethan learned
these kinds of words by ear (90.6% in noise).

**Population** (`mic_seq.py train`, thanos):
- E7-style agents at λ 0: 6 agents, 8 equally frequent objects, words
  of 1–6 targets × 150 ms, babble imitation 1,000 × 5, judge 3, ear
  `ear_e6r.txt`, 3,000 games.
- Seeds 0–2. The session uses the seed with the highest test success.
- A smaller population than E7u (6 agents, 8 objects, as in EH1) keeps
  the session short.

**Voice path** (`mic_seq.py serve`):
- The loudest continuous stretch of the recording (20 ms frames, RMS >
  20% of the maximum), up to 1.2 s, resampled to the ear's rate.
- No room noise unless the box is ticked.
- Each agent hears it through its own ear and recognises it as it would
  another agent's token.
- Teaching stores the token as a game hearer does, so every 10th stored
  token an agent re-imitates its word.

**Session protocol:**
1. **Before** (no teaching, no noise): Ethan picks an object, then says
   its word as he learned it from the page's playback. 3 attempts per
   object.
2. **Teaching:** 3 taught tokens per object.
3. **After:** 3 more untaught attempts per object.

**Measures** (from the session log; chance is 12.5%):
- **Vote share:** the fraction of agent votes for the intended object,
  in the before and after phases.
- **Majority accuracy:** the fraction of attempts where the most-voted
  object is the intended one.
- **Cost to the group:** agents' test success on each other after the
  session vs before (the saved population).
- Reading thresholds:
  - "understood without teaching" if before-phase majority accuracy is
    ≥ 50%;
  - "understood after teaching" if after-phase majority accuracy is
    ≥ 50%;
  - the earlier held-vowel demo went from 21% to 71% of votes.
- Reported: per-object results, word lengths, recording durations.

`SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -m
experiments.mic_seq serve` (Mac), then open http://127.0.0.1:8765.

### EM1 results (2026-12-16; `mic/seq-session-20261216-213433`, seed 1, 97.7% among agents; one person, exploratory; unvalidated ear)
**Disclosures:**
- **Two earlier session logs were set aside before analysis.** In
  neither had any teaching happened, so the agents were unchanged:
  - `-discarded-restart`: 3 attempts, lost when the page server was
    restarted to add instructions;
  - `-discarded-unmarked`: 51 attempts, scored as the wrong object
    because the page kept the previous pick. The page now requires a
    pick before every attempt.
- **Step 4 was done in a second pass.** Ethan did more than 3 attempts
  for some objects. In the first pass, 7 untaught attempts were mixed
  into the teaching; the analysis counts only untaught attempts after
  the last taught one (85).
- **Section 3 was used too** (120 rounds of the agents speaking to
  Ethan).

| | attempts | vote share | majority correct |
|---|---|---|---|
| before teaching | 51 | 46.4% | 49.0% |
| after teaching (34 taught tokens) | 85 | 61.4% | 63.5% |

Chance is 12.5%. Before vs after, majority correct: one-sided Fisher
p = 0.07 (attempts are not independent: one speaker).

- **Before:** just under the registered "understood" bar of 50%.
- **After:** above it.
- **Group cost:** agents understand each other 95.9% after, against
  97.7% before (−1.8 points).

Vote share by object:

| object (word length) | before | after |
|---|---|---|
| circle (4–6) | 0% | 61% |
| square (1–3) | 100% | 100% |
| triangle (1) | 57% | 69% |
| star (6) | 9% | 55% |
| diamond (4–6) | 70% | 43% |
| cross (2) | 100% | 86% |
| moon (1) | 50% | 49% |
| heart (3–4) | 56% | 65% |

**Post hoc:**
- The gain is in the long words Ethan could not say. Circle went from
  0% to 61%, and star from 9% to 55%.
- Teaching re-copied 19 of 48 agent words, including star for 5 of 6
  agents. So the agents moved toward his versions both in listening
  (memory) and in speaking.
- Diamond fell, which may be crowding from the changed words.
- Agents speaking to Ethan (section 3): 59 of 120 (49%). Below EH1's
  90.6%, because the page plays a random agent's version and the words
  changed during the session.

**Reading:**
- A person can join in: not understood on arrival (49%), understood
  after a few examples per word (64%), at a small cost to the group.
- The long words are the barrier, and the agents bend toward the
  newcomer rather than the reverse. That is an argument for the effort
  cost (B) if "humans can join" is a goal.

## E9c: Does a copier that refines, or reuses known parts, keep word structure?
**Status:** DONE 2026-12-16: no copier keeps half (H9c-a not supported);
reuse adds a little (H9c-b). Registered 2026-12-16, before any non-smoke
run (thanos).
Ethan chose the copy step as the next learner change after the four
tests (E8f pointed at re-imitation, not plasticity).

**Disclosures:**
- A smoke run (1 word set, 1 generation, 3-step copiers, seed 0
  structured) checked that the new copiers run.
- A regression check in the same run showed the babble copier
  reproduces the old `e9s_parts.py` exactly (identical copies).
- The old code prints a TopSim per generation, so one number was seen:
  today's babble copier, 1 set, +0.29. No number from a new copier was
  seen.

**Why:** E9s showed one copy keeps 25% of built-in structure (TopSim
0.795 → 0.201), because a copy is the nearest of 1,000 private random
babble words. E8f showed change happens at the same rate wherever
re-imitation happens. If the copy step is the bottleneck, a copier that
can approach what it heard, or reuse parts of words it already knows,
should keep structure. If no copier keeps it, the loss is upstream, in
the ear and channel.

**Copiers** (`lib/copier.py`; each judges a candidate by 3 fresh
self-heard productions, K-nearest DTW to the memory of 10 heard tokens):
- **babble** (today): the best babble item, no further steps. E9s
  exactly.
- **refine40:** start as babble, then 40 accept-if-better local-search
  moves (nudge, insert or delete a target; `seq_agent.mutate`). Motor
  practice toward what was heard.
- **reuse40:** refine40, plus the words this copier has already copied
  in this set:
  - they are also start candidates;
  - a third of the moves splice a run of 1–3 targets from a known word
    into the candidate (replacing a run of the same length, or
    inserted).
- **refine120** (reported, a dose check): 120 moves.

The non-babble copiers copy each set's 16 words in a random order, the
same order for each of them.

**Design:** E9s unchanged otherwise: seeds 0–4; 4 sets of 16 words
each, structured and holistic (`word_sets`); 1,000-word babble × 5
percepts; ear `ear_e6r.txt`; 3 generations, each copying the previous
copies. The four copiers run together on thanos, the same machine as
E9s.

**Measure:** TopSim over articulatory targets (as E9s, comparable).
Also saved: every generation's words, for sound TopSim (E9e's
calibrated measure) and copy fidelity (articulatory DTW to the word
copied).

**Control (per copier):** it must not invent structure. Holistic copy-1
TopSim − holistic source TopSim < 0.10, and structured copy-1 > holistic
copy-1 by > 2 SE. A copier that fails is not read as keeping structure.

**Hypotheses** (copy 1, paired SE over 5 seeds):
- **H9c-a, refining keeps structure:** refine40's structured copy-1
  TopSim is at least half the source's (ratio ≥ 0.5; babble: 0.25).
- **H9c-b, reuse adds to it:** reuse40 − refine40, structured copy-1
  TopSim > 2 SE.
- **H9c-c, each beats today:** refine40 − babble and reuse40 − babble,
  structured copy-1 TopSim > 2 SE (each).
- Reported: refine120; ratios at copy 3; lengths; fidelity; sound
  TopSim of copy 1 (post hoc analysis, labelled).

**Decision rule:**
- If refine40 or reuse40 passes its control and keeps ≥ 0.5 at copy 1,
  that copier goes into the naming game behind a flag. Next test: re-run
  E8f's four arms (does change become generational?), then E9.
- If only refine120 reaches 0.5, the cost of copying is the question.
  Bring it to Ethan before building on it.
- If none reaches 0.5, the loss is in the channel or ear, not in the
  copier. Reconsider the ear, or a validated stand-in.

**Deviation log:** both are learner abilities, logged in VISION.md.

`SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m
experiments.e9s_parts --copiers babble refine40 reuse40 refine120
--procs 20 --tag=-e9c` (thanos).

## Four tests before choosing a direction (2026-12-14)
From `audits/2026-12-14-handoff.md`. The audit traced the recent nulls
(E4/E8 generations add little; E8b short lives break the language; E9/E9s
no structure) to the learner: babble-lookup copying and a 40-token FIFO
memory at every age. It also said it may be anchored on that story. These
four cheap tests can each show the story is wrong, or that another
direction matters more. Learner changes appear only behind flags whose
default reproduces the old behaviour. All audio results carry the
unvalidated-ear label.

### E8f: Does freezing adult learning make generations matter?
**Status:** DONE 2026-12-14: generations matter once adults are frozen,
but add no change (the relearning explanation is wrong as stated).
Registered 2026-12-14, before any non-smoke run. A smoke
run (2 seeds, 60 founding games, babble 50) was checked for errors only;
its numbers were not read. A regression check on a tiny run showed that
the default code path reproduces the old `e8_generations.py` exactly
(same success sequence, test scores and words).

**Tests:** "lifelong relearning is why turnover adds nothing" (E4, E8p,
E8p2).

**Design:** E8p unchanged (6 agents, 5 objects, 2-target words, ear
`ear_e6r.txt`, 1,500 founding games, replacement every 150, quiet 100, 2
full turnovers), seeds 0–7, four arms in one launch on thanos:
- **turnover** (T) and **control** (C): as E8p.
- **turnover-frozen** (TF): as turnover, but after founding an agent
  older than **N = 300 games** (twice the replacement interval; a third
  of the 900-game lifespan) stops re-imitating. It no longer refreshes its
  word after storing a token, and no longer shifts it after a
  misunderstanding. Its words are fixed. It still stores what it hears,
  so it still recognises words; it still invents a word for an object it
  has never heard. Founders are all older than N, so they freeze at the
  end of founding. Founding is identical in all arms.
- **control-frozen** (CF): no replacement, everyone frozen after
  founding. Words cannot change, so this is the zero point for the
  frozen arms: it shows what the measures read when nothing changes.

**Measures** at T2 (and T1, reported):
- **Ancestor intelligibility** (primary, as E8p).
- **Drift, independent of coherence**, defined before running
  (`e8f_analysis.py`). For each object still communicable in that arm at
  T2 (the population's per-object test success ≥ 80%):
  drift_o = D(F_o, C_o) − W(F_o). F_o is the six founders' T0 words, and
  C_o is the six current words. D is the mean DTW between renders of
  the two sets; W is the mean DTW between distinct founder renders.
  - Renders are heard by 3 reference listeners. Each is built as an
    agent's ear is, from its own 1,000-word babble (`lib/sound_dist.py`).
    Each word is rendered 4 times.
  - Founder renders use the same random stream in every arm.
  - The arm's drift is the mean over communicable objects and
    listeners. A seed with no communicable object drops out of tests
    that use that arm's drift.
  - 0 means the words sound like the founders' words.

**Hypotheses** (paired SE over 8 seeds):
- **H8f-a, generations change the language when adults are frozen:**
  TF − CF ancestor intelligibility at T2 < −2 SE **and** TF − CF drift
  > 2 SE.
- **H8f-b (the brief's test):** TF vs T differ by > 2 SE (two-sided) on
  ancestor intelligibility, and separately on drift.
- **H8f-c, freezing exposes a generational effect:** the turnover effect
  on drift is larger when adults are frozen:
  (TF − CF) − (T − C) > 2 SE.
- Reported: the same contrast on ancestor intelligibility; T − C on both
  measures (replicating E8p2's H8b); TF survival (T2 − T0 test > −10
  points); drift for each arm relative to T. Control drift is change
  from use alone. TF drift is change from generations alone.

**Reading (decided now):**
- If TF does not differ from T on either measure (H8f-b fails on both),
  the lifelong-relearning explanation is wrong or incomplete. Say so
  plainly.
- If H8f-a and H8f-c hold, freezing makes generations matter. Report what
  share of E8's change from use the generational change replaces.
- If H8f-a fails, newborns copy the frozen language too faithfully for
  generations to change it. Then the bottleneck, not plasticity, is what
  is missing.

**Deviation log:** age-limited plasticity is a learner ability, tested
here behind a flag (`--freeze`; default off). See VISION.md.

`EAR_FILE=experiments/data/ear_e6r.txt python -u -m
experiments.e8_generations --seeds 8 --freeze 300 --conds turnover
control turnover-frozen control-frozen --procs 16 --tag=-e8f`, then
`python -m experiments.e8f_analysis <run>`.

### E8f results (2026-12-14; `e8/20261214-140823-e8f`, thanos, 110 min; unvalidated ear)
Turnover and control reproduce E8p2's pooled numbers exactly (ancestors
73.6% and 79.8% at T2), so the frozen arms sit on the same runs.

**Drift-measure error, found at analysis, fixed post hoc.** The
registered drift gave every agent's renders the same random stream.
Renders within the founder set then share noise and look artificially
close: control-frozen, whose words can't change, read +6.83 instead of
~0.
- This is the same offset in every arm. So the registered paired tests
  (each against control-frozen or against turnover) are unaffected.
- The absolute values and the "shares" are not.
- Re-run with a separate stream per agent (`--fix-rng`; no other change):
  control-frozen reads −0.03, and every verdict is identical.
- The table shows the corrected drift (sound units; 0 = the founders'
  words).

| arm | T2 test | T2 ancestors | drift T1 | drift T2 |
|---|---|---|---|---|
| turnover (T) | 94.8% | 73.6% | +0.30 | +0.57 |
| control (C) | 99.3% | 79.8% | +0.31 | +0.54 |
| turnover-frozen (TF) | 93.5% | 75.0% | +0.27 | +0.51 |
| control-frozen (CF) | 98.2% | 94.7% | −0.05 | −0.03 |

Registered tests (registered drift; corrected drift in brackets):
- **H8f-a SUPPORTED:** with adults frozen, turnover changes the language.
  Ancestors TF − CF −19.7 ± 3.9 points; drift +0.50 ± 0.07 [+0.55 ±
  0.05].
- **H8f-b: TF does not differ from T on either measure.** Ancestors
  +1.5 ± 6.5 points; drift −0.02 ± 0.11 [−0.06 ± 0.09].
- **H8f-c SUPPORTED:** (TF − CF) − (T − C) drift +0.49 ± 0.14 [+0.51 ±
  0.13]. On ancestors, −13.4 ± 6.8 (reported, just short of 2 SE).
- Reported:
  - T − C, ancestors −6.3 ± 5.1 (E8p2's H8b again); drift +0.01 ±
    0.14 [+0.04 ± 0.14].
  - TF survives (T2 − T0 test −1.4 points).
  - Corrected drift above CF, relative to T: control (use only) 0.94,
    turnover-frozen (generations only) 0.90.

**Reading** (the registered rule applies: TF does not differ from T):
- **The lifelong-relearning explanation is wrong as stated.** Freezing
  adults does not make turnover add change.
- Instead:
  - **use alone** (C) gives 94% of the change in T;
  - **generations alone** (TF) give 90%;
  - **both together** (T) give no more than either.
- Generations do matter once adults are frozen (H8f-a, H8f-c). Then
  they carry nearly all the change, at the same rate that use did. E4
  and E8's "turnover adds nothing beyond use" is not because adults hide
  the generations. Both routes produce the same change, and it doesn't
  add up.
- **Inference, not tested:** whatever sets that rate is common to both
  routes. The step both share is re-imitation: a learner (a newborn,
  or a plastic adult) resets its word to the nearest item of its own
  random babble.
  - The suspect moves from plasticity to the copy step, the audit's
    other candidate.
  - Lowering plasticity with age alone is unlikely to change E8's
    picture.

### E9e: Is E9's "no structure" partly the measure?
**Status:** DONE 2026-12-14: calibration passed, H9e not supported.
Registered 2026-12-14, before the analysis ran. A smoke run
(8 word sets) checked the code; its numbers were not read. E9's and
E9s's articulatory TopSim results are already known (E9 ≈ 0 everywhere;
E9s sources 0.795 structured vs 0.089 holistic).

**Tests:** whether TopSim over mouth shapes (articulatory unit targets)
missed structure that exists in sound. E1's trace found different mouth
shapes that sound alike.

**Design** (`e9e_sound_topsim.py`, saved words only, no new games):
- TopSim as E9: per agent (or per word set), Spearman ρ between meaning
  distance (number of differing features) and word distance, over object
  pairs, then the mean over agents.
- **Word distance in sound:** the mean DTW over 3 × 3 renders of the two
  words, through the channel (+5 dB noise), heard by a reference agent
  ear. Three reference listeners, each built from its own 1,000-word
  babble as agents' ears are; the same three for every word set. A
  set's sound TopSim is the mean over the three.
- **Calibration** on E9s source sets (regenerated exactly with
  `e9s_parts.word_sets`; seeds 0–4, 4 sets each). It passes only if all
  three hold:
  - structured sound TopSim ≥ 0.30 (mean over seeds);
  - |holistic| ≤ 0.15;
  - structured − holistic > 2 paired SE.
  - If calibration fails, the sound measure is broken, and nothing else
    from this test is read.
- Then every saved check of all four E9 runs (`e9/20261214-*`).

**Hypothesis** (paired SE over 5 seeds):
- **H9e:** final sound TopSim, analogy − random, both with turnover every
  240, > 2 SE. If supported, E9's null was partly a measurement artefact,
  and the case for a learner rebuild weakens.
- Reported:
  - sound TopSim for every arm at every check, beside articulatory
    TopSim;
  - E9s copy-3 sets;
  - how well articulatory distance predicts sound distance (Spearman ρ
    over word pairs).

`SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m
experiments.e9e_sound_topsim`

### E9e results (2026-12-14; `e9e/20261214-122540`, Mac, 7.7 min; unvalidated ear)
- **Calibration PASSED.** E9s sources, sound TopSim: structured +0.540,
  holistic +0.093, difference +0.446 ± 0.016. (Articulatory: 0.795 vs
  0.089.) The sound measure sees built-in structure, at about two thirds
  of its articulatory strength.
- **H9e NOT SUPPORTED:** final sound TopSim, analogy − random (every
  240): +0.014 ± 0.023.
- Sound TopSim stays between −0.03 and +0.05 at every check in every E9
  arm, as the articulatory measure did:

| arm | T0 | final | articulatory final |
|---|---|---|---|
| random, every 240 | −0.030 | −0.014 | −0.030 |
| random, control | −0.030 | +0.037 | +0.053 |
| random, every 120 | −0.030 | −0.021 | −0.003 |
| analogy, every 240 | +0.007 | −0.001 | +0.005 |
| analogy, control | +0.007 | +0.006 | +0.002 |
| analogy, every 120 | +0.007 | +0.015 | +0.009 |

- Articulatory distance predicts sound distance well over word pairs
  (Spearman ρ 0.68–0.73 in every arm). Mouth shapes that sound alike
  exist (E1), but they are not common enough to hide structure.
- Reported: E9s copy-3 sets, sound TopSim structured +0.152 vs holistic
  +0.071 (articulatory +0.110 vs +0.071). Slightly more of the copied
  structure survives in sound than in mouth shape, but it is still
  mostly lost.
- **Reading:** E9's null is not a measurement artefact. The case for
  changing the learner's copying stands.

### EH1: Can Ethan learn the current words?
**Status:** DONE 2026-12-16: learnable (90.6% in noise, 100% quiet).
Registered 2026-12-14, before anyone listens. Stimuli are
built. **Disclosures:**
- The analysis code was dry-run on fake random responses. That run
  showed one real number: agent-like model listeners, given the same
  tokens Ethan will train on, score **100%** on both test blocks. So
  their confusion matrix is empty. A human-vs-model confusion
  correlation is undefined and is not registered as a test.
- The comparison with the agents is registered as below instead.

**Tests:** whether today's words are worth building on for priority 4 (a
person hearing, learning and speaking the language).

**Words** (`eh1_learn.py build`):
- From E7u (λ 0, 1–6 targets × 150 ms). Seed 4 has the most
  communicable objects (8 of 20; test success 62.8%).
- Its 8 objects with the highest agent test success: objects 13, 15,
  12, 16, 19, 11, 14 and 3. The agents themselves get 86–100% on these.
- One word per object: the medoid of the 10 agents' words (articulatory
  DTW). Lengths in targets: 1, 1, 2, 6, 2, 1, 6, 1.
- This picks the population's working vocabulary, not a random sample
  of its words.

**Session** (one fixed, seeded order; about 15 minutes; local page
`eh1_learn.py serve`, port 8767). It logs only clicks, response times
and replay counts.
1. Introduction: each word twice, with its picture.
2. Four training blocks of 16 trials (each object twice), with feedback.
3. A test block of 32 trials (4 per object) in +5 dB speech-shaped
   noise, as the agents hear it, with no feedback.
4. A quiet test block of 16 trials (2 per object), no feedback.

Every token is a fresh production with motor and timing jitter, rendered
exactly as the agents receive it. Replays are allowed and counted.

**Learning criterion** (noise test block, chance 12.5%):
- **Learnable:** accuracy ≥ 60%.
- **Partly learnable:** above chance (one-sided binomial p < 0.01) but
  below 60%.
- **Not learned:** otherwise.
- Also: the first training block with ≥ 75% (or "not reached"), and
  quiet-block accuracy.

**Comparison with the agents:**
- Human accuracy minus model-listener accuracy on the same test tokens.
  Three agent-like reference ears hold exactly the tokens Ethan heard in
  the introduction and training, and recognise by K-nearest DTW, as
  agents do.
- Per object: human test accuracy vs the E7u agents' own success
  (Spearman, descriptive, 8 objects).
- Reported: the human confusion matrix.

**Reading:**
- Learnable: the current words can carry priority 4; porting the
  microphone demo to sequence agents (about a day) is worth proposing.
- Partly learnable or not learned: priority 4 needs a pressure toward
  human learnability (a human in the loop, or an ear closer to a
  person's) before more dynamics are built on these words.
- One listener, one session: a scoping result, not a population claim.

`SEQ_SEG_S=0.15 python -m experiments.eh1_learn serve` (Ethan), then
`... analyse`.

### EH1 results (2026-12-16; `eh1/responses.jsonl`, `eh1/analysis.json`; Ethan, one session; unvalidated ear)
**Protocol deviation (page bug):**
- The first training trial (`train1_016`) froze the page after Ethan
  answered. The server sent the correct object only during the
  introduction, so the feedback code failed.
- That answer was logged but got no feedback.
- The server was fixed to return the correct object with each training
  answer (intro and training only), and restarted. The session resumed
  at trial 18.
- Nothing else changed, and no test-block trial was affected.

Results:
- **LEARNABLE:**
  - noise test (no feedback): **90.6%** (29/32; chance 12.5%,
    p = 2e-23);
  - quiet test: **100%** (16/16);
  - training by block: 50%, 69%, 62%, 75% (75% first reached in block
    4).
- Median response time in the test: 1.6 s; 0.12 replays per trial.
- **Agent-like model listeners,** given the same tokens: 100% on both
  tests. Human − model: −9.4 points.
  - The confusion correlation is undefined, since the model made no
    errors (as disclosed at registration).
  - Per object, human vs E7u agents' own success: Spearman −0.39
    (descriptive, 8 objects, near ceiling on both sides).
- **Post hoc:**
  - All 3 test errors were among the three shortest words (circle,
    1 target; triangle, 2; cross, 1), confused with each other. The two
    6-target words were never missed.
  - Short words are where a person and these words part ways. Held, or
    nearly held, vowels are the hardest to tell apart.
- **Reading:**
  - A person can learn a working vocabulary of today's words in about
    15 minutes, at agent-like accuracy in everyday noise.
  - The current sound system is worth building on for priority 4.
  - Porting the microphone demo to sequence agents (about a day) is
    worth proposing.
  - One listener, one session, 8 well-communicated words: a scoping
    result.

### E5: Does a task make talking pay, and give words beyond names? (text track)
**Status:** DONE 2026-12-14 (mlp: H5, H5-sig, H5-lis supported; H5-rel
supported at V5, reversed at V25). Registered 2026-12-14 (replaces the
E5 draft below).
**Disclosure: tuning on seed 100**, which is not a registered seed:
- A first tabular run learned nothing, because its step size was
  divided by the batch size. With a per-visit step of 0.1 it learned.
- Both learners were then run once at 6,000 iterations, and all their
  summary numbers were seen. Three choices below come from that:
  - **The primary learner is a small network.** Tabular agents learned
    a private code for each fetcher position, so no symbol kept one
    meaning (calibration REL +0.19, where names were expected).
  - **REL is compared with the muted arm, not with 0.** The network's
    own prior leans toward names: its muted speaker scored REL −0.30.
  - **4,000 iterations,** where training had flattened.

**Tests:** whether a world where talking pays (design principle 3,
rung 3) gives meanings that a naming game can't, such as directions.
This informs Ethan's "what world for relations" question.

**World** (`e5_task.py`): no audio, a discrete symbol channel.
- A 5 × 5 grid. Food is in a random cell; the fetcher starts in another
  random cell.
- The speaker sees both. The fetcher knows only its own cell and the
  symbol it hears.

**Arms** (seeds 0–9, paired):
- **guide-V5:** each step, the speaker sends 1 of 5 symbols and the
  fetcher moves N/S/W/E. Up to 10 steps; return 0.9^t on reaching the
  food.
  - With 5 symbols, a direction code is close to forced: 5 symbols can't
    name 25 cells.
- **guide-V25:** the same with 25 symbols. Naming the food's cell would
  serve as well as directions, so this is the informative arm.
- **guide-muted:** the fetcher always hears symbol 0. The speaker still
  learns from the rewards, so its statistics give a noise floor.
- **oneshot-V25** (the naming world, calibration): one symbol, then the
  fetcher picks a cell outright.

**Learners** (REINFORCE on the shared return, running-mean baseline,
batches of 1,000 episodes, 4,000 iterations):
- **mlp** (primary): one hidden layer of 64 tanh units. Inputs are
  one-hot: the speaker gets food cell and fetcher cell; the fetcher gets
  its cell and the symbol. Adam, learning rate 0.01.
  - No grid geometry is given.
  - A symbol's effect on the fetcher is shared across positions.
- **tab** (reported): one softmax per input pair; nothing is shared
  across positions.

**Measures** (exact from final policies over all start states, plus
20,000 sampled episodes):
- **Success.**
- **Listen drop:** success lost when the fetcher hears the message the
  speaker would send for another food cell. This is positive listening,
  measured on behaviour.
- **I(m; f, p):** positive signalling (Lowe et al. 2019).
- **I(m; a | p).**
- **name-ness** = I(m; food cell) / I(m; f, p).
- **direction-ness** = I(m; food − fetcher) / I(m; f, p).
- **REL** = direction-ness − name-ness. Ideal codes, exact: a 4-symbol
  direction code scores +0.68; a 25-symbol place-name code scores −0.70.

**Calibration:**
- The ideal codes are signed correctly.
- oneshot REL − muted REL < −2 SE: the naming world pushes symbols
  toward names.
- If calibration fails, H5-rel is not read.

**Hypotheses** (mlp; paired SE over 10 seeds; for V5 and V25 each):
- **H5, talking pays:** success − muted success > 2 SE.
- **H5-sig:** I(m; f, p) − muted > 2 SE.
- **H5-lis:** listen drop > 2 SE.
- **H5-rel, words beyond names:** REL − muted REL > 2 SE. The task
  pulls symbols toward directions, beyond the learner's prior.
  - V25 is the informative case. V5 is partly built in by the small
    vocabulary.
- Reported: the same for tab; absolute REL in guide-V25 (two-sided);
  each symbol's share of use and mean offset.

**Reading:**
- If H5 holds but H5-rel fails in V25, the task makes talking pay but
  still gives place names, and relations need a world that asks for
  them more directly.
- If H5-rel holds in V25, a task world gives direction words where
  naming can't. That is evidence for the cave or task route to relations
  (rung 3).
- Deviation log: a learned network learner (text track only).

`python -u -m experiments.e5_task` (Mac; minutes).

### E5 results (2026-12-14; `e5/20261214-124324`, Mac, 17.6 min)
Means over seeds 0–9. Ideal codes: direction REL +0.68, place names −0.70.

| learner, arm | success | listen drop | I(m; f, p) | name-ness | direction-ness | REL |
|---|---|---|---|---|---|---|
| mlp, guide-V5 | 97.0% | +71.9 | 2.06 | 0.53 | 0.53 | −0.00 |
| mlp, guide-V25 | 96.5% | +71.6 | 3.12 | 0.71 | 0.40 | −0.31 |
| mlp, guide-muted | 41.6% | +0.2 | 1.11 | 0.38 | 0.22 | −0.16 |
| mlp, oneshot-V25 | 82.4% | +78.2 | 4.26 | 1.00 | 0.28 | −0.71 |
| tab, guide-V5 | 100% | +75.7 | 1.27 | 0.05 | 0.13 | +0.08 |
| tab, guide-V25 | 100% | +76.8 | 1.78 | 0.11 | 0.21 | +0.09 |
| tab, guide-muted | 41.3% | −0.2 | 1.28 | 0.05 | 0.15 | +0.11 |
| tab, oneshot-V25 | 87.9% | +83.7 | 4.15 | 0.16 | 0.35 | +0.19 |

mlp (primary):
- **Calibration PASSED:** oneshot REL − muted −0.552 ± 0.055. The naming
  world gives pure place names (name-ness 1.00).
- **H5 SUPPORTED** (V5 +55.3 ± 1.5 points, V25 +54.9 ± 1.2): talking
  pays.
- **H5-sig SUPPORTED** (V5 +0.94 ± 0.20 bits, V25 +2.01 ± 0.13) and
  **H5-lis SUPPORTED** (swapping messages costs 71.9 ± 1.4 and
  71.6 ± 1.2 points).
- **H5-rel:**
  - **V5: SUPPORTED** (+0.158 ± 0.066 over the muted prior). With 5
    symbols, though, the code's absolute REL is 0: half direction, half
    place.
  - **V25: NOT SUPPORTED, and reversed** (−0.153 ± 0.045; absolute
    −0.31 ± 0.04). With symbols to spare, the agents name places, and
    the fetcher works out the way there from where it stands.

tab (reported): calibration FAILED (oneshot − muted +0.086), so its REL
is not read. As on the tuning seed, each fetcher position gets its own
private code: success is high, but no symbol has one meaning. Its
H5-sig fails at V5 (−0.01 ± 0.02 bits): the muted speaker's drifting
table carries as much information about the situation as a useful one.
Mutual information alone is a weak test of signalling (Lowe et al.
2019's point); the listen drop is the robust one.

Post hoc (not registered): the mlp V5 codes, seen from a fetcher in the
centre cell, divide the grid into direction-like sectors (seeds 0 and 2
look like N/S/W/E; seed 1 uses two main sectors).

**Reading:**
- A task where talking pays works at once on the text track:
  - every positive-signalling and positive-listening test passes;
  - it takes minutes of compute.
- **But this task does not by itself give relation words.**
  - Directions appear only when the vocabulary is too small to name
    places, and even then mixed with place meaning.
  - Given enough symbols, agents prefer names: the same words a naming
    game gives.
  - So "a task" is not enough. Relation words need a world where names
    can't do the job, for example:
    - the fetcher doesn't know where it is (a dark cave);
    - positions are not fixed, so a place name has nothing to refer to
      (relations among moving objects);
    - places are too many to name.
- The learner matters as much as the world. Tabular agents never form a
  shared word at all.

### Summary of the four tests, for Ethan (2026-12-14)

| test | question | answer |
|---|---|---|
| 1, E8f | Is lifelong relearning why generations add nothing? | **No.** Frozen adults: generations then make ~90% of the same change, at the same rate; use alone makes 94%; together no more. The relearning story is wrong as stated. |
| 2, E9e | Was E9's "no structure" the measure? | **No.** The sound measure calibrates (+0.54 vs +0.09 on E9s) and still finds nothing in E9 (analogy − random +0.014 ± 0.023). |
| 3, EH1 | Can Ethan learn the words? | **Yes.** 90.6% in +5 dB noise and 100% quiet after ~15 min (chance 12.5%); agent-like listeners 100%. The only errors were among the three shortest words. |
| 4, E5 | Does a task give words beyond names? | **Only partly.** Talking pays at once (+55 points; every listening and signalling test passes). Directions appear only when there are too few symbols to name places, and are mixed even then; with spare symbols agents name places. Tabular agents form no shared words at all. |

**Explanations that survived:**
- **Copying by babble lookup** (each copy jumps to one of the
  learner's own random words) survives, and grows stronger:
  - E9s/E9e: structure is lost in copying, in sound as well as in mouth
    shape;
  - E8f: change happens at the same rate wherever re-imitation happens.
- **Age-dependent plasticity, as the explanation** for E4/E8, is
  refuted. Freezing gives generations a role, but adds no change.
- **Measurement artefact** for E9: refuted.
- New, from E5: **the world must make names fail.** A task where
  talking pays is not enough for relation words. The learner must also
  be able to give a symbol one meaning across situations.

**What each test implies for the next step:**
- **A learner change:** the copy step, not plasticity. A copier that
  refines toward what it heard, or reuses parts of words it knows.
  - First decisive test: E9s with the new copier (does copy 1 keep at
    least half the structure?).
  - Second: re-run E8f's arms (does change become generational?).
- **The task world:** cheap on the text track, so design it there
  first. Next: a world where place names can't work:
  - the fetcher doesn't know where it is (the dark cave);
  - or the landmarks move between episodes.
  - Register "direction words appear with spare symbols" as the test.
- **The human side** (EH1, done 2026-12-16): the words are learnable.
  Human learnability does not need to come first, and the microphone
  port is worth proposing.
- **The stand-in channel:** no test here needed it. Every test ran in
  under 2 hours, so compute is not what's blocking these questions yet.

**Recommendation:**
1. (Done: EH1, learnable.)
2. A learner change to the copy step, judged on E9s and E8f.
3. In parallel, E5b on the text track: a cave-style world where names
   fail, to settle "what world for relations".

**What would change this:**
- If EH1 shows the words can't be learned, put human learnability ahead
  of the learner work. Building on words a person can't learn works
  against priority 4.
- If a part-reusing copier still loses most structure on E9s, the
  problem is in the channel or ear, not the copier. Then reconsider the
  ear, or a validated stand-in.

## E7u: Is the λ = 0 length–frequency pattern caused by frequency?
**Status:** REGISTERED 2026-12-13, before any run (overnight, thanos).

**Why:** E7 found, post hoc, that with no effort cost common objects had
shorter words (ρ = −0.30, all 5 seeds negative). Object index is
also frequency rank there, so anything else tied to object index (for
instance, order of first use: common objects are named first) could
cause it. This control removes the frequency difference and keeps
everything else.

**Design:** E7 at λ = 0, seeds 0–4, with all 20 objects equally frequent
(`--uniform`). ρ is still computed against the E7 rank (object index),
which now carries no frequency.

**Hypothesis:**
- **H7u:** ρ(rank, length) is closer to 0 than in E7 λ 0: uniform ρ
  minus E7 λ 0 ρ > 2 paired SE (seeds 0–4). If supported, frequency
  (through use) is the likely cause. If not, the E7 pattern is not
  evidence of a frequency effect.
- Also reported: uniform ρ itself, mean length and its change over the
  run.

`SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m
experiments.e7_effort --effort 0 --uniform --tag=-uniform` (thanos;
the code change only adds the `--uniform` option).

### E7u results (2026-12-13; `e7/20261213-080918-uniform`, thanos, 231 min; unvalidated ear)
- **H7u SUPPORTED:** with equal frequencies, ρ(rank, length) = −0.01
  (seeds −0.19 to +0.21), vs −0.30 in E7 λ 0; difference +0.28 ± 0.07.
  The E7 pattern comes from frequency, not from object order.
- Words still shorten over the run, and further than in E7: mean length
  3.73 → 2.53 (E7 λ 0: 3.71 → 3.16). With equal frequencies every
  object is used about 1,000 times; in E7 the rarest got about 280.
  This fits shortening driven by how often a word is used.
- Test success 57.7%, communicable 6.6 of 20 (E7 λ 0: 53.3%, 4.8).
- **Together with E7:** with no cost on length and no rule that shortens
  words, more frequently used words become shorter. This is the
  direction of Zipf's law of abbreviation, produced by repeated
  imitation alone. The mechanism is not yet identified; one candidate
  is that imitation picks the babble word that best matches a memory
  full of many speakers' tokens, and shorter words may match such
  mixtures better.

## E9s: Do shared word parts survive imitation?
**Status:** DONE 2026-12-14: parts survive but mostly erode (H9s-a
supported, H9s-b not). Registered 2026-12-14, before any run (thanos). A smoke run
(1 set of 4 words, 1 generation) was checked only for errors; its
numbers were not read. Source-set TopSim (no agents involved) was
computed before registration: structured 0.76–0.85 per seed,
holistic −0.02 to +0.17.

**Why:** in E9, no structure appeared, even where founders built words
by analogy (T0 TopSim ≈ 0). If imitation erases shared parts, no
pressure can build structure, and a bigger E9 (a heard-objects
bottleneck) is pointless until that is fixed. This isolates one copy.

**Design** (`e9s_parts.py`): per seed (0–4), 4 word sets of 16 words for
a 4 colours × 4 shapes world:
- **structured:** word = colour part + shape part, each part 1–3 random
  targets, so words for objects sharing a feature share that part
  exactly;
- **holistic:** a random word per object, same length as its structured
  word.
Each generation, a fresh copier (babble 1,000 × 5 percepts, judge 3; ear
`ear_e6r.txt`; 1–6 targets × 150 ms) imitates each word from 10 tokens
of it, one speaker (as E3m "single"). Generations 2 and 3 copy the
previous copies. Measure: TopSim (as E9) per set, averaged per seed.

**Hypotheses** (generation 1; paired over seeds):
- **H9s-a, parts survive:** structured copies' TopSim exceeds holistic
  copies' by > 2 SE.
- **H9s-b, mostly intact:** structured copies keep at least half the
  source TopSim (mean gen-1 ÷ mean source ≥ 0.5).
- If H9s-a fails, imitation erases parts and E9h should not run as
  planned. If H9s-a holds but H9s-b fails, parts survive but erode.
- Reported: generations 2–3, lengths.

`SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m
experiments.e9s_parts` (10 jobs at once).

### E9s results (2026-12-14; `e9s/20261214-080221`, thanos, 15 min; unvalidated ear)
TopSim, mean over seeds (length in targets):

| words | source | copy 1 | copy 2 | copy 3 |
|---|---|---|---|---|
| structured | +0.795 (4.16) | +0.201 (4.09) | +0.146 (4.02) | +0.110 (3.93) |
| holistic | +0.089 (4.16) | +0.049 (4.13) | +0.052 (4.10) | +0.071 (4.03) |

- **H9s-a SUPPORTED:** copy 1, structured − holistic +0.153 ± 0.030
  (every seed: structured 0.15–0.26, holistic 0.02–0.11).
- **H9s-b NOT SUPPORTED:** copy 1 keeps 0.25 of the source TopSim.
  Three copies leave +0.11, near the holistic level.
- **Why (from the code, not a new test):** a copy is the single babble
  item, of 1,000 random words, whose productions sound most like the
  memory (`imitate` with 0 refinement steps, as in every game since
  E6). The copier cannot reuse a part: two words sharing a part are
  each matched to an unrelated random babble item, and only sound
  similarity carried through that match survives. So shared parts are
  a little better than chance after one copy and fade over three.
- **Consequence:** E9's null result is explained at least in part by
  this. Structure can't build up while each copy keeps about a quarter
  of it. E9h (heard-objects bottleneck) as planned would hit the same
  wall. A learner that can copy by parts (refining toward the memory,
  or reusing pieces of words it already knows) is the next thing to
  test, before any bigger run.

## E9: Do words take on parts when objects share features?
**Status:** DONE 2026-12-14. No structure appeared; H9a, H9b, H9d not
supported, H9c falsified as written (narrowly, by noise). Ear is
unvalidated (as all runs since E6). Registered 2026-12-13, before any full run. Smoke runs (tiny:
200 founding games) checked the code. The random-invention smoke's
summary lines were seen (not a result: test 34–38%, TopSim −0.03 to
−0.05 at that size); the analogy smoke was checked only for errors and
that analogy was used.

**Why:** E8L showed bigger vocabularies strain transmission. In
iterated-learning theory, that strain favours words with reusable parts,
but only if meanings have parts and learners can generalise. Ethan's
priority: larger, more structured languages.

**World** (`e9_features.py`): 16 objects = 4 colours × 4 shapes, equally
frequent. 6 agents, E7 agents at λ 0 (words 1–6 targets × 150 ms, babble
imitation 1,000 × 5, judge 3), ear `ear_e6r.txt`. Founding 4,800 games
(50 hearings per agent per object, as E8).

**How an agent names an object it has never heard named:**
- **random** (E9-1, baseline): a random babble item, as in every earlier
  run.
- **analogy** (E9-2): from words it knows for objects sharing a feature.
  For colour and for shape: if two or more related words are known, the
  longest run of targets two of them share (DTW-aligned, unit distance
  < 0.15); otherwise, or if nothing is shared, one related word whole.
  The two parts are joined in an order the agent has from birth
  (random), and trimmed to 6 targets. With only one feature's relatives,
  its part plus one random target. With none, random babble.
  - Deviation log: a learner ability (analogy), not a rule of the
    language. Borrowed words survive only if others understand and copy
    them. The per-agent order is a modelling choice.

**Conditions** (seeds 0–4, paired):
- thanos: {random, analogy} × {turnover every 240 (quiet 160, 4 full
  turnovers, lifespan 1,440), control (no replacement)}: 20 jobs.
- Mac (E9-tight, overnight): {random, analogy} × turnover every 120
  (quiet 80, 8 full turnovers, lifespan 720): 10 jobs.
- All conditions play 5,760 games after founding.

**Measures** at the end of founding and after each full turnover: test
success, ancestor intelligibility, mean length, and **TopSim**: per
agent, Spearman ρ(number of differing features, DTW distance between the
two words' unit targets) over object pairs, averaged over agents. 0 means
no relation between meaning and form.

**Gate:** founding test success ≥ 40% (chance 6.25%), per invention
rule. Otherwise that rule's hypotheses are not read.

**Hypotheses** (paired SE over 5 seeds; final = after the last
turnover):
- **H9a, analogy gives structure:** final TopSim, analogy minus random,
  both with turnover every 240, > 2 SE.
- **H9b, generations grow it:** with analogy, TopSim change (final − T0)
  is larger with turnover every 240 than in the control, by > 2 SE.
  (Founders also invent by analogy, so some structure exists at T0;
  this asks whether passing the language on adds to it.)
- **H9c, the baseline has none:** with random invention, |final TopSim|
  < 0.05 in both thanos conditions (mean over seeds).
- **H9d, tighter is stronger** (Mac vs thanos, across machines; only
  floating-point differences expected): with analogy, final TopSim with
  turnover every 120 exceeds every 240 by > 2 SE (unpaired).
- Reported: everything per turnover, analogy inventions counted.

Commands: thanos `e9_features --invent random` and `--invent analogy`
(each 10 jobs, run together); Mac `e9_features --invent random|analogy
--conds turnover --every 120 --quiet 80 --turnovers 8 --tag=-tight`.


### E9 results (2026-12-14)
thanos runs took 313 / 345 min (20 jobs together); Mac E9-tight 253 /
281 min. Results in `experiments/results/e9/20261214-*`.

**Gate:** passed for both rules. Founding test success random 68–78%,
analogy 66–81% per seed.

Final TopSim (mean ± SE over 5 seeds):

| invention | every 240 | control | every 120 |
|---|---|---|---|
| random | −0.030 ± 0.026 | +0.053 ± 0.054 | −0.003 ± 0.021 |
| analogy | +0.005 ± 0.025 | +0.002 ± 0.030 | +0.009 ± 0.019 |

- **H9a not supported:** analogy − random, every 240: +0.035 ± 0.032.
- **H9b not supported:** analogy, (final − T0) turnover − control:
  +0.003 ± 0.030.
- **H9c falsified as written:** random every 240 −0.030 (passes), but
  control +0.053 (> 0.05). Its SE is 0.054, so this is noise, not
  structure; the registered rule still fails it.
- **H9d not supported:** every 120 − every 240: +0.005 ± 0.032.

Per turnover (mean over seeds), test / ancestor / TopSim / length:

| run | T0 | final |
|---|---|---|
| random, every 240 | 73.4 / 73.0 / −0.025 / 2.99 | 62.1 / 29.7 / −0.030 / 2.96 |
| random, control | same T0 | 75.5 / 37.9 / +0.053 / 2.98 |
| analogy, every 240 | 72.6 / 72.6 / +0.011 / 3.37 | 62.2 / 25.8 / +0.005 / 3.06 |
| analogy, control | same T0 | 65.5 / 35.3 / +0.002 / 2.79 |
| random, every 120 (T8) | 73.4 / 73.0 / −0.025 / 2.99 | 38.1 / 11.2 / −0.003 / 3.45 |
| analogy, every 120 (T8) | 72.6 / 72.6 / +0.011 / 3.37 | 36.0 / 9.7 / +0.009 / 4.18 |

TopSim stayed within −0.04…+0.07 at every check in every condition.

**Analogy inventions** (counter lives on each agent, so turnover counts
cover only the agents alive at the end, not the whole run; a reporting
limit, found at analysis): control 34–42 per seed (6 agents × 16 objects
= 96 first namings, so about 40% were analogies); every 240, 5–11; every
120, 18–23.

**Reading:**
- Analogy fires mostly at founding. Newborns hear the language for 160
  (or 80) games before speaking, so by then they have heard nearly every
  word and rarely need to invent. The learner ability was there, but the
  bottleneck almost never made anyone use it.
- Where founders did invent by analogy, the parts did not survive: T0
  TopSim was already ~0 with analogy (+0.011). Borrowed parts are
  reshaped by imitation and alignment in later games, like any word.
- At every 120 the language breaks down (test 36–38%, ancestors ~10%),
  as E8L predicted for this vocabulary size; analogy words grow longer
  (3.37 → 4.18) without growing structure: joining whole words, not
  shared parts.
- Next candidates: a bottleneck in what learners *hear* (each newborn
  hears only some objects named before it must speak), so analogy is
  actually needed; and checking whether analogy-built words keep their
  parts across a single copy (an E3m-style test).

## E7b: Does shortening through use stop without blended memories?
**Status:** REGISTERED 2026-12-13, before any run (thanos). A smoke run
checked the code; only its exit status and final line were viewed.

**Why:** E3m showed that copies from blended memories come out shorter.
If that is what shortens words in the game (E7/E7u), removing the blend
inside the game should stop or slow the shortening.

**Design:** E7u exactly (λ 0, 20 equally frequent objects, seeds 0–4),
except one rule: when an agent re-imitates or shifts a word, its target
is only the tokens (of the last 10) that came from the **last speaker**
it heard name that object (`--single-source`). Recognition still uses
the whole memory. E7u is the comparison (same code otherwise, seeds and
machine).
- Side effect: targets hold fewer tokens (about 4 rather than 10 on
  average, with 10 agents). Noted; not controlled.

**Hypothesis:**
- **H7b-len:** final mean word length is longer with single-source
  imitation than in E7u, by > 2 paired SE. Not supported means blending
  is not the main cause in the game.
- Reported: length curve, test success, communicable objects.

`SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m
experiments.e7_effort --effort 0 --uniform --single-source
--tag=-single` About 4 h.

### E7b results (2026-12-13; `e7/20261213-122019-single`, thanos, 235 min; unvalidated ear)

| imitation target | length start → end | final length | test success | communicable |
|---|---|---|---|---|
| whole memory (E7u) | 3.73 → 2.53 | 2.53 | 57.7% | 6.6 |
| last speaker only (E7b) | 3.81 → 2.93 | 2.93 | 45.7% | 3.6 |

- **H7b-len SUPPORTED, narrowly:** words end +0.39 ± 0.19 targets longer
  without blending (2 SE = 0.37). Per seed −0.17 to +0.78; 1 of 5 seeds
  goes the other way.
- **Words still shorten without blending** (3.81 → 2.93), about 70% as
  much as with it. So blending accounts for part of the shortening at
  most. Something else in the game also shortens words. Candidates:
  the shift away after a misunderstanding (it can delete targets), and
  the self-monitoring redraws.
- Single-source imitation also hurts communication (−12 points, 3
  fewer communicable objects). It copies from fewer tokens (about 4),
  so the comparison mixes "no blend" with "less data".
- **Overall (E7, E7u, E3m, E7b):** frequent use shortens words in this
  system. Blended memories are one shown contributor; most of the
  shortening has another cause, not yet identified.

## E3m: Do copies made from a blended memory come out shorter?
**Status:** REGISTERED 2026-12-13, before any run (thanos).

**Why:** E7/E7u found that more frequently used words become shorter
with no length cost. Candidate mechanism: in the game, a hearer's memory
of an object mixes tokens of different speakers' versions of the word,
and imitation (best babble match to that memory) may favour short words
for mixtures. A copy from a single word does not drift in length (E3v).

**Design** (`e3m_blend.py`): per seed (0–4) and condition, a fresh
copier (variable-length babble 1,000 × 5 percepts, judge 3; ear
`ear_e6r.txt`; 1–6 targets × 150 ms) imitates 60 memories of 10 tokens:
- **single:** 10 tokens of a random word A;
- **near blend:** 5 tokens of A, 5 of A′ (A after 2 random nudge, insert
  or delete moves): speakers who nearly agree;
- **far blend:** 5 tokens of A, 5 of an unrelated random word B:
  speakers who don't agree yet.
Source words are the same across conditions within a seed.
Measure: copy length minus mean source length, averaged per seed.

**Hypotheses** (paired over seeds):
- **H3m-far:** far-blend copies are shorter (relative to sources) than
  single copies, by > 2 SE.
- **H3m-near:** the same for near blends.
- If neither holds, blending is not the mechanism, and the use-shortening
  in E7/E7u needs another explanation.

`SEQ_SEG_S=0.15 EAR_FILE=experiments/data/ear_e6r.txt python -u -m
experiments.e3m_blend` (15 jobs at once).

### E3m results (2026-12-13; `e3m/20261213-081957`, thanos, 5 min; unvalidated ear)
Copy length minus mean source length (targets), mean over seeds:

| memory | sources (mean length) | copies | copy − source |
|---|---|---|---|
| single word | 3.49 | 3.46 | −0.03 |
| near blend | 3.49 | 3.29 | −0.20 |
| far blend | 3.37 | 2.90 | −0.47 |

- **H3m-far SUPPORTED:** −0.44 ± 0.09 vs single.
- **H3m-near SUPPORTED:** −0.17 ± 0.01 vs single (all 5 seeds).
- In far blends, the copy is no longer than the shorter source 74% of
  the time: imitation settles on the shorter of two competing words,
  or shorter still.
- **Interpretation:** this is a candidate mechanism for E7/E7u's
  shortening through use. Each re-imitation from a mixed memory trims a
  little (about 0.2 targets when speakers nearly agree). More frequent
  words are re-imitated more often, so they shorten more. It is shown
  for isolated copies here, not yet inside the game. It is also a
  property of this ear and imitation (DTW to a mixture favours shorter
  words), not a claim about human learners.

## E8L: Does a bigger vocabulary survive turnover? (10 objects)
**Status:** REGISTERED 2026-12-13, before any run (Mac).

**Why:** Ethan wants larger languages. E8p/E8b used 5 objects. Does
survival hold with twice the vocabulary, and does the lossless-to-lossy
boundary (between lifespans 900 and 450 at 5 objects) move?

**Design:** E8p with 10 objects and 3,000 founding games (the same
exposures per agent per object as E8p). Seeds 0–3. Conditions:
control; replacement every 150 (quiet 100, 2 turnovers); every 75
(quiet 50, 4 turnovers). All play 1,800 post-founding games.

**Gate:** founding test success ≥ 60% (chance 10%). Otherwise not read.

**Hypotheses** (paired SE over 4 seeds):
- **H8La:** every 150 survives: final test − T0, − 2 SE, > −10 points
  (it did at 5 objects).
- **H8Lb:** every 75 does not survive: final test − T0 + 2 SE < −10
  points (it lost 10.5 points at 5 objects).
- Reported: test and ancestor intelligibility per turnover, and the
  same table as E8b.

Commands (run at the same time, 12 jobs):
`e8_generations --objects 10 --found 3000 --conds turnover control
--every 150 --quiet 100 --turnovers 2 --tag=-L150` and
`e8_generations --objects 10 --found 3000 --conds turnover --every 75
--quiet 50 --turnovers 4 --tag=-L75`. About 3–4 h.

### E8L results (2026-12-13; `e8/20261213-092535-L150`, `-092838-L75`, 112 min; unvalidated ear)
Chance 10%. Means over seeds 0–3; 1,800 games after founding.

| replacement every | lifespan | final test success | founders understand | final − T0 |
|---|---|---|---|---|
| never (control) | – | 89.9% | 74.2% | +0.6 |
| 150 | 900 | 70.5% | 50.3% | −18.8 ± 3.8 |
| 75 | 450 | 46.7% | 23.8% | −42.6 ± 3.3 |

- Gate passed (T0 89.3%).
- **H8La FALSIFIED:** with 10 objects, a 900-game lifespan no longer
  carries the language intact (−18.8 ± 3.8). At 5 objects it lost
  nothing (E8p2).
- **H8Lb SUPPORTED:** 450-game lives lose 42.6 ± 3.3 points (5 objects:
  10.5).
- Run as E8p, H8b also printed: turnover lowers ancestor
  intelligibility vs control by 23.8 ± 5.5 (passes > 2 SE). As in E8b,
  this mostly tracks the loss of coherence.
- **Interpretation:** the lossless-to-lossy boundary moves with
  vocabulary size. Doubling the words halves each newborn's hearings of
  each word per lifetime, and transmission breaks at a longer lifespan.
  A bigger language needs longer-lived (or better-taught) learners. This
  is the learning bottleneck that iterated-learning theory says should
  favour reusable structure, if the world gave words parts worth
  reusing.

### E8L2: Does doubling the lifespan restore it? (registered 2026-12-13, before any run)
**Prediction from E8L:** what matters is hearings per word per lifetime.
So at 10 objects, a 1,800-game lifespan (replacement every 300, quiet
200) should carry the language as a 900-game lifespan did at 5 objects.
- Same 1,800 post-founding games, so only 1 full turnover. Seeds 0–3.
  E8L's control is the comparison.
- **H8L2:** final test − T0, − 2 SE, > −10 points (survives).
`e8_generations --objects 10 --found 3000 --conds turnover --every 300
--quiet 200 --turnovers 1 --tag=-L300` (Mac, about 2 h).

**E8L2 results** (`e8/20261213-101220-L300`, 43 min; unvalidated ear):
final test 86.5% (T0 89.3%), final − T0 = −2.8% ± 2.1% → **H8L2
SUPPORTED**. Founders understand the final population 66.6% (control
74.2%, every 150: 50.3%). Doubling the lifespan restores transmission
at double the vocabulary, consistent with hearings per word per
lifetime being what matters (two vocabulary sizes only; not a
scaling law).

## E8p: Does a language survive when its speakers are replaced? (pilot)
**Status:** REGISTERED 2026-12-12, before any run. One timing run (1
seed, shortened) was made; only its run times were viewed, no scores.

**Why:** watching a language survive and change across generations is
Ethan's top priority (2026-12-12). This is a small, under-an-hour pilot
of that, run on the Mac while E7 runs on thanos.

**Design** (`e8_generations.py`): E6-R2's game and settings (2-target
moving words, babble imitation 1,000 × 5, judge 3, ear `ear_e6r.txt`)
in a small world: 6 agents, 5 objects, objects equally frequent.
1. **Founding:** 1,500 games.
2. **Ancestors:** frozen copies of the founders are kept. They keep
   their memories and ears but stop learning, and are used only as
   listeners.
3. **Turnover** (condition `turnover`): every 150 games the oldest agent
   is replaced by a newborn, with its own babble and an empty memory.
   A newborn only listens for its first 100 games (it is never picked to
   speak), then plays normally. A newborn that must name an object it has
   never heard invents a word, as founders did.
   - 2 full turnovers (12 replacements, 1,800 games): at the end no
     founder or first-generation newborn is left.
4. **Control** (condition `control`): the same 1,800 games, no
   replacement.

Seeds 0–3, paired. Choices made by me (Ethan left them open): the
replacement rate, listening period and world size. They are set for run
time, not from any human data.

**Measured** at the end of founding (T0) and after each full turnover
(T1, T2):
- test success among the current population (as E6);
- **ancestor intelligibility:** frozen founders recognise current
  speakers. This measures drift from the founding language.

**Gate:** founding test success (turnover condition, T0) ≥ 60%.
Otherwise no language formed to survive, and H8a/H8b are not
interpreted.

**Hypotheses** (paired SE over 4 seeds):
- **H8a, it survives:** turnover T2 test success is no more than 10
  points below T0 (mean difference − 2 SE > −10 points).
- **H8b, generations change it:** ancestor intelligibility at T2 is
  lower with turnover than in the control by > 2 SE.
- Reported: success curves, test and ancestor intelligibility at T0,
  T1 and T2 for both conditions.

Expected run time 45–60 min on the Mac (8 jobs at once).

`EAR_FILE=experiments/data/ear_e6r.txt python -u -m
experiments.e8_generations`

### E8p results (2026-12-12; `e8/20261212-220803`, 51 min; unvalidated ear)
Chance is 20% (5 objects). Means over 4 seeds.

| | T0 (founders) | T1 (1 turnover) | T2 (2 turnovers) |
|---|---|---|---|
| turnover: test success | 96.6% | 94.7% | 94.5% |
| turnover: ancestors understand | 96.8% | 86.9% | **72.9%** |
| control: test success | 96.6% | 99.6% | 99.4% |
| control: ancestors understand | 96.8% | 88.6% | **81.2%** |

- **Gate passed** (96.6%).
- **H8a SUPPORTED:** the language survives two complete replacements of
  its speakers. T2 − T0 = −2.1% ± 2.3%. Newborns cost a few points
  during play (last 300 games: 87–92% with turnover vs 96–100% in the
  control).
- **H8b FALSIFIED:** turnover lowers ancestor intelligibility by
  −8.4% ± 9.6% vs control, not > 2 SE. The seeds disagree widely: with
  turnover, ancestors understand 42% (seed 3) to 94% (seed 2) at T2.
  Four seeds are too few to separate an effect this size from the
  seed-to-seed spread.
- **Not predicted:** the language drifts **without** any turnover.
  Founders frozen at T0 understand the unchanged population only 81% of
  the time 1,800 games later (75–95% by seed), while that population
  understands itself at 99%. Words keep moving through re-imitation and
  the shift away from confusions, and the speakers move together.
  This is language change from use alone.
- **Interpretation:** in this world, transmission across generations is
  not the bottleneck; the language passes to newborns intact enough to
  keep working. Whether turnover speeds up change beyond what use alone
  causes is open: it needs more seeds or longer runs.

## E8p2: Does turnover speed up drift? (4 more seeds)
**Status:** REGISTERED 2026-12-12, before any run. **Disclosure:** the
E8p results for seeds 0–3 are already known (H8b −8.4% ± 9.6%).

**Design:** E8p unchanged, seeds 4–7 (`--seed0 4`). The only code change
records every agent's words at T0, T1 and T2 (no effect on randomness),
so founders' and descendants' words can be rendered.

**Hypotheses** (re-tested on all 8 seeds, 0–7, pooled):
- **H8b:** ancestor intelligibility at T2 is lower with turnover than in
  the control by > 2 paired SE.
- **H8a:** turnover T2 test success is no more than 10 points below T0
  (mean − 2 SE > −10 points).
- Seeds 4–7 alone are also reported. The pooled test is the one read.
- Gate as E8p, applied to the pooled T0.

**Listening (after the run):** for the new seed with the lowest and the
one with the highest turnover ancestor intelligibility at T2, a file
plays each object's founder word, then its T2 word.

### E8p2 results (2026-12-12; `e8/20261212-231055-s4-7`, 51 min; unvalidated ear)
Seeds 4–7 alone: T0 93.2%; turnover T2 test 95.1%, ancestors 74.3%;
control T2 test 99.2%, ancestors 78.4%.

**Pooled, seeds 0–7** (the registered test):

| | T0 | T1 | T2 |
|---|---|---|---|
| turnover: test success | 94.9% | 94.0% | 94.8% |
| turnover: ancestors understand | 95.0% | 83.6% | **73.6%** |
| control: test success | 94.9% | 99.2% | 99.3% |
| control: ancestors understand | 95.0% | 86.4% | **79.8%** |

- Gate passed (94.9%).
- **H8a SUPPORTED:** T2 − T0 = −0.1% ± 2.3%. The language survives two
  complete replacements of its speakers.
- **H8b FALSIFIED:** turnover − control ancestor intelligibility at T2 =
  −6.3% ± 5.1%. Turnover was lower in 6 of 8 seeds, but the effect is
  not separable from seed-to-seed spread. If turnover speeds drift
  here, the effect is small next to drift from use alone (−15 points
  over the same games in the control).
- **Conclusion:** in this small world, most change comes from use, not
  from generations. Newborns learn the current language well enough
  that replacing every speaker barely matters.
- Listening files (turnover; typical word per object at T0, T1, T2):
  `listen-turnover-seed5.wav` (most drift of the new seeds, ancestors
  69%) and `listen-turnover-seed7.wav` (least, 84%).

## E8b: Do shorter lives make the language drift faster, or break it?
**Status:** REGISTERED 2026-12-12, before any run (overnight).

**Why:** E8p/E8p2 found that turnover adds little drift beyond use,
because newborns learn the current language almost perfectly. In
iterated-learning work, change comes from a learning bottleneck: little
data per learner. Shorter lives are the simplest such bottleneck here.
Each newborn hears less before speaking and has less time to settle
before it is replaced.

**Design:** E8p unchanged except the replacement interval ("every") and
listening period (2/3 of the interval), with turnovers set so every
condition plays the same 1,800 post-founding games:

| every | quiet | full turnovers | agent lifespan (games) |
|---|---|---|---|
| 150 (E8p/E8p2, reused) | 100 | 2 | 900 |
| 75 | 50 | 4 | 450 |
| 50 | 33 | 6 | 300 |
| 25 | 17 | 12 | 150 |
| control (E8p/E8p2, reused) | – | 0 | – |

Seeds 0–7. Reused runs come from the same code (the later word-saving
change doesn't touch randomness), seeds and machine.

**Hypotheses** (`e8b_analysis.py`, written before the run; measured at
the end, 1,800 games after founding; paired SE over 8 seeds):
- **H8c:** with every 25, ancestor intelligibility is below the control
  by > 2 SE.
- **H8d, dose:** the per-seed Spearman ρ(interval, ancestor
  intelligibility) over 150/75/50/25 is positive on average by > 2 SE.
  In words: the shorter the lives, the further the language drifts.
- **H8e, survival** (per interval): final test success minus T0, minus
  2 SE, is above −10 points. No prediction is made about where it breaks.

Run: `scratchpad/chain_e8b.sh` (three invocations of
`e8_generations --conds turnover --seeds 8 --procs 8 --every E --quiet Q
--turnovers T --tag=-lifeE`, then `e8b_analysis`). About 4–5 h.

### E8b results (2026-12-13; `e8/*-life75`, `-life50`, `-life25`, 227 min; unvalidated ear)
Chance is 20%. Means over seeds 0–7, 1,800 games after founding (T0 test
success 94.9% everywhere).

| replacement every | lifespan | final test success | founders understand | test − ancestors |
|---|---|---|---|---|
| never (control) | – | 99.3% | 79.8% | 19.5 |
| 150 | 900 | 94.8% | 73.6% | 21.2 |
| 75 | 450 | 84.4% | 62.3% | 22.1 |
| 50 | 300 | 67.0% | 41.6% | 25.4 |
| 25 | 150 | 43.5% | 25.7% | 17.8 |

- **H8c SUPPORTED:** every 25 vs control, ancestors −54.1% ± 6.9%.
- **H8d SUPPORTED:** ρ(interval, ancestor intelligibility) +0.77 ± 0.12.
- **H8e: the language does not survive** any of the shorter lifespans
  (final − T0: −10.5% ± 3.5% at 75, −27.9% ± 2.8% at 50, −51.4% ± 4.0%
  at 25). It degrades, but it doesn't vanish. At every 25, success
  falls over the first 4 turnovers and then holds at about 38–47% (twice
  chance) for the last 8. That is a stable, impoverished language.
- **Caveat (post hoc, important):** H8c and H8d were meant to measure
  drift, but ancestor intelligibility also falls when the population
  stops understanding itself. The last column shows the gap between the
  two stays at 18–25 points in every condition. So shorter lives
  mainly **break** the language. They do not, by this measure, make an
  intact language change faster. Separating drift from breakdown needs
  a measure that doesn't depend on coherence (e.g. word movement in
  articulation space among objects still communicable).
- **Interpretation:** lifespan is a strong dial. Between lifespans of 900 and
  450 games, transmission goes from almost lossless to clearly lossy.
  The lossy regime settles into a smaller working vocabulary rather than
  collapsing, which is where a learning bottleneck could start to favour
  easier-to-learn (more structured) words, if the world offered any.

## E6: When words can move, do they reuse parts, and do more words fit?
**Status:** ON HOLD (2026-12-11), after a design review. It stacked
untested pieces:
- an unmeasured capacity gain;
- an ear unchecked on Pink Trombone movements and closures;
- untested movement imitation;
- an unchecked swap of the ear inside the naming game;
- a new shift rule.

Prerequisites, in order:
1. E0f (capacity of moving sounds).
2. A movement-copying check (E3 revived).
3. An E1 H1b re-run under the E0e ear (backward compatibility).

Lip closure is dropped from the first version until the ear is checked
on closures.

**Position relative to prior work:**
- Zuidema & de Boer 2009 got *superficial combinatoriality* (words
  sharing parts) from confusability alone. Their setup was an abstract
  space, lockstep distance, global hill-climbing and no meanings. At
  high noise, words overlapped instead.
- Worgan 2010 had real audio and 2–4-target utterances, but no meanings,
  noise or success measure, and found no auditory convergence.
- Neither asked whether a **naming game with real audio, a
  human-calibrated time-aware ear (E0e) and everyday noise** produces
  reusable parts. Neither asked whether movement **lifts the ~9-word
  ceiling** that held vowels hit (E1-A4 H1c).
- Their stretching argument depends on lockstep alignment. Our DTW ear
  could absorb or reward stretching; that is untested.

**Evidence for the word format** (literature check, 2026-12-11):
- Movement as a short sequence of articulatory targets reached by
  smooth dynamics (Elija: "a sequence of articulatory targets", up to
  three sub-patterns, Howard & Messum 2014; target approximation,
  Prom-on et al. 2009/2013).
- Imitation as babbling plus local accept-if-better search on acoustic
  error (Prom-on, Birkholz & Xu 2013). About 10³ babbles in comparable
  models.
- Syllables about 150–200 ms (Switchboard median 167 ms, Greenberg et
  al. 1996; 6.63 syllables/s, Coupé et al. 2019).
- Conversational words are mostly monosyllabic (Switchboard;
  unverified quote).

**Proposed design** (E1-A4 social rules: naming game, screening, shift
away after a misunderstanding; 10 agents; +5 dB SSN):
- **Word:** 3 articulatory targets (tongue position, tongue height,
  lips, velum), 150 ms each, 450 ms total, all words equal length (as
  Z&dB). Transitions come from the synthesizer's own tract movement
  dynamics.
  - A held vowel (3 identical targets) remains possible, so reuse of
    parts is a choice, not built in (Z&dB's critique of Oudeyer).
- **Lip closure allowed** inside words: lips range down to closed.
  Held words kept lips open only because a held closure is silent; a
  brief closure gives a stop-like gap and release. This removes an
  artificial restriction rather than adding one. No tongue-tip
  closures or frication: not available in our synth port.
- **Ear:** E0e (σ_frame 8.03 dB, DTW, 5-nearest exemplars over each
  object's 40-token memory). The learned whitener is as in E0e.
- **Imitation:** nearest babble item (200 three-target babbles, each
  heard 5×), then local accept-if-better search on DTW distance to the
  object's memory. To be timed.
  - It runs when a word is adopted, and again every M new tokens, not
    after every token, for cost. M is to be fixed by the timing test.
- **Shift-away rule, adapted:** after a misunderstanding (o heard as
  o′), the speaker's next imitation of o maximizes
  [−d(w, memory o) + λ·d(w, memory o′)], with λ growing by a fixed step
  per misunderstanding. This is the sequence version of E1-A4's offset;
  the exact form is to be fixed before registration.
- **Conditions:** 20 objects, *moving* vs *held-only* (3 targets forced
  identical; same code), paired seeds.
  - Secondary: 9 objects (Z&dB's main size), and 4 objects as their
    null.

**Proposed hypotheses:**
- **H6a (capacity):** with 20 objects, test success with moving words
  exceeds held-only by > 2 SE (paired). For context, held vowels gave
  45% in E1-A4.
- **H6b (reuse):** final vocabularies show reuse of parts beyond chance.
  Z&dB phonemicity log10(E/C) on the agents' target sequences exceeds
  matched random vocabularies (KS p < 0.05). Also reported on ear
  trajectories resampled to fixed length, and as φ = words per
  building block.
- **H6c (secondary):** reported against Z&dB's hand-built references
  (0.50 / 0.83 / 0.93).
- Later, not now: a noise sweep (their overlap-vs-stretch prediction)
  and a lockstep-vs-DTW ablation.

**Open before registration:**
- *Compute:* DTW recognition against 20 × 40 exemplars plus local-search
  imitation is far heavier than E1. The timing test decides games,
  seeds and M; anything over ~1 h gets cut before registering.
- *Not added:* effort cost (Worgan's Hill-muscle model). No evidence
  yet that we need it.

## E2: Does noise push words apart?
**Status:** absorbed into E1 (2026-12-11), not to be run separately.
In E1, noise alone did *not* push words apart (E1-A2, E1-A3; the
imitation-chain and continuous-imitation checks). A shift away from
confused words after misunderstandings did (E1-A4).

- **H2:** With channel noise, and with failing words being replaced, the
  acoustic separation between words for *different* objects grows over
  time.
- **Control:** no noise, or no replacement. Separation should stay at the
  level of the random initial words.

## E3: Can agents imitate, and does imitation spread words?
**Status:** largely absorbed into E1 (2026-12-11). Babble-based
imitation is part of every E1 design, and its accuracy was measured
(about 1 d′ error with 200 items; chains stable over 30 steps). A warm
start was not compared; reopen only if a later experiment needs it.

- **H3a:** Imitation accuracy rises with the amount of babbling. Compare
  self-babbling against a Samuel warm start.
- **H3b:** A population that imitates converges faster, and with fewer
  competing forms, than E1's population that only stores and reuses its
  own words.

## E4: Do words drift without communication breaking?
**Status:** pre-registered 2026-12-11, after review by the user and a
timing smoke test (1 seed, 1 generation, 1,000-game gen 0; not a
result). Code: `experiments/e4_drift.py`.

**Question:** when agents are replaced by newborns who learn from a
limited sample of adult speech, do words change across generations
while communication keeps working?

**Evidence used (literature check, 2026-12-11):**
- *Human drift rate.* Harrington, Palethorpe & Watson 2000 (*JIPA*
  30:63, doi:10.1017/s0025100300006666): one adult's vowels moved
  70–135 Hz F2 over ~30 years, ≈ **0.3–0.6 bark per generation** (our
  conversion). Younger speakers were further along. This is an
  actively shifting vowel; most vowels move less.
- *Word replacement:* ≈ 0.4–0.9% of words per 25-year generation
  (Pagel et al. 2013, *PNAS* 110:8471; our conversion).
- *Turnover and stability:* in de Boer 1999/2000 (*J Phonetics*
  28:441), vowel systems survive full population replacement "provided
  that the replacement rate is not too high". In Kirby et al. 2015
  (*Cognition* 141:87), "the language changes relatively little" in a
  closed group without naive learners.
- *Bottleneck:* the lab convention is learners seeing about half of the
  material (Kirby, Cornish & Smith 2008, *PNAS*: 14 of 27). Real
  per-word exposure counts for children could **not** be verified
  (children hear ~12,300 adult words a day, Gilkerson et al. 2017). The
  bottleneck below is a declared design choice.
- *Counter-expectation:* in human whistle-language chains, signals did
  *not* become more dispersed over generations (Verhoef 2013/2014).

**Design (E1-A4 rules throughout, 10 agents, 5 objects, +5 dB):**
- **Generation 0:** an E1-A4 population after 10,000 games.
- **Turnover:** every **R = 300** games, the oldest agent leaves and a
  newborn joins. 10 replacements = one generation. **6 generations.**
- **Newborn:**
  - It builds its own babble self-model (as in E1).
  - In a *listening period* it overhears every game (stores the
    speaker's token with the revealed object) without playing, until
    it holds **B** tokens of every object. Then it joins as a regular
    agent.
  - It never invents a word for an object it has heard.
- **Conditions:**
  - **bottleneck:** B = 10 (a quarter of the 40-token memory, close to
    the lab "half or less" convention).
  - **full exposure:** B = 40 (a full memory).
  - **no turnover:** no replacements, same number of games. This is
    the closed group of Kirby et al. 2015.
- **Seeds 50–55** (6; fresh), all conditions paired by seed.
- **Drift measure:**
  - Each object's *population word* is the median F1/F2 (bark) over
    agents' words, from clean renders. Readings with F1 > 9 bark are
    excluded as tracker misreads.
  - Drift(g) is the bark distance of the population word from
    generation 0. Rate is the mean distance between consecutive
    generations.
- **Logging for the etymology:** at every replacement, each agent's
  word per object and the speakers whose tokens filled the newborn's
  memory. From these, output a per-object word tree across
  generations.

**Hypotheses:**
- **H4a (transmission causes drift):** after 6 generations, mean drift
  in *bottleneck* exceeds *no turnover* by > 2 SE (paired by seed).
- **H4b (the bottleneck matters):** mean drift in *bottleneck* exceeds
  *full exposure* by > 2 SE (paired).
- **H4c (communication survives):** in *bottleneck*, seed-mean test
  success is ≥ **70%** at the end of every generation.
- **H4d (secondary; human-like rate):** median per-generation drift in
  *bottleneck* is ≤ **0.6 bark**, no faster than the fastest documented
  human shift.

**Falsified if** H4a, H4b or H4c fails. H4d is secondary: reported, but
it doesn't falsify E4.

**Cost:** the smoke test gave about 2 min per generation per turnover
job, and about 4 min to build each generation 0. The full run is
estimated at ~45 min on the M1, so 6 generations stay.

**Implementation details fixed at registration:**
- The next newborn is created R games after the previous one was
  created, or when it joins, if later.
- A newborn overhears through its own ear (an independent noise draw).
- 'none' plays 6 × 3,000 games.
- Test success is measured at the end of every generation, with
  learning frozen (E1 `test`).
- Generation 0 is built once per seed and shared exactly by all three
  conditions.

**E4 results (2026-12-11).** Seeds 50–55. 48 min.

| condition | drift after 6 generations (bark), mean | per seed | median step per generation | final test |
|---|---|---|---|---|
| bottleneck (B = 10) | 1.21 | 1.99, 1.62, 0.55, 0.86, 1.12, 1.11 | 0.36 | 89.0% |
| full exposure (B = 40) | 1.35 | 2.35, 1.57, 0.65, 1.09, 1.20, 1.22 | 0.40 | 88.5% |
| no turnover | 0.85 | 0.45, 1.59, 0.69, 0.25, 1.67, 0.46 | 0.25 | 90.6% |

- **H4a FALSIFIED:** bottleneck − none = +0.36 ± 0.30 bark (needed
  > 2 SE).
- **H4b FALSIFIED:** bottleneck − full = −0.14 ± 0.06. The bottleneck
  drifted slightly *less*, consistently.
- **H4c SUPPORTED:** success per generation 86–89%, all ≥ 70%.
- **H4d SUPPORTED (secondary):** 0.36 bark per generation, inside the
  human range for an actively shifting vowel (0.3–0.6).
- **E4 is falsified.** Words do drift at a human-like rate, and
  communication survives. But the drift is not caused by generational
  transmission: a closed population drifts nearly as much.
- **Checks:** games were equal across conditions (18,000 per job), so
  generation length is not a confound. Listening periods were a median
  of 67 games (B = 10) vs 235 (B = 40). Logging omission: one newborn
  that joined at the very end of a 'full' run has no lineage entry
  (359 of 360).
- **Likely reason (unregistered):**
  - Every agent keeps a FIFO memory of the last 40 tokens per object
    and re-imitates continuously. Adults are therefore perpetual
    learners: an agent's knowledge is fully refreshed every 40 tokens,
    far faster than one lifetime (~3,000 games).
  - Turnover adds little on top. The listening period is dwarfed by
    the newborn's lifelong learning, so B hardly matters.
  - In de Boer's and Kirby's terms there is no real "generation" in
    the learning sense.
  - Humans differ: Harrington et al. 2000 found adults do shift, but
    younger speakers were further along. That suggests reduced adult
    plasticity. Not yet modelled, and **not to be added before
    something shows we need it.**
- **Measurement caveat:** the 'none' drift (0.25 bark per generation)
  includes measurement noise in the population-word estimate (median
  of discrete repertoire items; formant tracker). Its size is not
  estimated.

**E4 family-tree view (2026-12-11; `e4_tree.py`, exploratory, from
the saved logs).**
- The tree page shows each object's population word across generations,
  and each newborn placed at its own version of the word, linked to the
  speaker it heard most.
- **Observation: competing variants and replacement.**
  - In bottleneck seed 50, object 3 starts with two variants: a back
    /u/-like form (F2 ≈ 7 bark, 7 agents) and a front /i/-like form
    (F2 ≈ 14, 3 agents).
  - Over generations the front form takes over: 7 → 4 → 3 → 3 → 1 → 1
    → 1 agents keep the back form. In this seed, success stays 75–85%
    throughout.
  - This is variant competition ending in a near-replacement, not
    gradual drift.
- **Consequence for E4's drift measure:** the median over agents jumps
  when the majority flips (here 7.1 → 13.1 bark F2 in one generation).
  E4's drift numbers therefore mix gradual drift with variant
  replacement. A future measure should track variants separately, e.g.
  by clustering agents' words per object.
- Not yet checked: how common such variant competition is across seeds
  and conditions.

**E4 variant count (2026-12-11; `e4_variants.py`, exploratory,
post hoc, from the saved logs).**
- **Method:** each object's words at each generation are grouped into
  variants by single-linkage clustering (main threshold 1.5 bark;
  sensitivity 1.0 and 2.0). Variants are followed across generations by
  nearest centroid.

| at 1.5 bark | ≥ 2 variants (share of object-generations) | majority flips per step | gen-0 majority replaced by gen 6 | gradual drift of majority (median step) |
|---|---|---|---|---|
| bottleneck | 33% | 3.9% | 3 of 30 | 0.30 bark |
| full | 32% | 3.3% | 7 of 30 | 0.30 bark |
| none | 35% | 2.3% | 2 of 29 | 0.14 bark |

- **Variation is everywhere:** about a third of words have competing
  variants at any time, in every condition, including a closed
  population. This doesn't depend on the threshold (30–46%).
- **Replacements:** 7–23% of words over 6 generations at 1.5 bark,
  strongly threshold-dependent (1.0 bark: 14–40%; 2.0 bark: 10–14%).
  No reliable difference between conditions.
  - Roughly 1–4% per generation, against 0.4–0.9% for human words
    generally (Pagel et al. 2013). Faster than humans, but the right
    order of magnitude.
- **Gradual drift, with replacements separated out, is about doubled
  by turnover:**
  - bottleneck − none: +0.165 ± 0.019 bark/generation (6/6 seeds);
    full − none: +0.179 ± 0.037 (6/6).
  - bottleneck − full: −0.01 ± 0.04, so bottleneck size doesn't matter.
  - Stable across thresholds (0.27–0.30 vs 0.13–0.14).
  - **Post hoc:** this suggests E4's registered drift measure, which
    mixed gradual drift with variant flips, hid a real turnover effect
    on gradual drift. It is a hypothesis to register and test on fresh
    seeds, not a result. It does not rescue H4a.
- In absolute terms, turnover-driven gradual drift (~0.30 bark per
  generation) sits at the low end of the human actively-shifting range
  (0.3–0.6).

**Microphone demo, first session (2026-12-11; `mic_demo.py`,
exploratory).**
- **Setup:** population seed 60 (E1-A4 rules, 10 agents, 5 objects;
  trained in 2.2 min; agents' own test 92%). Ethan played without "teach"
  and without room noise when speaking. The first 3 speak entries and 1
  quiz entry in the log were the Klatt test inputs and are excluded.
- **Agents understanding Ethan** (scored attempts): circle 9/20 agent
  votes, square 5/70, triangle 13/20, star 17/40, diamond 19/140.
  Overall ≈ 22% of votes (chance 20%). Unscored attempts were mostly
  heard as triangle or circle. Some attempts got through (star 9/10,
  diamond 8/10 once), but not reliably.
- **Ethan understanding agents:** 12/24 (chance 20%); 4/10 in quiet,
  8/14 with noise.
  - By word: circle 5/5, triangle 4/8, star 1/1, square 1/6,
    diamond 1/4.
  - Square and diamond were confused with each other and with star. They
    are also the agents' own weakest pair (square 85%).
- **Formants** (rough; small n; tracker on a real voice):
  - The agents' words sit at higher F2 than Ethan's (circle F2 ≈ 15.4
    bark; Ethan's attempts span 10.8–13.4).
  - Square, triangle and diamond are all in the /ɪ/ region, about 1 bark
    apart.
  - Ethan's attempts for different objects overlapped heavily.
- **Ethan's pitch was 135–146 Hz,** close to the agents' fixed 140 Hz.
- **Interpretation:**
  - Ethan learned the most distinct word (circle) quickly.
  - The agents could barely understand a human voice: they have only
    ever heard their own vocal tract and have no speaker normalization.
    Humans routinely normalize across speakers; the literature has not
    been checked here.
  - Whether agents adapt when taught ("teach") is untested.

**Microphone demo, second session: teaching (2026-12-11,
exploratory).**
- Ethan taught the group (circle 15 tokens, square 8, triangle 6, star
  8, diamond 5), interleaved with untaught, scored attempts.
- **Agents understanding Ethan rose from 21% of votes (63/300, before
  any teaching) to 71% (589/830, untaught attempts after teaching).**
  - By object, after: circle 61%, square 71%, triangle 73%, star 92%,
    diamond 70%.
  - Teaching a word got through almost at once: the first teach tokens
    already drew 6–9 of 10 votes for circle. Teaching one object
    sometimes hurt another (after diamond was taught, circle attempts
    drew diamond votes).
- **The cost to the group** (test with the population saved after the
  session): agents understand each other **85.8%** vs 91.6% before.
  Diamond fell 88% → 76%; others dropped by 0–6 points.
- **The agents' own words barely moved** (0.01–0.68 bark). They adapted
  their *listening* (human tokens now share their 40-token memories)
  rather than their pronunciation.
- **Interpretation:**
  - A few examples per word let agents learn a human accent, at a
    modest cost to understanding each other. Categories widen when two
    "voices" share one memory.
  - Ethan, in turn, learned some of their words by ear.
  - This is the "I join in" milestone in miniature: a human learned
    some words and got understood, after teaching. Exploratory, one
    person, one population.

## E5: Does the task make talking pay off? (text track)
**Status:** drafted; registered and superseded 2026-12-14 (see "Four tests", E5).

- **H5:** In a hidden-information task (one agent sees where the food is,
  the other must fetch it), agents with a discrete-symbol channel beat
  agents with a muted channel.
- **Also measure:** positive signaling and positive listening.
- **Falsified if** there is no gap. That means the task gives agents no
  reason to talk, so redesign it.
