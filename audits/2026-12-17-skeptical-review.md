# Skeptical review, 2026-12-17

Requested by Ethan ("put a real skeptical lens against what we've been
building"). The review was done by an independent agent. It read VISION.md,
EXPERIMENTS.md, both literature reports, the audits and the git log, but did
not see the coordinating agent's own assessment. This file summarises the
review; the full text is in the session transcript.

## Verdict
A well-documented exploratory build that has not yet produced a research
finding. Roughly 50 registered experiments in 8 days. Most rediscover
known results, test the project's own plumbing, or report effects that
depend on parameters the experimenter chose. The bookkeeping is honest, but
honest bookkeeping of predictable or fragile results is not substance. No
positive result has been shown to depend on the vocal-tract channel.

## Main points
- **Engineering is the real asset:** a Pink Trombone population, a DTW ear,
  babble imitation, the microphone loop, and the registration discipline.
- **Results, assessed one by one:**
  - E11 is large and clean but expected (a positive control).
  - E5b/E10 is close to true by construction (the registration says the
    world nearly forces direction words). Kajić et al. 2020 is near prior
    work.
  - E7's brevity did not survive (E14).
  - EH1/EM1: n = 1, and the subject is the owner. The words were
    hand-picked and partly separable by length. EM1's p = 0.07.
  - **Net: zero findings that are both adequately controlled and not
    already known.**
- **Novelty is weaker than claimed:**
  - Worgan (2010) already ran a population with a waveguide vocal tract
    and real audio.
  - Eloff et al. (2021) used a waveform channel in a referential game.
  - de Boer, Oudeyer and Moulin-Frier used articulatory models.
  - E10's "sound" channel is a confusion table over 25 slots, in effect a
    noisy symbol channel. Nothing in E5–E16 is shown to need waveforms.
- **Rigor:**
  - The ear failed its own validation (E0i) and was calibrated on the
    owner's ABX data.
  - Many key parameters were chosen by hand, with no sensitivity
    analysis.
  - 3–10 seeds, with no correction across about 50 experiments.
  - Several conclusions are post hoc and carry the narrative.
- **Process:**
  - The literature was checked late (12-17), after E9, E13 and E8f/n,
    which it predicted.
  - A recurring pattern: add a world pressure to a learner that cannot
    respond, get a null, diagnose, add another pressure.
  - Fallbacks are relabelled as "logged assumptions".
  - "NEW as far as searched" rests on thin searches.

## Paths to substance (from the review)
1. **Prove the channel matters, or drop the claim.** Run key experiments
   with three channels: full audio, a symbol channel with the same
   confusion matrix, and a noiseless symbol channel. Needs a validated
   surrogate, 20+ seeds and parameter-sensitivity sweeps.
2. **A proper human-learnability study.** 20–40 naive participants, words
   sampled at random, length-matched foils. Compare evolved words with
   babble. Test whether the agents' confusions predict human confusions.
   This is the clearest open question.
3. **Regular sound change with known ground truth, plus reconstruction
   tools (E16 onward).** Needs a stable inventory, or openly accepted
   built-in categories framed as a testbed. Months of work.
4. **Accept it as a personal exploratory and creative project.** Stop
   registration rituals for questions the literature already answers,
   build the demo (lineages, tribes, human joins), and claim no novelty.
   This is what the project currently is.
