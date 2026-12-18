# Richer tasks and environments for language emergence, and where LLMs come in

Compiled 2026-12-17 under a budget of 15 tool calls. Each claim is tagged:
- **[checked]**: I confirmed it this session against the cited page (an abstract, HTML full text, or a search snippet from the primary source).
- **[memory]**: it comes from my training knowledge and I did not re-verify it this session. Spot-check these before citing them in anything formal. Each one carries the arXiv id or venue I believe is correct, so it can be looked up.

---

## Q1. Embodied and situated multi-task emergent communication: what has been done, and what emerged?

### Takeaway
Embodied and gridworld settings reliably produce words for **goal locations, landmarks or objects, and a few action types**. They also produce words for **past events** when the task needs agents to report something the partner has not seen. Nothing in this literature has produced open-ended, many-category language. Each paper's vocabulary is limited to the handful of task variables the reward depends on: authors list "time, location, score" as the whole semantic range even in 2025 work. That is the same wall the project hit with naming games, now with more variables.

### Cited Findings
**Foundations (2017–2021)**
- **Mordatch & Abbeel 2018 (AAAI; arXiv 1703.04908)** [memory]. Agents move in a continuous 2D world with colored landmarks. Each agent's goals are private, of the form "agent X go to / look at landmark Y". Through end-to-end differentiable training, agents developed discrete tokens for **action verbs, landmark or color referents, and agent identities**, combined into short sequences. When the verbal channel was removed they fell back on non-verbal pointing and guiding. Vocabulary size was penalized (Dirichlet-process-like pressure) to get compositional reuse. This remains the canonical example of the rule "the meanings the reward requires are the meanings you get".
- **Das et al. 2019, TarMAC (ICML; arXiv 1810.11187)** [memory]. Communication is targeted, with signature/query attention over continuous messages. It was tested on SHAPES, traffic-junction, and House3D navigation. Attention patterns were interpretable (agents attended to the agent that had found the goal). Messages are continuous, so there is no discrete lexicon to analyze.
- **Jaques et al. 2019, social influence (ICML; arXiv 1810.08647)** [memory]. An intrinsic reward for causally influencing other agents' actions, measured counterfactually, made communication emerge in sequential social dilemmas (Cleanup, Harvest). Influential messages were sent at moments of high information (for example, when apples appeared).
- **Kajić, Aygün & Precup 2020 (arXiv 2004.01097; CogSci 2020)** [checked]. Gridworld navigation: one agent sees the goal and messages a listener who must reach it. The signals **spatially partition the map**. Population experiments showed basic compositional structure. This is close to the project's own place-names result.
- **Bogin, Geva & Berant 2018, "Emergence of communication in an interactive world with consistent speakers" (arXiv 1809.00549)** [checked: existence and setup]. The grid has **several overlapping tasks (collect, use, move objects)**. A speaker sends multi-symbol messages, the listener carries out long action sequences, and the paper proposes a metric for how context-independent a protocol is. It is one of the few early *multi-task* designs.
- **gComm (arXiv 2012.05011)** [checked: existence and setup]. A grounded grid environment where the speaker receives a natural-language instruction and the listener sees the grid. The authors argue that restricting vocabulary alone does not guarantee compositionality and add an intrinsic speaker reward.
- **Patel et al. 2021, CoMON (ICCV 2021; arXiv 2110.05769)** [checked]. A disembodied oracle with a top-down map guides an embodied navigator to an *ordered sequence* of goal objects in photorealistic 3D (Habitat). The paper compares unstructured and structured communication. The emergent messages could be **grounded to agent observations and the spatial structure of the 3D environment**, and the project page reports that structured communication navigates better.
- **Bullard et al. 2020/2021** [memory]. "Exploring zero-shot emergent communication in embodied multi-agent populations" (arXiv 2010.15896) and "Quasi-equivalence discovery for zero-shot emergent communication" (arXiv 2103.08067). Their point: protocols that emerge in self-play usually fail with *new* partners. Both papers impose symmetry or structure so that independently trained agents can communicate zero-shot.
- **Lowe et al. 2019, "On the pitfalls of measuring emergent communication" (AAMAS 2019; arXiv 1903.05168)** [checked]. Agents can show **positive signaling** (messages predict their own actions) while messages have **no effect on the listener**. Most metrics measure signaling, not listening. The paper proposes the **causal influence of communication (CIC)** to measure positive listening. This matters for any rich-task design: count a meaning as "language" only if ablating or intervening on the message changes listener behavior.

**Recent (2023–2026)**
- **Piriyajitakonkij et al. 2025, "From Grunts to Lexicons: Emergent Language from Cooperative Foraging" (arXiv 2505.12872, v2 Sep 2025; venue not stated)** [checked]. Two agents share a partially observable 5×5 grid. Each has its own network trained with independent PPO, plus an LSTM; messages are one of 4 integers per step.
  - Tasks: **ScoreG** (each agent sees one item's score, and both must collect the higher-scoring item) and **TemporalG** (items spawn at different times, each seen by one agent, and must be collected in spawn order; communication only works between adjacent cells).
  - Linear probes decoded **item scores, x/y positions, spawn times**. The authors read this as **displacement**: reference to unseen places and past events.
  - Success was above 95%. Population size ranged from 2 to 15 agents across graph topologies (ring, cliques, small-world).
  - With 2 cross-play agents, cross-play success was 0.987 but self-play success only 0.065: the "language" was partner-specific. Adding self-play raised self-success to 0.968, and 3 agents reached 0.944 without self-play.
  - Language similarity was 0.215 for 2 XP agents, 0.598 for 2 XP+SP agents, and 0.527 for 3 XP agents. Topographic similarity generally rose with population size, but not monotonically.
  - The authors' stated limitations: "much simpler than natural language", no syntax or morphology, and **semantics limited to time, location, score**.
- **Wolff et al. 2024/2025, "Bidirectional Emergent Language in Situated Environments" (arXiv 2408.14649)** [checked: existence and gist only]. Two open-ended cooperative RL environments (Multi-Agent Pong, Collectors). Communication was sparse and mostly carried spatial or location information.
- **Grid and Craftax ecosystems** [checked: existence only]. A Multi-agent Crafter environment is used for *LLM* coordination (DAMCS, arXiv 2502.05453), not for language emergence. **alem (arXiv 2606.08340, June 2026)** is a JAX benchmark for multi-agent coordination in Craftax-style worlds that includes communication. Its authors name long-horizon coordination as the bottleneck for LLM agents.
- I found **no published emergent-language-from-scratch study in Crafter or Minecraft** [checked: absence in search, not exhaustive].

### Inferences
- In every embodied study, emergent meanings closely track **the variables that one agent knows, the other needs, and the reward depends on**. Mordatch & Abbeel got verbs because goals were verb-typed. Foraging Games got time words because TemporalG made spawn order reward-relevant. That fits the project's own finding: place names appeared when the listener could see its position, direction words when it could not.
- "Many situations" has so far been bought by **multiplying task types inside one environment** (Bogin 2018; Mordatch & Abbeel's goal types). It has not been bought by richer environments. Photorealistic 3D (CoMON) did not add meaning categories, only perceptual difficulty.
- Partner-specificity (0.065 self-play success in Foraging Games, and Bullard's zero-shot failures) suggests **population mixing or self-play is a precondition** for anything worth calling a shared language. The project's earlier population work already points that way.

### Gaps
- I could not confirm a 2023–2026 paper that combines **many heterogeneous task types** (navigate, fetch, count, order, avoid) in one small environment and reports a per-category emergent lexicon. This looks like an open niche, but my search was not exhaustive.
- I did not retrieve the full text for Patel 2021 or Wolff 2024/25, so I have no numbers for them.

---

## Q2. Games that target specific meaning types: relations, number, actions, negation, time, hierarchy, plans, negotiation

### Takeaway
For almost every target category, someone has designed a game that makes it necessary. Usually the category does emerge as a *distinguishable signal* but **not as a reusable compositional operator**. Several results show that **architecture or input format matters more than the loss**. Time needs sequential processing. Number compositionality needed structured input encodings. Negation's pressures are "inconclusive".

### Cited Findings
- **Time: Lipinski et al. 2023/2024, "On temporal references in emergent communication" (arXiv 2310.06555; journal version "It's About Time: Temporal References in Emergent Communication", JAIR vol. 86, 2026, doi 10.1613/jair.1.19795)** [checked].
  - Setup: a Temporal Referential Game in which the target repeats an object from up to 8 rounds earlier with probability 0.5. The paper tests environmental, external-loss, and architectural interventions on LSTM agents in EGG.
  - Share of runs that developed temporal references: base agents **0%** with or without a temporal-prediction loss. Agents with a **sequential LSTM over the whole input**: **100%**. TemporalR agents: **97–98.7%**.
  - Agents that had temporal references gained **no accuracy advantage**, and topographic similarity stayed at 0.1–0.2.
  - Conclusion: an architectural change is necessary, and the loss is neither necessary nor sufficient.
- **Time in a situated task**: TemporalG in Foraging Games (Q1) [checked] made spawn order decodable from messages.
- **Number**:
  - **Guo et al. 2019, "Emergence of numeric concepts in multi-agent autonomous communication" (arXiv 1910.05291 and 1911.01098)** [checked: snippets]. Protocols generalized to unseen inputs but were **not humanlike compositional**. Encoding numerals as concatenated one-hot vectors made them more compositional. Iterated learning made the languages easier to learn.
  - **Zhou et al. 2024, NumGame (AAAI 2024; arXiv 2311.04474)** [checked: snippet]. Agents generalize counting and calculation to unseen quantities, and the paper reports a regular emergent language.
  - **arXiv 2602.10996 (2026), "The emergence of numerical representations"** [checked: snippet]. Precise symbol-to-numerosity mappings, but **non-compositional and failing on unseen numerosities**. Its conclusion: communication pressure yields precise transmission, and extra pressures are needed for compositionality and generalization.
- **Negation and logic**:
  - **Steinert-Threlkeld 2016 negation games, and Todd et al., "Learning compositional negation in populations of Roth-Erev and neural agents" (arXiv 2012.04107)** [checked]. Agents learn which symbol acts as a negation "function word" alongside atomic meanings. Simple learners reached communication success between 0.851 and 0.605 for n from 2 to 8.
  - **Golecki 2026, "A formal model of lexical negation in discrete communication" (BRIGAP workshop, ACL Anthology 2026.brigap-1.12)** [checked: snippet]. Information-theoretic negation detectors. Results are **"inconclusive regarding the types of pressure that reliably favour… a compositional encoding of negation"**.
  - **Mu & Goodman 2021, "Emergent communication of generalizations" (NeurIPS 2021; arXiv 2106.02668)** [checked: existence; details from memory]. **Set-reference and concept games**, where the speaker sees several positives and must convey the *category*, yield more systematic and interpretable languages than single-object reference. The paper also gives a way to probe for logical operators. Memory: this is one of the clearest demonstrations that **changing what has to be communicated (a generalization rather than an instance) changes the language**.
- **Hierarchy**: **Ohmer, Duda & Bruni 2022, "Emergence of hierarchical reference systems in multi-agent communication" (COLING 2022)** [memory]. When context forces reference at different levels of a concept hierarchy, agents develop hierarchical reference, with specificity tuned to context.
- **Recursion or syntax**: I found no convincing demonstration of emergent recursion or productive syntax in neural agents [gap; memory agrees].
- **Negotiation**: **Cao et al. 2018, "Emergent communication through negotiation" (ICLR 2018; arXiv 1804.03980)** [memory]. A cheap-talk "linguistic" channel was used and grounded by *prosocial* agents. *Self-interested* agents did not use cheap talk informatively and relied on the proposal channel. Competition suppresses informative language unless incentives align.
- **Multi-step dialogue**: Evtimova et al. 2018 (ICLR; arXiv 1705.10369), multi-turn multimodal communication in which agents adapt conversation length to difficulty [memory]. Kottur et al. 2017, "Natural language does not emerge 'naturally'" (EMNLP; arXiv 1706.08502): compositional Q&A only emerged with forced memorylessness and a small vocabulary [memory].
- **Utility, informativeness, and complexity**: **Tucker et al. 2022** (NeurIPS; "Trading off utility, informativeness, and complexity in emergent communication") [memory]. Varying the weights moves emergent systems along human-like efficiency frontiers. The color-naming information-bottleneck line (Zaslavsky; Chaabouni et al. 2021 PNAS on color) shows the same at the lexicon level [memory].

### Inferences
- Rule of thumb from the record: a semantic category emerges when (a) the **reward depends on it**, (b) the sender **knows it and the receiver does not**, and (c) the **agent architecture can represent it**. Lipinski's 0% vs 100% split shows (c) is often the binding constraint. For time, quantity, and order, the speaker needs memory or a sequential view.
- Compositionality and reuse across categories (a "not" that works on any predicate, or a number word that works on any object) needs **additional pressures** beyond task success: learnability or transmission bottlenecks, populations, structured inputs, and generalization tests. This is Kirby's expressivity-plus-compressibility argument, borne out in neural agents. The numeral and negation results show the same.

### Gaps
- I did not verify a specific emergent-communication paper on **spatial relations ("above / left of")** this session. I believe relational referential games exist, but I could not cite one.
- I did not verify a paper on emergent **plans or instructions with sequential sub-goals** beyond CoMON's ordered goals and Bogin's multi-step tasks.

---

## Q3. LLMs and emergent communication (2023–2026)

### Takeaway
LLMs enter in three ways:
1. **As agents who form conventions** (Ashery et al. 2025; Kouwenhoven et al. 2024/25; Carmeli et al. 2026). Pretrained LLMs readily converge on shared names and can drift toward degenerate or covert codes. They start with full human language, though, so this is *convention formation*, not emergence from scratch.
2. **As grounding or priors for RL agents' messages** (LangGround, NeurIPS 2024). This buys interpretability and faster emergence, at the cost of importing human semantics, which conflicts with the project's from-scratch goal.
3. **As translators or analyzers of emergent protocols.** This is the least developed of the three.

### Cited Findings
- **Ashery, Aiello & Baronchelli 2025, "Emergent social conventions and collective bias in LLM populations" (Science Advances 11(20), eadu9368, 14 May 2025; arXiv 2410.08948)** [checked]. A naming game among decentralized LLM-agent populations. Findings:
  - Universally adopted conventions emerge spontaneously.
  - **Collective biases appear even when individual agents show none.**
  - **Small committed minorities can tip the whole population** to a new convention (critical mass).
  - Relevance: this is the naming-game design again, now with LLMs. It shows LLMs replicate Baronchelli-style population dynamics, not richer semantics.
- **Kouwenhoven, Peeperkorn & Verhoef, "Searching for Structure: Investigating emergent communication with LLMs" (arXiv 2412.07646, Dec 2024; COLING 2025 per my memory)** [checked: abstract]. LLMs learn and use artificial languages in a Kirby et al. (2015)-style referential game. Initially **holistic languages acquire structure** that supports communication. **Generational transmission increases learnability**, as in human experiments. But transmission also yields **degenerate, non-humanlike vocabularies**.
- **"Shaping Shared Languages" (arXiv 2503.04395, 2025; same group per snippet)** [checked: snippet]. Human-Human, LLM-LLM, and Human-LLM pairs all converge on referentially grounded vocabularies. **LLM-only languages were less varied and more degenerate** than human ones.
- **Carmeli, Paradise, Goldwasser, Belinkov & Meir 2026, "Investigating the development of task-oriented communication in vision-language models" (arXiv 2601.20641)** [checked: abstract]. VLM agents in a referential game develop **efficient task-adapted patterns and covert protocols** that are hard for humans or outside agents to interpret. Similar models sometimes coordinate without an explicitly shared protocol.
- **Li et al. 2024, LangGround (NeurIPS 2024; arXiv 2409.17348)** [checked]. MARL agents' communication vectors are aligned to synthetic dialogue from embodied LLM agents.
  - Task performance stays at the level of state-of-the-art communication methods, and **emergence is faster**.
  - Messages are human-interpretable, and the protocols show **zero-shot generalization to ad-hoc teams with unseen (LLM) teammates and novel task states**. A secondary review says LangGround beat baselines in 2 of 3 ad-hoc scenarios; I did not verify this.
- **Language drift and grounding** [memory]:
  - Lazaridou, Potapenko & Tieleman 2020, "Multi-agent communication meets natural language" (ACL 2020; arXiv 2005.07064): fine-tuning a pretrained speaker for task reward causes **language drift**, and they analyze reranking and regularization against it.
  - Lee, Cho & Kiela 2019 (EMNLP; arXiv 1909.04499): countering drift via visual grounding.
- **Emergent language as pretraining data** [memory]:
  - Yao et al. 2022 (ICLR; "Linking emergent and natural languages via corpus transfer"): pretraining LMs on emergent-language corpora transfers to downstream NL tasks.
  - Boldt & Mortensen 2024 XferBench (NAACL 2024) and the ELCC corpus collection: they benchmark emergent languages by how well they transfer.
- **Conversational adaptation in LLMs** [memory]:
  - Hua & Artzi 2024, "Talk less, interact better" (COLM 2024): multimodal LLMs **do not spontaneously become more efficient** over repeated reference games, unlike humans.
  - Hawkins and colleagues (e.g., Hawkins et al. 2020 CoNLL "Continual adaptation for efficient machine communication"; Hawkins, Goodman et al. 2023 Psych Review "From partners to populations") supply the human convention-formation model these works test against.
- **Surveys**:
  - Peters et al. 2024, "A survey on emergent language" (arXiv 2409.02645; 181 papers; taxonomy of referential, reconstruction, question-answer, and grid-world games) [checked].
  - Brandizzi 2023 review (arXiv 2308.02541), which distinguishes communication-as-goal from communication-assisted tasks [checked].
  - "The Five Ws of Multi-Agent Communication" (arXiv 2602.11583, 2026), which says emergent-language methods still struggle with grounding, generalization, and scalability, driving interest in LLM priors [checked: snippet].

### Inferences
- Using an LLM *as an agent* or *as a grounding target* gives up the project's core constraint ("from scratch, no built-in linguistic structure"). The defensible uses for this project are:
  - **(a) as an outside analyst** that proposes glosses for emergent messages, then validated by intervention (CIC-style). This fits the "smarter tools OK if logged and controlled" stance.
  - **(b) as a contrast condition**: run the same task with LLM agents and compare which meaning categories they *bother* to encode.
- The LLM convention literature repeatedly finds **degeneracy and collapse** under transmission (Kouwenhoven; "Shaping Shared Languages"). Expressivity pressure has to be engineered for LLMs too, so this is not just a small-network problem.

### Gaps
- I found no 2023–2026 paper that uses an LLM to **translate an emergent language from scratch into English** and validates the translation causally. This may exist under other names, such as "emergent language translation" or "protocol interpretation".
- I did not verify a paper applying emergent-communication **compression pressures to LLM-LLM messaging**, which I believe exists (for example, work on LLMs inventing compressed or "gibberish" protocols). Treat it as unverified.

---

## Q4. What is known about task design → language properties ("the world decides the kind of word")

### Takeaway
The field broadly agrees that **the environment and communicative need determine the lexicon's content and granularity**, and that **extra pressures (learnability, population, transmission bottleneck, input structure, generalization-demanding test splits) determine whether the content is packaged compositionally**. The task alone does not deliver rich structure. This is established at the level of individual categories (color, number, time, hierarchy, space). It has not been shown at the scale of a language covering many categories at once.

### Cited Findings
- Communicative need shifts naming. **NeLLCom-Lex (arXiv 2509.22479, 2025)**: agents grounded in a lexicon change naming behavior when environmental communicative needs change [checked: snippet]. **Kobrock et al. 2024** (cited there) studies how contextual variability shapes novel vocabularies in blank-slate agents [checked: citation only].
- **Context-dependent communication under environmental constraints (arXiv 2305.05821, 2023)**: **pressure to minimize vocabulary size is sufficient** to make agents rely on context instead of fully precise messages [checked: snippet].
- **Internal and external pressures on language emergence (arXiv 2004.03868, 2020)**: an internal constraint compresses sentence length and vocabulary without losing accuracy [checked: snippet].
- **Chaabouni et al. 2022, "Emergent communication at scale" (ICLR 2022)** [memory]. Task difficulty (many distractors, harder discrimination) and population settings affect generalization. Bigger populations alone did not reliably help unless combined with other factors.
- **Rita et al. 2022 (NeurIPS), "Emergent communication: generalization and overfitting in Lewis games"** [memory]. Co-adaptation (overfitting to a partner) explains poor generalization; resetting or population methods help.
- **Ohmer et al. 2022** [memory] and **Mu & Goodman 2021** [checked: existence]: contextual demands (distinguish at the right level of a hierarchy, or communicate a concept rather than an instance) change *what kind* of word emerges.
- **Lipinski et al.** [checked]: the environment (a temporal game) was not enough without the right architecture.

### Inferences
- Design principle: **each meaning type needs its own information asymmetry, reward dependence, and representational capacity**. To get many meaning types, the task distribution must sample many asymmetries. Mixing them within one shared channel and vocabulary is what pressures reuse, and so compositionality.

### Gaps
- No study that I verified varies the **number of task types** systematically and measures the resulting growth in distinct meaning categories or compositional reuse. That experiment is a clear gap and a good candidate for the project.

---

## Recommendations: task designs that demand a rich language and are feasible for small neural agents
(These are synthesis and inference. Each builds on the cited findings above.)

1. **A multi-task "foreman" gridworld (the strongest candidate).**
   - Setup: one environment and one shared discrete channel. Each episode samples a task *type*: go to X; fetch the object of color C; collect N items; collect A before B (order); avoid region R (negation); report what happened while the listener was away (displacement in time). Only the speaker sees the task spec; only the listener acts.
   - Grounding: Bogin 2018 (multi-task), Mordatch & Abbeel (goal types became verbs), Foraging Games TemporalG (time), NumGame (number).
   - Measures: per-category probes, CIC listening, and **held-out task-argument combinations** (for example, "collect 3 red" never seen in training) to test compositional reuse.
2. **Give agents the architecture each category needs.** Use a recurrent or sequential view over the episode so that time and order *can* emerge (Lipinski: 0% to 100%). Use structured, factored inputs for number (Guo).
3. **Concept and set games for abstraction.** The speaker sees several positive examples (and negatives) of a rule ("all red, not square") and the listener must classify new items (Mu & Goodman 2021). This is the cheapest route to quantifier-, negation-, or relation-like signals.
4. **Population mixing plus transmission (iterated learning).** These prevent partner-specific codes (Foraging Games: 0.065 self-play success without them) and push toward compressible, reusable structure (Guo 2019; Kouwenhoven 2024).
5. **Make the channel scarce relative to the task space.** If there are more task × argument combinations than tokens × length can cover holistically, holistic codes cannot cover them, which is Kirby's expressivity-plus-compressibility argument. Watch for context reliance substituting for precision (arXiv 2305.05821).
6. **Evaluation discipline.** Report positive listening (Lowe 2019), not just decodability. Test with new partners (Bullard). Use the LLM only as an **outside interpreter**, with interpretations validated by interventions. Record the LLM's use as a deviation from human-realistic acquisition.
7. **Avoid**:
   - Photorealistic 3D. It added perceptual difficulty, not meaning categories (CoMON).
   - Pure competition. Cao 2018: self-interested agents do not ground cheap talk.
   - LLM-grounded messages (LangGround). These import human semantics and conflict with from-scratch emergence. They are fine only as an explicitly labeled contrast arm.

### Established / contested / open (summary)
- **Established**: meanings track reward-relevant asymmetric information. Task success does not imply compositionality. Partner-specific codes are the default without populations. Measurement must include listening.
- **Contested**: whether population size *by itself* improves structure (Chaabouni 2022 [memory] vs Foraging Games' mixed, non-monotonic topographic similarity [checked]). Whether compositionality even helps generalization (memory: Kharitonov & Baroni; Chaabouni 2020 found weak links).
- **Open**: emergent recursion or syntax. A single reusable negation or quantifier operator. Languages covering many categories at once. Robust LLM-free interpretation of large emergent lexicons. Scaling the number of task types as an independent variable.
