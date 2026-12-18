# Emergent communication about internal states; spoken/acoustic channels and humans in the loop

Notes compiled 2026-12-17 from about 17 tool calls (web search plus fetches of primary arXiv pages).
Tags: **[checked]** means I read it on a primary page or abstract during this session. **[snippet]** means it came from a search-result summary and is plausible but I did not read the primary text. **[memory]** means it comes from prior knowledge, was not verified this session, and should be checked before anyone cites it.

---

## (A) Do agents communicate about their own internal or cognitive states, and what is known about theory of mind (ToM) in emergent communication?

### Takeaway
Almost all "ToM + communication" work in MARL engineers the content of messages: the message is a predicted observation, a belief, or an imagined plan. It does not show agents inventing words for their own states. The only recent paper that explicitly targets self-referential emergent communication from scratch is Wu & Xiao (arXiv 2606.06380, 2026). It is a careful but tiny proof of concept: 2 agents, 7 tokens, 10 steps. Its "self-reference" is (i) messages that encode the sender's own task state and (ii) an echo-triggered repair behaviour. That is not talk about cognitive processes such as uncertainty or memory. I found no paper in which agents, learning from scratch, develop signals for their own uncertainty, confidence, or memory contents. That remains open.

### Cited Findings
**ToM-guided communication (engineered message content)**
- ToM2C (Wang, Zhong, Xu, Wang; ICLR 2022 poster; arXiv 2111.09189). Each agent runs a ToM network that estimates other agents' observations and goals. That estimate decides *when / who / what* to communicate, and a communication-reduction step improves efficiency. Tasks: cooperative navigation and multi-sensor target coverage. Messages are about targets and goals, not about the agent's own cognition. **[checked: ICLR page + arXiv listing]** — [ICLR 2022 poster](https://www.iclr.cc/virtual/2022/poster/6578); [arXiv 2111.09189](https://arxiv.org/abs/2111.09189v2)
- "Liu et al. ICLR 2023, ToM-guided communication": **I could not find this paper** in two searches. Treat the citation as unverified until someone supplies a title. **[not found]**
- Intention Sharing (Kim et al.; ICLR 2021). Each agent generates an *imagined future trajectory* from a learned model of the dynamics and of other agents, and attention compresses it into an "intention message". It beats other comms baselines in cooperative tasks. The intention is architecturally imposed as the message content. **[snippet]** — [ICLR 2021 poster](https://iclr.cc/virtual/2021/poster/3363)
- Belief/intention-embedded communication (arXiv 2203.07832, 2022). A perception module decodes other agents' intentions from their past actions. **[snippet]** — [ar5iv 2203.07832](https://ar5iv.labs.arxiv.org/html/2203.07832)
- World-model "Intention Communication" vs learned emergent comms (arXiv 2508.02912, 2025). Agents simulate a short-term plan with a learned world model and share it. The authors report better performance, robustness, and scalability for this *engineered* intention channel than for learned emergent comms. **[snippet]** — [arXiv 2508.02912](https://arxiv.org/html/2508.02912v4)
- ToM as a defence against adversarial emergent communication (Piazza & Behzadan; AAMAS 2023 extended abstract; arXiv 2302.07176). Agents infer whether to trust messages by rationalising senders' observed actions. **[snippet]** — [arXiv 2302.07176](https://arxiv.org/abs/2302.07176)
- LLM-agent ToM in cooperative text games (Li et al.; EMNLP 2023; arXiv 2310.10701). Reports emergent collaborative behaviour and high-order ToM in LLM agents, with systematic failures in long-horizon belief tracking. This uses a natural-language channel and is not emergent communication. **[snippet; failure detail from memory]** — [arXiv 2310.10701](https://arxiv.org/abs/2310.10701)

**Self-referential emergent communication (Wu & Xiao, 2026)**
- "Emergent Language as an Approach to Conscious AI", Zengqing Wu & Chuan Xiao. arXiv 2606.06380, v1 4 Jun 2026, v2 24 Nov 2026, cs.CL. No venue is listed, so it is an unreviewed preprint. **[checked]** — [arXiv abs](https://arxiv.org/abs/2606.06380)
- Setup: 2 agents, 7 tokens, 10-step episodes. Each agent sees only its private state s_i plus a context c_i. The reward rule a*_{i→j} = (s_j + c_i + t) mod 3 requires knowing the partner's state. The channel per step is narrower than the state space, and sender identity is given by channel position. There is no first-person token and no self-supervised objective on the agent's own state. Training uses a 4-phase performance-gated curriculum, with 60k updates. **[checked]** — [arXiv HTML v2](https://arxiv.org/html/2606.06380v2)
- The paper makes three claims:
  - **P1, indexical encoding.** Messages mainly carry the sender's own state, with I(m;s_self) ≫ I(m;s_other). Partner-state accuracy is 0.9105 with comms vs 0.3329 without, and both agents are jointly correct 0.8574 vs 0.1061. In 90 cross-seed sender/receiver pairings the mean gain is +0.001 (51/90 negative), so each seed's code is idiosyncratic.
  - **P2, recurrent latch of self-state.** Probe accuracy is 1.000.
  - **P3, self-monitoring.** With an environment-supplied *echo* of what was actually transmitted, senders learn to re-speak when the echo mismatches what they intended. The sender trigger contrast is +0.118 ± 0.098 (t(9)=3.82, p=0.004, 10 seeds). Under the no-echo ablation it is −0.002, and under a yoked control it is ≈0. Repair beats silence by +0.0754 (p=0.008, 10/10 seeds positive). Seeds split into protocol clusters: 3 do active repair, 5 do low-rate repair, and 2 essentially none. **[checked]** — [arXiv HTML v2](https://arxiv.org/html/2606.06380v2)
- The authors' own caveats: they do not claim consciousness; P1 and P2 are "expected outcomes"; the environment is abstract and finite, so lookup policies are not ruled out; token maps depend on the seed; held-out-context action accuracy is near chance; "meta-level content, compositional richness, and scale" are listed as open gaps. **[checked]** — [arXiv HTML v2](https://arxiv.org/html/2606.06380v2)

**Uncertainty or confidence signalling**
- In two searches I found **no emergent-communication paper in which agents learn, from scratch, to signal their own uncertainty or confidence**. The hits were LLM-agent calibration work instead. One example is internal-representation confidence probes outperforming verbalised confidence (arXiv 2609.09448, 2026). Another is "confidence laundering" in multi-agent LLM pipelines (arXiv 2606.20662, 2026), which argues that uncertainty needs a latent carrier between agents. **[snippet]** — [arXiv 2609.09448](https://arxiv.org/html/2609.09448v1); [arXiv 2606.20662](https://arxiv.org/pdf/2606.20662)
- "Introspective Agents: Confidence Measures for General Value Functions" (arXiv 1606.05593, 2016) is single-agent RL self-confidence with no communication. **[snippet]** — [arXiv 1606.05593](https://arxiv.org/pdf/1606.05593)
- Human benchmark: Bahrami et al. 2010 (*Science*, "Optimally interacting minds"). Dyads that verbally share confidence reach group perceptual sensitivity above the better member, but only when their sensitivities are similar. **[memory]** This gives a clean template for a confidence-sharing task. No source was fetched.
- Older ALife: Cangelosi & Parisi 1998 (*Connection Science*, "The emergence of a 'language' in an evolving population of neural networks"). Evolved foragers signal edible vs poisonous mushrooms, so the signals are about *external* object categories, not internal states. **[memory]** I found nothing in older ALife that clearly evolves signals about an agent's *own* cognitive state, apart from hunger/need-style "drive" signals, which I recall only vaguely. **[memory, low confidence]**

**LLM introspection (contrast only)**
- Recent work tests whether LLMs can report their internal states, for example "Looking Inward" (Binder et al., 2024, arXiv 2410.13787) and concept-injection introspection studies (Anthropic, 2025). **[memory]** These are reports in an *inherited* human language and say nothing about emergence of the vocabulary itself.

### Inferences
- **Done:** using ToM-style models to decide when and what to send; sending engineered intention, plan, or belief vectors; showing that messages encode a sender's private *task* state (the standard referential-game result, which Wu & Xiao re-derive as "indexical encoding"); one demonstration of echo-triggered self-repair (Wu & Xiao).
- **Open:** whether agents invent conventional signals for *their own epistemic states*: "I'm not sure", "I remember/forgot", "I changed my mind". This needs a task in which a listener benefits from the speaker's uncertainty, beyond the speaker's estimate. The Bahrami confidence-weighting structure is a ready-made design. Condition A has a payoff that rewards calibrated confidence transfer. Condition B is matched, except confidence carries no payoff. Then decode the speaker's internal uncertainty (posterior entropy, memory age) from messages *after controlling for the world state*. That last control is the critical point. Without it, "confidence words" are indistinguishable from words for hard or ambiguous stimuli.
- Wu & Xiao's evidence is real but narrow. The "self-reference" is mostly the generic fact that senders describe what only they can see. The echo-repair result is the novel part, and it depends on an environment-supplied affordance. For this project, the echo idea maps naturally onto the voice loop: an agent hears its own synthesized output through the ear, and a mismatch between that and its intent is precisely an internal-vs-actual discrepancy it could learn to flag.
- Contested: whether any of this is "about cognition" or just about hidden task variables. No existing paper separates the two cleanly.

### Gaps
- Liu et al. ICLR 2023 "ToM-guided communication" could not be located.
- There may be a 2023–2026 EmeCom-workshop paper on emergent uncertainty signalling that my searches missed. One targeted search of the EmeCom/ICLR workshop proceedings is recommended.
- I could not read Wu & Xiao Appendix H (full limitations) or the exact mutual-information values.

---

## (B) What exists on spoken/acoustic emergent communication and on humans in the loop?

### Takeaway
Spoken emergent communication between *neural agents* is a very thin literature. Its anchor is Eloff et al. (arXiv 2111.02827, v2 2023), which uses an eSpeak phone synthesizer, not learned articulation. No 2022–2026 neural paper that I found has agents learn articulatory control (for example Pink Trombone or VocalTractLab) *and* invent a shared lexicon. Vocal-imitation work with synthesizers exists, for example Caren et al. at SIGGRAPH Asia 2024, but it is imitation, not convention formation. On humans in the loop, the work is mostly post-hoc interpretability or teaming (Karten et al.) and human-vs-LLM referential games (Kouwenhoven et al., IJCAI 2025). I found no study in which naive humans learn a *spoken* agent-invented language.

### Cited Findings
**Spoken channel, neural agents**
- Eloff, Räsänen, Engelbrecht, Pretorius, Kamper. "Towards Learning to Speak and Hear Through Multi-Agent Communication over a Continuous Acoustic Channel". arXiv 2111.02827, v1 Nov 2021, v2 May 2023. No venue is stated on the arXiv page. **[checked]** — [arXiv abs](https://arxiv.org/abs/2111.02827)
  - The Speaker emits discrete phone sequences drawn from 5 vowels, max length L=5 or 8. eSpeak synthesizes them, then Clotho noise at 10 dB SNR and room impulse responses are added (train rooms vs held-out rooms). The Listener is either end-to-end on mel spectrograms or uses a frozen phone recognizer (PER 6.42%). The task has 4 attributes × 5 values. Training uses DQN, which beat REINFORCE throughout. **[checked]** — [arXiv HTML v2](https://arxiv.org/html/2111.02827v2)
  - Per-attribute accuracy (train / held-out rooms) and topsim:

    | Condition | Accuracy (train / held-out rooms) | Topsim |
    |---|---|---|
    | Discrete | 0.649 / 0.649 | 0.691 |
    | Acoustic E2E | 0.956 / 0.789 | 0.519 |
    | Acoustic* E2E (pretrained) | 0.986 / 0.958 | 0.707 |
    | Acoustic + PhoneRec | 0.682 / 0.674 | 0.747 |

    **[checked]** — [arXiv HTML v2](https://arxiv.org/html/2111.02827v2)
  - **Channel-dependent properties.** Acoustic speakers use fewer unique phones per utterance (3.649 vs 4.074) and more repeated bigrams (2.680 / 2.073 vs 1.623) and trigrams (0.935 / 0.554 vs 0.277) than discrete speakers. The authors read this as *learned redundancy* compensating for channel noise. At L=8 with noise, acoustic is about 13.3% better (relative) than discrete. **[checked]** — [arXiv HTML v2](https://arxiv.org/html/2111.02827v2)
  - Stated limitations: the fixed phone inventory via an existing synthesizer means *no learned articulation* (imitation learning is named as future work); a single round with 2 agents; a static recognizer. An English-caregiver grounding variant is mentioned in other descriptions, but I did not see it in the fetched text. **[checked / snippet]** — [arXiv HTML v2](https://arxiv.org/html/2111.02827v2)
- Student project "invented-speech-project" (GitHub myl15) uses the same idea, a continuous acoustic channel. It is not peer reviewed. **[snippet]** — [GitHub](https://github.com/myl15/invented-speech-project)
- I found no 2024–2026 neural "emergent speech" paper despite three targeted searches. The 2024–2026 hits were all discrete-symbol or sketch channels, for example numerosity with discrete tokens vs continuous sketches (arXiv 2602.10996, 2026). **[snippet]** — [arXiv 2602.10996](https://arxiv.org/pdf/2602.10996)

**Vocal imitation and articulatory learners (no convention formation)**
- Caren, Chandra, Tenenbaum, Ragan-Kelley, Ma. "Sketching With Your Voice: 'Non-Phonorealistic' Rendering of Sounds via Vocal Imitation". SIGGRAPH Asia 2024; arXiv 2409.13507. A simulated vocal tract is optimized to match a target sound's low-level auditory features. It is then extended with a communicative/pragmatic model that predicts human imitations without training on human imitation data. In a user study it was preferred over a feature-matching baseline; MIT press coverage gives 25% overall and 75% for one sound. The press figures are secondary and should be checked in the paper. **[snippet]** — [arXiv 2409.13507](https://arxiv.org/html/2409.13507v1); [MIT CSAIL news](https://www.csail.mit.edu/node/12490)
- "Decode, Move and Speak! Self-supervised learning of speech units, gestures, and sounds" (*Computational Linguistics* 2024, ACL Anthology 2024.cl-4.5). An agent learns to drive an articulatory synthesizer toward acoustic targets. It is a speech-acquisition model, not emergent communication. **[snippet]** — [ACL Anthology](https://aclanthology.org/2024.cl-4.5.pdf)
- "Emergent Jaw Predominance in Vocal Development through Stochastic Optimization" (arXiv 2010.07208). Articulatory babbling optimization. **[snippet]** — [arXiv 2010.07208](https://arxiv.org/pdf/2010.07208)

**Older self-organizing phonology (non-deep, but directly relevant to the acoustic-channel question)**
- Oudeyer (2005, *J. Theoretical Biology*). Agents with a vocal tract, an ear, and a neural map self-organize *discrete, shared* speech-sound categories and combinatoriality through random interaction. Studdert-Kennedy cites this as the emergence of discreteness plus duality of patterning. **[snippet]** — [Oudeyer JTB 2005 PDF](http://www.pyoudeyer.com/oudeyerJTB05.pdf); [ResearchGate](https://www.researchgate.net/publication/28764246_From_Holistic_to_Discrete_Speech_Sounds_The_Blind_Snow-Flake_Maker_Hypothesis)
- de Boer (2000/2001). Imitation games among agents with an articulatory synthesizer produce realistic vowel systems after about 2000 games. **[snippet]** — [de Boer report](https://www.ai.rug.nl/~bart/report1.pdf)
- Zuidema & de Boer 2009 (*J. Phonetics*, "The evolution of combinatorial phonology"). Optimizing continuous signal trajectories for distinctiveness under noise yields reuse of sub-parts, that is, combinatorial structure. **[memory]**
- Verhoef, Kirby & de Boer 2014 (*J. Phonetics*). Human iterated learning with slide-whistle signals gives rise to combinatorial structure and economy. **[memory]**
- Little, Eryılmaz & de Boer 2017 (*Cognition*). Signal-space dimensionality affects whether combinatorial structure emerges in humans. **[memory]**
- Worgan 2010 PhD thesis (Univ. of Southampton). A population model with a waveguide vocal tract. **[memory, unverified; not searched]**

**Humans in the loop**
- Karten et al. "Interpretable Learned Emergent Communication for Human-Agent Teams". arXiv 2201.07452, v1 Jan 2022, v2 Jan 2023; the journal version is reportedly IEEE TCDS, which I have not verified. Prototype-based discrete tokens let *human partners learn agent communication faster* in human-agent teaming tasks. This uses a symbol/visual channel, not speech. **[snippet]** — [arXiv 2201.07452](https://arxiv.org/abs/2201.07452)
- Kouwenhoven, Peeperkorn, de Kleijn, Verhoef. "Shaping Shared Languages: Human and LLM Inductive Biases in Emergent Communication". IJCAI 2025 (Human-centred AI track); arXiv 2503.04395. A referential game run in Human-Human, LLM-LLM, and Human-LLM conditions. Grounded vocabularies emerge in all conditions, and LLM-optimized languages differ subtly from human-optimized ones. Human-LLM pairs produce *more human-like* vocabularies. The abstract gives no numbers. **[checked: abstract]** — [arXiv 2503.04395](https://arxiv.org/abs/2503.04395)
- Galke, Ram & Raviv (2023/2024; arXiv 2302.12239; MPG pubman 2024). This runs the *reverse* direction: RNNs and LLMs trained on 10 human-invented languages from a preregistered group experiment. More compositional languages give better systematic generalization and *more similarity to human learners*. **[snippet]** — [arXiv 2302.12239](https://arxiv.org/html/2302.12239v4)
- Supervised self-play (Lowe et al., ICLR 2020, arXiv 2002.01093) notes that human-in-the-loop data is expensive because the policy keeps shifting. **[snippet]** — [arXiv 2002.01093](https://arxiv.org/pdf/2002.01093v2)
- Review of learning and communication pressures from a language-evolution perspective (arXiv 2403.14427, 2024). It lists learning from human feedback and human-relevant pressures as underexplored. **[snippet]** — [arXiv 2403.14427](https://arxiv.org/html/2403.14427v1)
- I found **no study in which naive human participants learn an agent-invented language by ear**, and none in which agents adapt to human speech within an emergent protocol. **[searched, not found]**

### Inferences
- **Done:** synthesized-phone acoustic channels with noise (Eloff et al.); vocal-tract imitation of sounds (Caren et al. 2024); classic self-organizing vowel and phonology models (de Boer, Oudeyer); human-agent teaming with discrete prototype tokens (Karten); mixed human-LLM referential games (Kouwenhoven 2025).
- **Open:** agents that learn *articulation* (Pink-Trombone-like) *and* a lexicon jointly; humans learning such a language by ear; adaptation in both directions over a real microphone loop. The owner's n=1 informal result is therefore in genuinely unoccupied territory. As the independent review noted, though, it is not yet a finding. It needs naive participants, multiple learners, and a matched symbol-channel control.

### Gaps
- I did not verify the Worgan 2010 thesis or any VocalTractLab-based emergent-lexicon work. There are possibly relevant Interspeech/EVOLANG papers that the general web search did not index.
- I found no Interspeech 2022–2026 "emergent spoken language" paper, though one may exist under different terms such as "speech units" or "self-supervised". A targeted ISCA-archive search is recommended.

---

## (C) Does any result show that an acoustic/vocal channel changes emergent language properties compared with a symbol channel, and what would a good test look like?

### Takeaway
There is partial evidence. The only matched neural comparison is Eloff et al. With a noisy acoustic channel, agents produce more redundant, repetitive utterances with fewer distinct phones, and in some variants slightly higher topsim, than with discrete symbols. However, the phones are pre-given, so this cannot test emergent *phonology*. The duality-of-patterning and confusability results come from older non-deep models (de Boer, Oudeyer, Zuidema & de Boer) and from human slide-whistle experiments, the latter from memory. **No study I found shows, with a matched control, that learned articulation plus a perceptual ear produces combinatorial sub-word units that a symbol channel does not.** That is the clean, open, testable claim for this project.

### Cited Findings
- Eloff et al. matched acoustic vs discrete conditions. In the acoustic condition: fewer unique phones per utterance (3.649 vs 4.074), roughly 1.3–1.6× more repeated bigrams, 2–3× more repeated trigrams, and a relative advantage of about 13% under noise at L=8. Topsim is 0.519–0.747 acoustic vs 0.691 discrete, a mixed result. **[checked]** — [arXiv HTML v2](https://arxiv.org/html/2111.02827v2)
- Oudeyer 2005: discreteness and combinatoriality emerge from sensorimotor coupling in agents with vocal tracts. **[snippet]** — [Oudeyer JTB 2005](http://www.pyoudeyer.com/oudeyerJTB05.pdf)
- Zuidema & de Boer 2009; Verhoef et al. 2014; Little et al. 2017: noise, distinctiveness, and signal dimensionality drive combinatorial structure. **[memory]**

### Inferences (recommended test design)
1. **Matched channels.** Use the same agents, task, meaning space, and population. Vary only the channel: (a) discrete symbols with an alphabet size matched to the ear's effective number of discriminable categories; (b) Pink Trombone synthesis plus the DTW ear; (c) a symbol channel with a *confusability matrix copied from the ear*. Condition (c) is the key control. It separates "acoustic-ness" from mere structured noise. If (b) differs from (c), the articulatory and perceptual geometry itself matters.
2. **Pre-registered outcome measures.**
   - Sub-word reuse: segment the signals with an unsupervised method, then measure the entropy of the segment inventory relative to the lexicon size. Duality of patterning predicts a small inventory reused across many words.
   - Minimal pairs: how often signals differ in a single segment while carrying different meanings.
   - Confusion-driven dispersion: is the distance between words in ear-space greater than chance?
   - Redundancy: Eloff-style repeated n-grams.
   - Topsim.
   - Learnability by fresh agents.
3. **Pressure that should produce phonology.** Make the lexicon grow beyond the number of holistically discriminable signals, through more meanings or longer generations. Predict that combinatoriality emerges in (b) and (c) but not in (a), or emerges earlier in (b) and (c).
4. **Human arm (for the voice-learnability claim).** Use several *naive* participants, not the owner, who learn the agent lexicon by ear with a fixed exposure budget. Compare learnability of (b)-evolved languages with a frequency-matched random-sound lexicon and with a (c)-evolved lexicon rendered through the same synth. Use a pre-registered n and a stopping rule. This directly tests whether "evolved through an ear" yields "easier for human ears".
5. **Internal-state extension.** Introduce a payoff for transmitting calibrated confidence, Bahrami-style. Test whether a dedicated, conventionalized signal or prosodic marker emerges whose use tracks the speaker's internal uncertainty *after regressing out stimulus difficulty*. Also add Wu & Xiao's echo affordance: the agent hears its own synthesized output. Then test whether repair or "I misspoke" signals emerge. The acoustic loop makes this echo natural rather than engineered.

### Gaps
- No primary source, from deep or classic work, was checked this session for a *matched* phonology-emergence comparison of acoustic vs symbolic channels. Re-check Zuidema & de Boer 2009 and Little et al. 2017 before citing them.
- Whether the Eloff redundancy effect survives a confusability-matched symbol control (condition c above) is unknown. No one appears to have run it.
