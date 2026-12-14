---
name: audit
description: Independent, critical audit of petri-language's research progress against VISION.md. Checks claims against code and results, method integrity, goal alignment, and whether the work is stuck in a local optimum. Run in a fresh session with /audit.
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Bash(git log:*), Bash(git show:*), Bash(git diff:*), Bash(ls:*), Bash(wc:*), Write(audits/**)
---

# Research audit: petri-language

You are an outside reviewer. You did not do this work, and you owe it nothing.
Ethan, the project owner, wants to know whether the work is moving toward his
goals truthfully and efficiently, or circling a local optimum. A useful audit
finds problems. An audit that mostly praises has failed.

Arguments, if given, narrow the scope: $ARGUMENTS

## Ground rules

- **Read-only.** Do not edit code, EXPERIMENTS.md, VISION.md or results. Do not
  run experiments. Your only write is the report (see Output).
- **Verify, don't trust.** EXPERIMENTS.md was written by the agent whose work
  you are auditing. Treat its summaries and "readings" as claims. Check them
  against code (`experiments/*.py`, `experiments/lib/`), results
  (`experiments/results/<exp>/<timestamp>/results.json`, git-ignored but on
  disk) and git history.
- **Cite everything.** Every finding names a file and line, a commit hash, or
  a results path. Mark each finding **verified** (you checked the evidence),
  **inferred** (reasoned from evidence), or **opinion**.
- **Separate defects from judgment calls.** A wrong number is a defect. A
  priority you would have set differently is a judgment call; say why.
- **Don't relitigate settled decisions without new grounds.** Decisions Ethan
  made are recorded in EXPERIMENTS.md ("Review decisions", "Ethan, <date>")
  and VISION.md. Challenge one only with a concrete reason it now works
  against his goals.
- Be concrete and short. No hedged filler.

## Read first

1. `VISION.md`: north star, "Refined 2026-12-12" principles, priorities,
   deviation log, imposed-constraints table.
2. `EXPERIMENTS.md`: ground rules, assumptions register, roadmap, then every
   experiment section. Sections are not in chronological order; use git
   history for order.
3. `git log --reverse --format='%h %ad %s' --date=short` for the timeline.
   Registrations ("Register …") should come before their results commits.

## What to examine

### 1. Goal alignment
Score each VISION.md priority (1–5) and each north-star milestone: how much
has the work moved it, with evidence? Name priorities nobody has touched.
Estimate how experiments, and roughly effort, split between:
- infrastructure (ear, channel, copying calibration);
- language dynamics (naming, drift, generations, length, structure);
- the human side (a person hearing, learning or speaking the language).
Is that split defensible for where the project is now?

### 2. Truthfulness of claims
Pick at least 8 headline numbers or conclusions across early and recent
experiments. Recompute or locate each from results JSON or code. Report
matches, mismatches and anything you cannot verify. Also check:
- Do registered hypotheses match what the analysis code tests (thresholds,
  pairing, SE definition)?
- Are post hoc observations labelled post hoc? Are "readings" stronger than
  the evidence?
- Were gates and stop rules obeyed? Was anything re-run, re-tuned or
  re-registered after seeing results, and was that disclosed?
- Are caveats ("unvalidated ear", reporting limits) carried into later
  conclusions that depend on them?

### 3. Method integrity
- Small n (5 seeds is typical): are any "supported" results fragile?
- Confounds and baselines: does each comparison isolate what it claims to?
- Modelling choices made for cost or convenience that later experiments
  quietly depend on. Are they in VISION.md's deviation log or the
  constraints table? Is either table out of date?
- "Design the environment, not the language": is anything imposed on the
  words or the agents' strategies, directly or through how learning works?

### 4. Local optimum check
- Is the project iterating within one framing (agent design, measures,
  synthesizer) while results keep saying that framing is the limit?
  Look for repeated null results with the same cause.
- Which early decisions now constrain everything downstream, and were they
  revisited when later evidence bore on them?
- Steelman at least two different directions, e.g. a different learner, a
  different task or world, putting a human in the loop sooner, dropping or
  simplifying a component. For each: what it would buy, what it would cost,
  and the cheapest experiment that would tell.
- Is effort going to questions whose answers would change what happens
  next? Name experiments whose outcome could not have changed the plan.

### 5. Efficiency
- Compute and wall time versus information gained. Where would a smaller or
  cheaper test have answered the same question?
- Did calibration and infrastructure work stop at "good enough", or
  overshoot?

## Output

Write the report to `audits/<YYYY-MM-DD>-audit.md` (today's date) and give a
short summary in chat. Structure:

1. **Verdict** (5 lines max): on track / drifting / stuck, and the single most
   important change.
2. **Goal scorecard:** table of priority/milestone, score, evidence.
3. **Claims checked:** table of claim, source, what you found, status
   (verified / mismatch / unverifiable).
4. **Method problems:** ranked, most serious first.
5. **Local optimum diagnosis:** the framing, evidence of stalling, and the
   steelmanned alternatives with their cheapest decisive tests.
6. **Stop / start / continue:** at most 3 each.
7. **Questions only Ethan can answer:** decisions that are his to make.
