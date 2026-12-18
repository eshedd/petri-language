# Continual, lifelong, open-ended and curriculum-based emergent communication

Scope note: about 17 search/fetch calls (2026-12-17). Tags: **[checked-abstract]** means I read the abstract or arXiv page. **[checked-snippet]** means I saw only a search-result snippet. **[memory]** means it comes from my training knowledge and was not re-verified this session. EmeCom workshop proceedings, Semantic Scholar citation graphs and Kirby/Smith lab pages were NOT searched directly, which is the main coverage gap.

## Q1. Continual / lifelong learning in emergent communication (forgetting, drift, protocol expansion)

### Takeaway
Several searches with different wording ("continual emergent communication", "lifelong emergent language", "catastrophic forgetting" + emergent communication, sequential tasks + protocol reuse) found **no paper that studies neural emergent communication under a growing or changing set of tasks or referents**: nothing on protocol forgetting, protocol expansion, or vocabulary growth over a task schedule. The nearest neural work is about language drift during fine-tuning and about one-shot zero-shot compositional generalization, not about worlds that change over time.

### Cited Findings
- Searches for continual or lifelong emergent communication and forgetting returned only general continual-learning papers. None was on emergent communication. [checked-snippet] — [search results incl. arXiv 2409.18061](https://arxiv.org/pdf/2409.18061); [arXiv 2604.15414](https://arxiv.org/html/2604.15414v2)
- Continual RL (not communication) reports that sequential training causes both forgetting and loss of plasticity, and compares against a store-one-solution-per-task-and-reuse baseline. This is a likely confound for an expanding-world experiment. [checked-snippet] — [arXiv 2604.15414 (2026)](https://arxiv.org/html/2604.15414v2)
- 2026 work on emergent communication for networking argues that optimal policies keep shifting as protocols evolve, and proposes a "stable semantic anchor" against drift in message meaning. This is a theory/engineering framing. [checked-snippet] — [arXiv 2605.08613](https://arxiv.org/html/2605.08613)
- Early multi-task interactive-world work found that policy-gradient training of a speaker and listener fails in a multi-task world, partly because both agents are non-stationary. [checked-snippet] — [arXiv 1809.00549 (2018)](https://arxiv.org/pdf/1809.00549v2)
- Language drift: Lee, Cho & Kiela (EMNLP 2019, "Countering Language Drift via Visual Grounding") and Lu, Singh, Chen, Pietquin & Courville (NeurIPS 2020, "Countering Language Drift with Seeded Iterated Learning") show that a language fine-tuned by task reward drifts away from its original semantics, and that grounding or iterated learning reduces this. [memory] (no URL verified this session)
- Ease-of-teaching (Li & Bowling, NeurIPS 2019): periodically replacing listeners with new ones pressures the language toward compositionality, because compositional languages are taught faster. This is population turnover, not task growth. [checked-snippet] — [arXiv 1906.02403](https://arxiv.org/pdf/1906.02403)
- In a 2020 position paper, the VUB/Steels group argues that MARL emergent-language work should use dynamically expandable concept inventories and languages that adapt to changing tasks, following the language-game tradition. [checked-snippet] — [arXiv 2004.04722](https://arxiv.org/pdf/2004.04722)

### Inferences
- The language-drift literature is the closest established result on "protocol changes under new pressure". Iterated learning and grounding are known fixes, so they are natural baselines or ablations for an expanding world.
- Forgetting and loss of plasticity in continual RL are a real confound. An expanding-world run needs controls that separate "language failed to extend" from "network lost plasticity", for example a fresh network trained on the cumulative world, and a replay or no-replay arm.

### Gaps
- EmeCom workshop papers (NeurIPS 2019–2022, ICLR 2023+) were not searched directly. A small continual or curriculum workshop paper could exist there.
- No quantitative forgetting numbers for emergent protocols were found anywhere.

## Q2. Transfer across tasks and games; emergent languages as pretraining

### Takeaway
Transfer of emergent languages **to natural-language tasks** is an active, benchmarked line (Li et al. 2020; Yao et al. 2022; Downey et al. 2023; XferBench 2024). Transfer **to new emergent-communication tasks** is shown mainly within one family: unseen attribute combinations, unseen concepts, rule variants, unseen teammates. No study found looks at adapting to whole new task types introduced over time.

### Cited Findings
- **Li, Ponti, Vulić & Korhonen (COLING 2020), "Emergent Communication Pretraining for Few-Shot Machine Translation"**: referential-game agents are used directly as pretrained components for NMT, giving +59.0% to +147.6% BLEU with only 500 NMT training instances, compared with a recurrent baseline. [checked-snippet] — [arXiv 2011.00890](https://arxiv.org/abs/2011.00890)
- **Yao, Yu, Zhang, Narasimhan, Tenenbaum et al. (ICLR 2022), "Linking Emergent and Natural Languages via Corpus Transfer"**: pretraining on an emergent-game corpus, then fine-tuning on natural language, reduces test perplexity by 24.6% on average versus training from scratch in a low-resource setting (2M natural-language tokens). It also proposes a translation-based metric for transferability. [checked-snippet] — [arXiv 2203.13344](https://arxiv.org/pdf/2203.13344.pdf); [ICLR 2022](https://www.iclr.cc/virtual/2022/poster/6044)
- A related corpus-transfer metric paper says the translation-based metric "highly correlates with downstream performance" while topographic similarity "shows much weaker correlation". The IBM page lists the venue as ACM CAIS 2026, which conflicts with the 2022 ICLR paper. The venue and year are unclear. [checked-snippet] — [IBM Research page](https://research.ibm.com/publications/linking-emergent-and-natural-languages-via-corpus-transfer)
- **Downey, Zhou, Liu & Steinert-Threlkeld (MRL workshop 2023), "Learning to Translate by Learning to Communicate"**: a multilingual pretrained model is embedded in an image-reference emergent-communication game. The arXiv v1 abstract reports one variant beating a back-translation baseline in 6 of 8 settings, with gains for Nepali and Sinhala. The camera-ready version reports four languages, so its claims differ from v1. [checked-snippet] — [ACL Anthology 2023.mrl-1.17](https://aclanthology.org/2023.mrl-1.17/); [arXiv 2207.07025](https://arxiv.org/abs/2207.07025)
- **Boldt & Mortensen (NAACL 2024), "XferBench"**: a benchmark that scores an emergent language by how much pretraining on its corpus helps human-language tasks (mean cross-entropy, lower is better). It needs only a text file of utterances. [checked-snippet] — [ACL 2024.naacl-long.82](https://aclanthology.org/2024.naacl-long.82); [arXiv 2407.03456](https://arxiv.org/abs/2407.03456)
- A 2025 follow-up uses XferBench as the objective for hyperparameter search over signalling games ("Searching for the Most Human-like Emergent Language"). [checked-snippet] — [arXiv 2510.03467](https://arxiv.org/html/2510.03467v1)
- A review of applications of deep-learning emergent communication (Boldt & Mortensen, 2024) exists. I did not read it this session. [checked-snippet] — [arXiv 2407.03302](https://arxiv.org/pdf/2407.03302)
- **Mu & Goodman (NeurIPS 2021), "Emergent Communication of Generalizations"**: instead of single referents, agents refer to *sets* (set-reference and concept games on ShapeWorld and CUB birds). Messages become more systematic and interpretable and generalize better to unseen concepts than in standard reference games. [paper existence checked-snippet; findings memory] — [arXiv 2106.02668](https://arxiv.org/html/2106.02668); [NeurIPS PDF](https://proceedings.neurips.cc/paper/2021/file/9597353e41e6957b5e7aa79214fcb256-Paper.pdf)
- **Guo et al. (2023), "Emergent Communication for Rules Reasoning"**: a two-stage curriculum training method. The emergent language is reported as compositional and transferable across attribute values and tasks. [checked-snippet] — [arXiv 2311.04474](https://arxiv.org/pdf/2311.04474)
- **CtD: Composition through Decomposition (2026)**: agents first learn a simpler (decomposed) task, then a complex one. This is framed as scaffolding or curriculum, and the paper argues that multiple targets in the decomposition step matter for compositionality to emerge. [checked-snippet] — [arXiv 2601.10169](https://arxiv.org/pdf/2601.10169)
- **Hazra et al. (2021)**, Comm-gSCAN: tests zero-shot generalization of compositional emergent protocols, e.g. "pull twice" after training on "pull" and "push twice". Their intrinsically motivated speaker matches a "perfect speaker". [checked-snippet] — [arXiv 2105.05069](https://arxiv.org/abs/2105.05069); [arXiv 2012.05011](https://arxiv.org/html/2012.05011v2)
- **Bullard et al. (2020)**: zero-shot emergent communication in embodied populations. Curricula (energy, torque) and explicit latent structure improve zero-shot coordination, and success drops on harder 10-intent tasks. [checked-snippet] — [arXiv 2010.15896](https://arxiv.org/abs/2010.15896)
- **Language-grounded MARL (2024)**: protocols aligned with LLM-generated language generalize zero-shot to unseen teammates and new task states. This is not from-scratch emergence, since the protocol is grounded in natural language. [checked-snippet] — [arXiv 2409.17348](https://arxiv.org/html/2409.17348)
- Rita et al. (NeurIPS 2022), "Emergent Communication: Generalization and Overfitting in Lewis Games": generalization failures in Lewis games are partly overfitting to co-adapted partners. [title checked-snippet; claim memory] — [arXiv 2209.15342](https://arxiv.org/pdf/2209.15342)
- Chaabouni et al. (ICLR 2022), "Emergent Communication at Scale": harder discrimination tasks and larger populations improve generalization to new inputs, and population effects depend on heterogeneity. [memory]

### Inferences
- "Zero-shot transfer to held-out tasks" has precedent only as held-out *combinations or values* within one game family (Hazra, Guo, Mu & Goodman). Held-out *task types* (a new game structure) are essentially untested in from-scratch neural emergent communication.
- XferBench gives a ready-made, cheap, standardized secondary measure of how "language-like" the expanding-world corpus is compared with the fixed-world corpus.

### Gaps
- I could not verify the exact numbers in Mu & Goodman or Chaabouni et al. this session.
- I found no study that measures *adaptation speed* (episodes to criterion) of a pretrained emergent protocol on a new game type against learning from scratch.

## Q3. Open-ended environments with communication; open-endedness research applied to language

### Takeaway
Open-endedness is a major 2024–2026 theme (Hughes et al. ICML 2024), and multi-step situated emergent-communication environments exist (Wolff et al. 2024). I found **no emergent-communication study in XLand-, Crafter/Craftax- or Minecraft-style procedurally expanding worlds**. Applying open-endedness to language is so far mostly position papers or LLM-ecology work.

### Cited Findings
- **Hughes, Dennis, Parker-Holder, Behbahani, Mavalankar, Shi, Schaul & Rocktäschel (ICML 2024 oral, PMLR 235:20597–20616), "Position: Open-Endedness is Essential for Artificial Superhuman Intelligence"**: defines open-endedness as observer-relative *novelty plus learnability*, where neither alone is enough, and argues that foundation models now make open-ended systems achievable. [checked-snippet] — [arXiv 2406.04268](https://arxiv.org/abs/2406.04268v1); [PMLR](https://proceedings.mlr.press/v235/hughes24a.html)
- **Wolff, Mayer, Bruni & Ohmer (arXiv Aug 2024), "Bidirectional Emergent Language in Situated Environments"** (the v1 title was "Emergent Language in Open-Ended Environments"): two cooperative multi-step environments (Multi-Agent Pong, Collectors). Communication is sparse and used mainly when coordination is needed, and spatial-location communication appears that classic reference games don't produce. Analysis uses saliency, perturbation and diagnostic classifiers. The abstract gives no numbers and the world does not expand over time. [checked-abstract] — [arXiv 2408.14649](https://arxiv.org/abs/2408.14649)
- **Wen, Wan & Zhang (arXiv Jan 2025), "Language Games as the Pathway to Artificial Superhuman Intelligence"**: a position paper with no experiments in the abstract. It proposes role fluidity, reward variety and "rule plasticity" (games whose rules evolve so they stay novel and learnable) to escape a "data reproduction trap". [checked-abstract] — [arXiv 2501.18924](https://arxiv.org/abs/2501.18924)
- **TerraLingua (2026)**: studies emergence and open-endedness in LLM agent ecologies without pre-specified objectives, and suggests adding new artifact types that change environment dynamics. [checked-snippet] — [arXiv 2603.16910](https://arxiv.org/pdf/2603.16910)
- An "engineered over emergent communication" grid study (2025) finds emergent communication viable but weaker than engineered messages as environments grow more complex. [checked-snippet] — [arXiv 2508.02912](https://arxiv.org/html/2508.02912v1)
- Procedural generation has been used for situated dialogue (LIGHT, ACL 2022) and for emergent NPC languages (IEEE CoG 2019), but not for expanding the concept or task inventory over time. [checked-snippet] — [ACL 2022.acl-long.557](https://aclanthology.org/2022.acl-long.557.pdf); [CoG 2019](https://ieee-cog.org/2019/papers/paper_251.pdf)

### Inferences
- The Hughes et al. "novelty + learnability" definition gives the expanding-world experiment a principled framing. The world schedule should keep producing novelty that the protocol can still learn. Their observer-relative view also supports human interpretability as one measure.
- The Wolff et al. finding of sparse communication used only when necessary is a warning: in an expanding world, new tasks must actually *require* communication, or vocabulary growth will not appear for trivial reasons.

### Gaps
- I did not find or verify any XLand/Craftax communication study. Searches returned nothing, which is weak evidence of absence.

## Q4. Vocabulary growth and open repertoires (coining words for new referents)

### Takeaway
Open-ended lexicon growth for new referents is **long established in the symbolic language-game tradition** (Steels' guessing and naming games: coin a word on failure, grow and prune categories by success). Recent human-experiment work shows that ad hoc conventions **transfer to new referents**. Neural emergent-communication work almost never lets vocabulary grow. It fixes |V| and message length.

### Cited Findings
- **Steels & Kaplan (1999), "Bootstrapping grounded word semantics"**: agents start with no designer-supplied ontology or lexicon. They grow and prune categories according to how well those categories succeed in the guessing game, and they bootstrap an open-ended set of meanings and words. [checked-snippet] — [VUB PDF](https://ai.vub.ac.be/sites/default/files/steels-ground1999.pdf)
- **Open-ended Naming Game**: an unlimited number of words can be invented, and a new word is coined when an agent's inventory is empty or communication fails. [checked-snippet] — [arXiv 0805.3681](https://arxiv.org/pdf/0805.3681); [arXiv 0902.2184](https://arxiv.org/pdf/0902.2184)
- A 2023 conceptual review of symbol-emergence models covers combining concepts across linked games, for example robots that build relational spatial vocabularies across several games. [checked-snippet] — [arXiv 2303.04544](https://arxiv.org/pdf/2303.04544)
- Standard neural emergent communication fixes a vocabulary V of |V| discrete units and messages of length L. [checked-snippet] — [arXiv 1906.02403 / referential-game literature](https://arxiv.org/pdf/1906.02403)
- **Ji, Bergey, Eliav, Artzi & Hawkins (Sept 2025)**: in human pairs, ad hoc conventions formed on one set of tangrams generalize to new images. The authors frame this as a design target for adaptive language agents. [checked-snippet] — [arXiv 2509.05566](https://arxiv.org/pdf/2509.05566)

### Inferences
- An expanding world needs a vocabulary and message space with headroom, such as a large |V| and variable length, or reuse is forced by capacity rather than chosen. Otherwise "reuse of existing structure for new meanings" is a capacity artefact. A useful control is to vary capacity, echoing Talebirad et al. 2026 (below), who found surplus capacity helped.
- Steels-style agents are the natural baseline for "new words coined for new referents". The experiment's new element is neural agents with no built-in coin-on-failure rule, so the result should be framed against that baseline.

### Gaps
- No 2023–2026 Kirby or Smith lab paper on lexicon expansion to new referents was found. This lab was not searched directly.

## Q5. LLM agents and invented languages or conventions that adapt (2024–2026)

### Takeaway
LLM work in 2024–2026 covers convention formation in populations, repeated-reference adaptation, and LLM agents playing Lewis games with memory. **None found tests an LLM-invented protocol being extended to new tasks or a growing world.**

### Cited Findings
- **Talebirad, Redman, Parsaee & Zaiane (arXiv 2607.00233, June 2026), "From Signals to Structure"**: LLM agents play Lewis signalling games with five memory architectures across channel capacities. Memory architecture matters more than channel capacity. A persistent private notebook gives the most reliable coordination (0.867 ± 0.023 at capacity 25). Stateless agents degrade as the vocabulary outgrows their context window. The information-bottleneck prediction (optimal capacity = number of objects) failed: capacity 8 was fragile and surplus capacity helped. [checked-abstract] — [arXiv 2607.00233](https://arxiv.org/abs/2607.00233)
- Ashery, Aiello & Baronchelli (Science Advances 2025, 11(20):eadu9368), "Emergent social conventions and collective bias in LLM populations": LLM populations converge on shared naming conventions, and collective biases and committed-minority tipping occur. [citation checked-snippet; findings memory]
- Trained LLM speakers form ad hoc conventions in repeated reference games and use fewer words with people (Oct 2025). [checked-snippet] — [arXiv 2510.24023](https://arxiv.org/html/2510.24023v1)
- Multimodal LLMs can succeed at reference games *without* human-like partner-specific conventions, keeping effort fixed (June 2026). Another 2026 study finds that alignment needs more than mimicking earlier interactions. [checked-snippet] — [arXiv 2606.08081](https://arxiv.org/html/2606.08081); [arXiv 2602.08208](https://arxiv.org/pdf/2602.08208v1)
- "Talk Less, Interact Better" (2024) benchmarks in-context conversational adaptation of multimodal LLMs in repeated reference games, and finds that current models largely do not become more efficient. [title checked-snippet; finding memory] — [arXiv 2408.01417](https://arxiv.org/pdf/2408.01417)
- A ResearchGate page (Jan 2025) claims agents spontaneously developed grammar-like hierarchies. It gives no clear method and is **unreliable**. [checked-snippet] — [ResearchGate](https://www.researchgate.net/publication/388103504_Emergent_Communication_Protocols_in_Multi-Agent_Systems_How_Do_AI_Agents_Develop_Their_Languages)

### Inferences
- LLM agents bring in human linguistic priors, so they conflict with the owner's "from scratch, no built-in linguistic structure" goal. They fit only as a logged, controlled comparison arm, consistent with the project's allowance for smarter learners.

### Gaps
- I did not find Hawkins-lab 2024–2026 work in which LLM *agents* invent protocols for growing task sets.

## Verdict on the "expanding world" experiment

- **Verdict: partly done in pieces. The specific combination appears novel**, with moderate confidence given the limited search.
  - Done: from-scratch lexicon growth for new referents (symbolic: Steels), zero-shot compositional generalization within one game family (neural), curricula that help compositionality (neural: Guo 2023, CtD 2026, Bullard 2020), drift under new pressure (neural, with natural-language seeds), emergent-to-natural transfer as a quality measure (XferBench), and human conventions extending to new referents.
  - Not found: neural agents from scratch in a world where new object types, attributes, relations *and task types* are added over time, compared with a fixed-world control, with vocabulary-growth, reuse, adaptation-speed and held-out-task-type measures.
- Established: emergent protocols overfit to partners and drift under task reward. Compositional structure helps generalization and teachability. Situated languages are sparse.
- Contested: whether compositionality (topographic similarity) predicts generalization or transfer (Yao/Rossiello say topographic similarity correlates weakly with transfer). Whether LLM agents form real conventions.
- Open: protocol forgetting and expansion, how new meanings get encoded (new symbols or recombination), and whether an expanding world produces richer or more reusable languages than a fixed world.
- Design cautions from the literature:
  1. Separate network plasticity loss from linguistic failure.
  2. Give the channel capacity headroom so reuse is not forced.
  3. Make new tasks require communication.
  4. Use a cumulative-world fresh-start control and a fixed-world control.
  5. Run XferBench on the corpora as a secondary measure.
- Before claiming novelty, check EmeCom workshop proceedings and the Semantic Scholar citations of Mu & Goodman 2021 and of arXiv 2004.04722.
