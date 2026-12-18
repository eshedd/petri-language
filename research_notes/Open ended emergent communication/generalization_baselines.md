# Neural emergent communication for generalization and compositionality: baselines, toolkits, metrics, levers, failure modes, scale (state as of 2026-12-17)

Tags used on every claim:
- **[checked]** means I read it this session in a primary source (arXiv abstract or page, proceedings page, GitHub page, Hugging Face page) or a close secondary summary. Where a secondary summary was used, that is stated.
- **[memory]** means it comes from my training knowledge and was NOT re-verified this session. Treat [memory] numbers and setup details as leads to check before you rely on them. The URL given with a [memory] claim is my best-known pointer, not a confirmation.

Research budget note: this is a focused pass of about 20 tool calls. Coverage of 2024–2026 is a sample, not exhaustive. Many full-text quantitative details (exact accuracies, setups) could not be pulled because arXiv PDFs did not parse. Those are marked as gaps or [memory].

---

## Q1. Baselines and toolkits: what to reproduce, and with what code

### Takeaway
The standard calibration baseline is still the Chaabouni et al. (ACL 2020) attribute-value reconstruction game with held-out combinations, implemented in EGG (`egg/zoo/compo_vs_generalization`). **But EGG was archived (read-only) on 10 Aug 2026**, so pin a commit and expect no upstream fixes. Newer infrastructure (ELCC corpora, XferBench) evaluates and collects emergent languages. It does not replace a training baseline.

### Cited Findings
- **EGG status [checked]:** The facebookresearch/EGG repo "was archived by the owner on Aug 10, 2026" and is read-only. `egg/zoo` contains `compo_vs_generalization`, `compo_vs_generalization_ood`, `compositional_efficiency`, `language_bottleneck`, `channel`, `pop`, `emcom_as_ssl`, `objects_game`, `signal_game`, `basic_games`, `simclr`, `dsprites_bvae`, and others — [GitHub EGG zoo](https://github.com/facebookresearch/EGG/tree/main/egg/zoo)
- **EGG paper [memory]:** Kharitonov, Chaabouni, Bouchacourt, Baroni, "EGG: a toolkit for research on Emergence of lanGuage in Games", EMNLP-IJCNLP 2019 demo, arXiv 1907.00852. PyTorch; supports Gumbel-softmax and REINFORCE senders/receivers and single-symbol or variable-length (RNN) messages — [arXiv 1907.00852](https://arxiv.org/abs/1907.00852)
- **Chaabouni et al. 2020 [checked, abstract]:** "Compositionality and Generalization in Emergent Languages," Chaabouni, Kharitonov, Bouchacourt, Dupoux, Baroni, ACL 2020 (pp. 4427–4442). Findings: (1) given "sufficiently large input spaces," emergent languages refer to novel composite concepts; (2) "no correlation" between their compositionality metrics and generalization; (3) compositionality is not necessary for generalization but gives an advantage in transmission, because more compositional languages are learned more easily by new learners, including ones with different architectures. Introduces posdis and bosdis (disentanglement-inspired metrics) — [arXiv 2004.09124](https://arxiv.org/abs/2004.09124), [ACL Anthology](https://aclanthology.org/2020.acl-main.407)
- **Chaabouni 2020 setup [memory]:** Sender sees a concatenation of one-hot vectors for n_attributes attributes with n_values values each (e.g., 2 attributes × up to 100 values, and other configurations). Messages are fixed-length (around 2–3 symbols) over a vocabulary of tens to a hundred symbols. Training is REINFORCE with GRU agents. The receiver reconstructs every attribute. About 10% of attribute combinations are held out for the test set. Generalization emerged only when the input space was large. Verify the exact grid in the PDF before reproducing — [arXiv PDF](https://arxiv.org/pdf/2004.09124)
- **posdis/bosdis definitions [memory]:** posdis, for each message position, is the gap between the highest and second-highest mutual information of that position with any attribute, normalized by the position's entropy, then averaged. bosdis is the analog over symbol counts (bag-of-symbols), aimed at order-independent compositionality. TopSim is the Spearman correlation between pairwise meaning distances (Hamming) and message distances (edit distance), from Brighton & Kirby 2006 and Lazaridou et al. 2018 — [arXiv 2004.09124](https://arxiv.org/abs/2004.09124)
- **ELCC [checked]:** Boldt & Mortensen (CMU), "ELCC: the Emergent Language Corpus Collection," arXiv 2407.04158 (July 2024). v1 has 73 corpora from 7 open-source emergent communication systems. A later version and summary cite 8 systems. Each variant (seed, message length, and so on) has a corpus file and metadata (size, entropy, average message length). Hosted on Hugging Face `bboldt/elcc` under CC-BY-4.0, with wrapper code to rerun the generating systems — [arXiv 2407.04158](https://arxiv.org/html/2407.04158v2), [HF dataset](https://huggingface.co/datasets/bboldt/elcc)
- **XferBench [checked]:** Boldt & Mortensen, NAACL 2024 (arXiv 2407.03456). It scores an emergent language by corpus transfer: pretrain on the emergent-language corpus, fine-tune on a human-language task, and measure the downstream benefit. It extends Yao et al. 2022. Ships as a Python package that needs only a text file of utterances — [ACL Anthology 2024.naacl-long.82](https://aclanthology.org/2024.naacl-long.82), [arXiv 2407.03456](https://arxiv.org/abs/2407.03456)
- **"Searching for the Most Human-like Emergent Language" [checked, abstract]:** Boldt & Mortensen, EMNLP 2025 (arXiv 2510.03467). Hyperparameter search over a signalling-game environment with XferBench as the objective. Claims state-of-the-art human-likeness; entropy predicts transfer performance; consistent with prior findings that emergent communication minimizes entropy — [arXiv 2510.03467](https://arxiv.org/abs/2510.03467)
- **Boldt & Mortensen review [checked: exists, search result only]:** "A Review of the Applications of Deep Learning-Based Emergent Communication," arXiv 2407.03302 (2024; TMLR [memory]) — [arXiv 2407.03302](https://arxiv.org/abs/2407.03302)
- **Other toolkits [memory]:** ReferentialGym (Denamganaï & Walker), a PyTorch framework for visual referential games, used for their systematic-generalization studies. Rita et al. population code, believed to be at github.com/MathieuRita (repo name unverified). DeepMind's "emergent communication at scale" code, possibly in `google-deepmind/emergent_communication_at_scale` in JAX (unverified) — [ReferentialGym GitHub](https://github.com/Near32/ReferentialGym)

### Inferences
- Best calibration target: reproduce Chaabouni 2020 `compo_vs_generalization` from a pinned EGG commit. It is small (attribute-value, RNN, CPU-feasible), has published numbers, and has metric code (TopSim, posdis, bosdis) built in. Then add Rita 2022's listener-reset/early-stopping control, which comes from the same research lineage and directly targets generalization.
- Because EGG is archived, vendor the relevant ~1–2k lines (game, sender/receiver wrappers, metrics) into the project and pin the PyTorch version. Do not depend on pip-installed upstream.
- ELCC and XferBench are useful later as an external "is this language human-like or structured" check on the project's corpora. They are not generalization baselines.

### Gaps
- I could not extract the exact Chaabouni 2020 hyperparameter grid or numbers this session (the PDF did not parse). Pull them from the paper and the `compo_vs_generalization` README before claiming a reproduction.
- I did not verify EGG's last-commit date or license. The page did not show them; MIT is [memory].
- I found no confirmed 2025–2026 *training* benchmark for compositional generalization in emergent communication that has replaced EGG games. If one exists, I missed it.

---

## Q2. Generalization findings (foundations and 2022–2026)

### Takeaway
Established: (a) generalization to held-out combinations emerges in large enough input spaces without explicit compositional pressure; (b) standard compositionality metrics correlate poorly with generalization in uncontrolled training; (c) a large part of the poor generalization and compositionality comes from **speaker–listener co-adaptation overfitting**, and controlling it (listener early stopping or resets) restores both and makes them correlate. Contested: whether compositionality is needed at all. Open: generalization to genuinely new *tasks* or *concept types*. Recent work (2025–2026) is mostly on decomposition and codebooks, test-time adaptation, and LLM-based agents.

### Cited Findings
**Foundations**
- **Kharitonov & Baroni 2020 [checked, summary]:** "Emergent Language Generalization and Acquisition Speed are not tied to Compositionality" (arXiv 2004.03420; BlackboxNLP 2020 [memory]). Depending on the task, noncompositional languages can show equal or better generalization and acquisition speed than compositional ones — [arXiv 2004.03420](https://arxiv.org/abs/2004.03420v2)
- **Chaabouni et al. 2020 [checked]:** as in Q1. Generalization emerges, is uncorrelated with compositionality, and compositionality aids transmission — [arXiv 2004.09124](https://arxiv.org/abs/2004.09124)
- **Kottur et al. 2017 [memory]:** "Natural Language Does Not Emerge 'Naturally' in Multi-Agent Dialog," EMNLP 2017. Compositional protocols appeared only when vocabulary was restricted and the listener's memory was limited. This is the original "bottleneck" lever result — [arXiv 1706.08502](https://arxiv.org/abs/1706.08502)
- **Lazaridou et al. 2018 [memory]:** "Emergence of Linguistic Communication from Referential Games with Symbolic and Pixel Input," ICLR 2018. Introduced TopSim to EC. Structure is weaker with pixel input — [arXiv 1804.03984](https://arxiv.org/abs/1804.03984)
- **Li & Bowling 2019 [memory]:** "Ease-of-Teaching and Language Structure from Emergent Communication," NeurIPS 2019. Periodically resetting the listener (new learners) favors languages that are easier to teach, which are more compositional (higher TopSim), and improves generalization — [arXiv 1906.02403](https://arxiv.org/abs/1906.02403)
- **Ren et al. 2020 [memory]:** "Compositional Languages Emerge in a Neural Iterated Learning Model," ICLR 2020. Generations alternate between an imitation phase (new agents learn from the previous speaker's data with a limited number of steps), an interaction phase, and transmission. TopSim rises across generations and validation accuracy improves. Relies on the learning-speed advantage of compositional languages — [arXiv 2002.01365](https://arxiv.org/abs/2002.01365)

**2021–2023**
- **Kuciński et al. 2021 [memory]:** "Catalytic Role of Noise and Necessity of Inductive Biases in the Emergence of Compositional Communication," NeurIPS 2021. Channel noise plus suitable architectural inductive biases (e.g., listener structure) produced more compositional and better-generalizing protocols; noise alone was insufficient — [arXiv 2111.06464](https://arxiv.org/abs/2111.06464)
- **Rita, Strub, Grill, Pietquin, Dupoux 2022 [checked, abstract via search]:** "On the Role of Population Heterogeneity in Emergent Communication," ICLR 2022. Reproduces the null effect of population size in homogeneous populations. Adding heterogeneity (different learning speeds across agents) makes larger communities develop more systematic, structured languages — [arXiv 2204.12982](https://arxiv.org/abs/2204.12982)
- **Chaabouni et al. 2022 [checked, abstract and summaries]:** "Emergent Communication at Scale," ICLR 2022 (spotlight). Scales dataset, task difficulty (many distractors, natural images), and population size. Larger populations "do not induce robust emergent protocols with high generalization performance"; little to no systematic benefit from population size. RL training becomes unstable on harder image tasks but responds to standard stabilizers. **TopSim does not correlate with generalization on natural images.** Explores voting and imitation to use populations — [ICLR 2022 poster](https://www.iclr.cc/virtual/2022/poster/6459), [paper text](https://object.cloud.sdsc.edu/v1/AUTH_da4962d3368042ac8337e2dfdd3e7bf3/ml-papers-txt/ICLR/2022/emergent_communication_at_scale__d7f9d37e.txt)
  - [memory] The game difficulty knob there was the number of distractors (up to many thousands) on ImageNet and CelebA with a pretrained frozen vision encoder. Harder discrimination improved generalization more than population size did.
- **Rita, Tallec, Michel, Grill, Pietquin, Dupoux, Strub 2022 [checked]:** "Emergent Communication: Generalization and Overfitting in Lewis Games," NeurIPS 2022 (arXiv 2209.15342). Decomposes the Lewis objective into an **information loss** and a **co-adaptation loss**. Co-adaptation overfits severely while information loss generalizes well. Controlling co-adaptation overfitting makes languages more compositional and better at generalizing — [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2022/hash/093b08a7ad6e6dd8d34b9cc86bb5f07c-Abstract.html), [arXiv](https://arxiv.org/abs/2209.15342)
  - Details from the alphaXiv summary [checked, secondary]: co-adaptation is estimated with probe listeners trained to optimality on frozen speakers. Listener variants compared: continuous, partial (periodic reinitialization plus a fixed number of steps), and early stopping on validation. **Listener early stopping worked best.** The number of listener training steps has a U-shaped relation to language quality. Once overfitting is controlled, generalization and compositionality are "strongly positively correlated" — [alphaXiv overview](https://alphaxiv.org/overview/2209.15342v2)
  - [memory] Setup: reconstruction-style game on attribute-value objects, also referential variants, with REINFORCE.
- **Auersperger & Pecina 2022 [checked: exists]:** "Defending Compositionality in Emergent Languages," NAACL 2022 SRW (arXiv 2206.04751). [memory] Argues that the "compositionality not needed for generalization" conclusions stem partly from setups and metrics, and that with appropriate setups compositional languages do generalize better — [arXiv 2206.04751](https://arxiv.org/abs/2206.04751)
- **Xu, Niethammer, Raffel 2022 [memory]:** "Compositional Generalization in Unsupervised Compositional Representation Learning: A Study on Disentanglement and Emergent Language," NeurIPS 2022. On dSprites/MPI3D-style data, neither disentanglement nor emergent-language (TopSim) scores reliably predicted downstream compositional generalization from the representations — [arXiv 2210.00482](https://arxiv.org/abs/2210.00482)
- **Denamganaï & Walker 2020–2023 [memory]:** studies of systematic generalization in visual referential games with ST-Gumbel-softmax. Findings: systematicity on held-out combinations is low in pixel-based games, and generalization is sensitive to the distractor sampling scheme. Introduced ReferentialGym — [arXiv 2012.10776](https://arxiv.org/abs/2012.10776)
- **Conklin & Smith 2023 [memory]:** "Compositionality With Variation Reliably Emerges in Neural Networks," ICLR 2023. Emergent languages are often compositional but with *variation* (synonymy, variable order), which standard metrics such as TopSim and posdis penalize. With variation-aware measures, compositional structure is common, and variation decreases with pressures such as larger populations or learning biases — [OpenReview](https://openreview.net/forum?id=-Yzz6vlX7V-)
- **Mu & Goodman 2021 [memory]:** "Emergent Communication of Generalizations," NeurIPS 2021. Set-reference and concept games, where the target is a *set* or *concept* rather than a single object, yield more systematic, interpretable, and generalizing languages than single-object reference games — [arXiv 2106.02668](https://arxiv.org/abs/2106.02668)
- **Ueda & Washio / Ueda et al. [memory]:** studies of word segmentation in emergent languages (Harris's articulation scheme, ICLR 2023) and "Lewis's Signaling Game as beta-VAE for Natural Word Lengths and Segments" (ICLR 2024). Reformulating the objective as a beta-VAE with an appropriate prior over messages yields more natural message lengths and segments — [arXiv 2311.04453](https://arxiv.org/abs/2311.04453)
- **Galke & Raviv 2024 [checked, abstract]:** "Learning and Communication Pressures in Neural Networks: Lessons from Emergent Communication," *Language Development Research* 5(1):116–143 (arXiv 2403.14427). Reviews three human/agent mismatches that were resolved by adding theoretically motivated inductive biases. Key pressures: communicative success, production effort, learnability, and other psycho- and sociolinguistic factors — [arXiv 2403.14427](https://arxiv.org/abs/2403.14427)

**2025–2026 (recent)**
- **Elberg, del Rio, Petrache, Parra 2025 [checked, abstract]:** "A Compressive-Expressive Communication Framework for Compositional Representations" (CELEBI; arXiv 2501.19182, v4 Nov 2025). A downstream summary lists it as NeurIPS 2025, but the arXiv page shows no venue, so treat the venue as unconfirmed. A reconstruction game with iterated learning plus (i) progressive decoding (partial reconstruction after each symbol), (ii) final-state imitation (new generations imitate *reconstructions*, not messages), and (iii) pairwise-distance maximization between messages. Reports better efficiency, reconstruction, and TopSim than prior discrete frameworks on Shapes3D and MPI3D. Authors note they evaluated only compositional generalization and reconstruction, not robustness or interpretability — [arXiv 2501.19182](https://arxiv.org/abs/2501.19182)
- **Carmeli, Meir, Belinkov 2026 [checked, abstract]:** "CtD: Composition through Decomposition in Emergent Communication," arXiv 2601.10169 (Jan 2026). Two steps: *Decompose* learns a discrete codebook of basic concepts in a multi-target coordination game; *Compose* reuses the codebook to describe novel images. Generalization is sometimes zero-shot. The venue is unclear: one search snippet says "ICLR 2025 conference paper," but the arXiv page lists no venue. No numbers extracted — [arXiv 2601.10169](https://arxiv.org/abs/2601.10169)
- **Samiei, Jamalkhah, Soleymani Baghshah 2026 [checked, abstract]:** "Towards Test-Time Adaptation for Emergent Language under Complexity Shifts," arXiv 2611.37985 (Oct 2026). Fixed senders cannot become more informative when test inputs are harder or distractors more confusable. A sender-side test-time optimization using only the sender's self-play objective, with a Vector-Quantized Emergent Language (VQ-EL) architecture, allows variable-length descriptions and consistently improves accuracy under complexity shift. Code on GitHub. No numbers on the abstract page — [arXiv 2611.37985](https://arxiv.org/abs/2611.37985)
- **Toquebiau, Botoko Ekila, Van Eecke, Beuls 2026 [checked, abstract]:** "Cultural Evolution Drives the Emergence of Conventions in Neural Emergent Communication," EMNLP 2026 (pp. 32202–32223; arXiv 2611.00006). Critiques common setups (speak-only or listen-only agents, two-agent populations, shared representations). Trains populations of **bidirectional** agents fully distributed on a referential game. Works on several image datasets, scales to large populations, and more conventional languages are easier to learn, which gives an advantage in cultural transmission. No numbers on the abstract page — [arXiv 2611.00006](https://arxiv.org/abs/2611.00006)

### Inferences
- The most defensible default story: generalization failure in small two-agent games is substantially an *optimization and overfitting* artifact (co-adaptation). Fix that first (Rita 2022) before attributing results to "the language."
- "Compositionality is not necessary for generalization" (Chaabouni 2020; Kharitonov & Baroni 2020) and "compositionality correlates with generalization once overfitting is controlled" (Rita 2022) are compatible. Uncontrolled training produces idiosyncratic but working codes. Report both metrics and do not use TopSim as a proxy for generalization.
- Recent methods (CtD, CELEBI, VQ-EL TTA) all add *structured* bottlenecks or decoders: codebooks, progressive decoding, vector quantization. Some of these would count as "built-in linguistic structure" for this project and should be logged as deviations.

### Gaps
- I did not extract quantitative results for Rita 2022 (NeurIPS), Chaabouni 2022, CELEBI, CtD, or the TTA paper. The full texts are needed.
- I did not verify Conklin & Smith 2023, Kuciński 2021, Xu 2022, Denamganaï & Walker, or Ueda this session.
- I found no 2024–2026 paper that tests generalization to genuinely *new tasks*, as opposed to new attribute combinations or harder distractors. This looks open, and directly relevant to the "expanding world" plan.

---

## Q3. Known levers and their measured effects

### Takeaway
Reliable levers for compositionality and generalization: **listener resets / early stopping (control co-adaptation)**, **iterated learning with a limited imitation budget**, **population heterogeneity** (not size alone), **larger input spaces and harder discrimination (more distractors)**, **set or concept targets**, and **channel noise plus inductive biases**. Weak or unreliable alone: homogeneous population size, vocabulary size, and message length. The optimization choice (Gumbel-softmax vs REINFORCE) matters mostly for stability and speed.

### Cited Findings
| Lever | Effect | Status |
|---|---|---|
| Listener early stopping / periodic reset | Best fix for co-adaptation overfitting. Improves generalization and compositionality; U-shaped in listener steps | [checked] Rita et al. 2022 NeurIPS — [arXiv 2209.15342](https://arxiv.org/abs/2209.15342), [alphaXiv](https://alphaxiv.org/overview/2209.15342v2) |
| Listener resets (ease of teaching) | Higher TopSim and better generalization | [memory] Li & Bowling 2019 — [arXiv 1906.02403](https://arxiv.org/abs/1906.02403) |
| Neural iterated learning | TopSim rises over generations. The imitation budget must be limited so learnability bias bites | [memory] Ren et al. 2020 — [arXiv 2002.01365](https://arxiv.org/abs/2002.01365); also used in CELEBI 2025 [checked] — [arXiv 2501.19182](https://arxiv.org/abs/2501.19182) |
| Population size (homogeneous) | No robust gain in generalization | [checked] Chaabouni et al. 2022 — [ICLR](https://www.iclr.cc/virtual/2022/poster/6459); Rita et al. ICLR 2022 — [arXiv 2204.12982](https://arxiv.org/abs/2204.12982) |
| Population heterogeneity (learning-speed differences) | Larger populations then become more systematic and structured | [checked, abstract] Rita et al. ICLR 2022 — [arXiv 2204.12982](https://arxiv.org/abs/2204.12982) |
| Bidirectional agents, fully distributed populations | Conventions emerge; conventional languages are easier to learn and transmit | [checked, abstract] Toquebiau et al. EMNLP 2026 — [arXiv 2611.00006](https://arxiv.org/abs/2611.00006) |
| Input-space size | Generalization emerges only with large enough input spaces | [checked] Chaabouni et al. 2020 — [arXiv 2004.09124](https://arxiv.org/abs/2004.09124) |
| Task difficulty / many distractors | Main driver in image games; TopSim decouples from generalization there | [checked partly, memory for the distractor detail] Chaabouni et al. 2022 |
| Set or concept targets | More systematic, generalizing language | [memory] Mu & Goodman 2021 — [arXiv 2106.02668](https://arxiv.org/abs/2106.02668) |
| Channel noise plus inductive biases | Noise is "catalytic" but needs biases | [memory] Kuciński et al. 2021 — [arXiv 2111.06464](https://arxiv.org/abs/2111.06464) |
| Vocabulary or listener-memory bottleneck | Compositionality appeared only under restriction | [memory] Kottur et al. 2017 — [arXiv 1706.08502](https://arxiv.org/abs/1706.08502) |
| Message length cost / speaker laziness + listener impatience | Fixes anti-efficient encoding; yields Zipf-like length–frequency (ZLA) | [memory] Chaabouni et al. 2019 "Anti-efficient encoding" (NeurIPS) — [arXiv 1905.12561](https://arxiv.org/abs/1905.12561); Rita et al. 2020 "LazImpa" (CoNLL) — [arXiv 2010.01878](https://arxiv.org/abs/2010.01878) |
| Beta-VAE objective with message prior | More natural word lengths and segments | [memory] Ueda et al. ICLR 2024 — [arXiv 2311.04453](https://arxiv.org/abs/2311.04453) |
| Compression-expression trade-off, progressive decoding, message diversity | Better TopSim and efficiency on Shapes3D/MPI3D | [checked, abstract] Elberg et al. 2025 — [arXiv 2501.19182](https://arxiv.org/abs/2501.19182) |
| Gumbel-softmax vs REINFORCE | GS: lower variance and faster, but the receiver can exploit soft relaxations unless straight-through is used. REINFORCE: needs baselines and entropy regularization | [memory] EGG docs; Denamganaï & Walker |
| Entropy | Emergent languages minimize entropy; entropy predicts XferBench transfer | [checked] Boldt & Mortensen 2025 — [arXiv 2510.03467](https://arxiv.org/abs/2510.03467); [memory] Kharitonov et al. ICML 2020 "Entropy minimization in emergent languages" — [arXiv 1905.13687](https://arxiv.org/abs/1905.13687) |
| Discrete vs continuous channel | Continuous channels hit easily but lose discreteness and interpretability; VQ/codebook channels are a middle ground | [memory]; VQ-EL [checked] — [arXiv 2611.37985](https://arxiv.org/abs/2611.37985) |
| Contrastive (referential) vs reconstruction objective | Reconstruction demands full information and gives cleaner held-out-combination tests. Referential games are only as informative as the distractors require, so they risk underspecification | [memory] general literature; Rita 2022 analyses both [memory] |

### Inferences
- Default lever set for the baseline-plus-expanding-world plan: (1) listener early stopping or periodic listener reset; (2) optional iterated-learning generations with a limited imitation budget; (3) population with heterogeneous learning rates; (4) reconstruction objective on large attribute-value spaces, or referential games with many distractors; (5) small channel noise. Log each as an explicit switch so its effect can be ablated, in line with the project's "use as levers, not rediscover" aim.
- Length cost and laziness/impatience matter for efficiency and Zipf properties, not primarily for generalization.

### Gaps
- I found no effect-size table comparing levers on the same benchmark. Measured magnitudes vary by setup.
- The precise Gumbel vs REINFORCE generalization comparison was not verified this session.

---

## Q4. Failure modes and fixes

### Takeaway
The main failure modes are co-adaptation overfitting (idiosyncratic, non-transferable codes), degenerate or underspecified protocols (codes that exploit low-level features or distractor sampling), anti-efficient encoding, entropy collapse, language drift when combined with natural language, and metric illusions (TopSim high or low independent of generalization).

### Cited Findings
- **Co-adaptation overfitting [checked]:** Co-adaptation loss overfits severely. Fix: listener early stopping or partial reinitialization — [arXiv 2209.15342](https://arxiv.org/abs/2209.15342), [alphaXiv](https://alphaxiv.org/overview/2209.15342v2)
- **Metric illusion [checked]:** TopSim does not correlate with generalization on natural images (Chaabouni 2022), and compositionality metrics do not correlate with generalization in attribute-value games (Chaabouni 2020) — [ICLR 2022](https://www.iclr.cc/virtual/2022/poster/6459), [arXiv 2004.09124](https://arxiv.org/abs/2004.09124)
- **Metrics penalize variation [memory]:** TopSim and posdis under-detect compositionality with synonymy or variable order — Conklin & Smith 2023 — [OpenReview](https://openreview.net/forum?id=-Yzz6vlX7V-)
- **RL instability in hard image games [checked]:** responds to established stabilizers — [ICLR 2022 poster](https://www.iclr.cc/virtual/2022/poster/6459)
- **Anti-efficient encoding [memory]:** Without a length cost, speakers use maximal-length messages and frequent meanings do not get short codes. Fix: length penalty or LazImpa — [arXiv 1905.12561](https://arxiv.org/abs/1905.12561), [arXiv 2010.01878](https://arxiv.org/abs/2010.01878)
- **Pixel-feature exploitation [memory]:** Bouchacourt & Baroni 2018, "How agents see things," EMNLP. Agents can succeed by communicating about low-level pixel statistics. Shown with noise images — [arXiv 1808.10696](https://arxiv.org/abs/1808.10696)
- **Language drift [memory]:** When agents are pretrained on natural language and fine-tuned with self-play, language drifts. Fixes: grounding or auxiliary LM losses (Lee, Cho, Kiela 2019, [arXiv 1909.04499](https://arxiv.org/abs/1909.04499)); seeded iterated learning (Lu et al. 2020, ICML, [arXiv 2003.12694](https://arxiv.org/abs/2003.12694)); mixing supervised and self-play updates (Lowe et al. 2020 ICLR, [arXiv 2002.01093](https://arxiv.org/abs/2002.01093))
- **Fixed sender under complexity shift [checked]:** Senders cannot become more informative at test time. Fix: sender-side test-time adaptation (VQ-EL) — [arXiv 2611.37985](https://arxiv.org/abs/2611.37985)
- **Unrealistic setups [checked, abstract]:** One-directional roles, two-agent populations, and shared representations hinder the study of cultural evolution — [arXiv 2611.00006](https://arxiv.org/abs/2611.00006)

### Inferences
- In the expanding-world plan, "fixed sender under complexity shift" is the expected failure: a protocol sized for the old world will underspecify the new one. Plan to measure message informativeness, not just accuracy, when the world grows.

### Gaps
- No systematic catalog of degenerate protocols with frequencies was found.

---

## Q5. Recent directions 2024–2026 (LLM priors, translation, pretraining data, scale)

### Takeaway
Three active threads: (1) emergent languages as pretraining data or measured by transfer to human language (XferBench, ELCC, HPO for human-likeness); (2) LLMs as agents in referential and iterated-learning games; (3) scaled, distributed, bidirectional populations and cultural evolution. None of these yet shows from-scratch agents generalizing to new *tasks*.

### Cited Findings
- **Corpus transfer [checked]:** XferBench (NAACL 2024) builds on Yao et al. 2022 corpus transfer. The 2025 HPO search finds entropy predicts transfer — [ACL Anthology](https://aclanthology.org/2024.naacl-long.82), [arXiv 2510.03467](https://arxiv.org/abs/2510.03467)
- **Yao et al. 2022 [memory]:** "Linking Emergent and Natural Languages via Corpus Transfer," ICLR 2022. Pretraining on emergent-language corpora helps low-resource LM and captioning — [arXiv 2203.13344](https://arxiv.org/abs/2203.13344)
- **LLMs in referential games [checked, summary]:** Kouwenhoven, Peeperkorn, Verhoef, "Searching for Structure: Investigating Emergent Communication with Large Language Models," arXiv 2412.07646 (Dec 2024, v3; COLING 2025 [memory]). Initially holistic languages become more structured when optimized for LLM biases in a referential game — [arXiv 2412.07646](https://arxiv.org/html/2412.07646v3)
- **Frozen LLMs via prompt optimization [checked: exists, snippet only]:** "Communication between Frozen Large Language Models via Prompt Optimization in a Referential Game," arXiv 2609.31989 (2026). The snippet mentions a frozen Llama-3-70B playing both roles. Not otherwise verified — [arXiv 2609.31989](https://arxiv.org/pdf/2609.31989)
- **Scale and populations [checked]:** Chaabouni 2022 (population size not enough); Toquebiau et al. 2026 (large distributed bidirectional populations) — [ICLR 2022](https://www.iclr.cc/virtual/2022/poster/6459), [arXiv 2611.00006](https://arxiv.org/abs/2611.00006)
- **Agenda paper [checked: exists]:** "Semantic Communication meets System 2 ML: How Abstraction, Compositionality and Emergent Languages Shape Intelligence," arXiv 2505.20964 (May 2025). A position or agenda piece, not experimental — [arXiv 2505.20964](https://arxiv.org/abs/2505.20964)
- **Translation of emergent language to natural language [memory]:** e.g., Andreas, Dragan, Klein 2017 "Translating Neuralese" (ACL); later work on unsupervised translation of emergent languages using captioning-style grounding. Not verified this session — [arXiv 1704.06960](https://arxiv.org/abs/1704.06960)

### Inferences
- LLM-prior approaches conflict with the project's "no built-in linguistic structure" goal. They are useful only as a contrast condition or as an evaluator (e.g., an LLM judge for interpretability), and should be logged as such.
- XferBench is a cheap external test of "how language-like" the project's corpora are. It requires GPU fine-tuning (see Q6).

### Gaps
- I could not verify a 2025–2026 scaling-law-style study for emergent communication (accuracy and generalization vs agents, parameters, steps). I found none.
- The status of emergent-to-natural-language translation work after 2023 was not verified.

---

## Q6. Metrics, recommendations, and compute

### Takeaway
Use held-out-combination accuracy as the primary metric, plus TopSim, posdis, and bosdis, and report them separately because they can disagree. Add a co-adaptation probe (a fresh listener trained on the frozen speaker), ease of learning by new learners, and entropy and message length. Calibration in attribute-value games is cheap (CPU-scale). Image-based and population-at-scale work needs a GPU.

### Cited Findings
- **Metric disagreement [checked]:** compositionality metrics are uncorrelated with generalization (Chaabouni 2020); TopSim is uncorrelated on natural images (Chaabouni 2022); they correlate once co-adaptation overfitting is controlled (Rita 2022) — [arXiv 2004.09124](https://arxiv.org/abs/2004.09124), [ICLR 2022](https://www.iclr.cc/virtual/2022/poster/6459), [alphaXiv 2209.15342](https://alphaxiv.org/overview/2209.15342v2)
- **Transmission/learnability metric [checked]:** compositional languages are learned faster by new learners, including other architectures, so "ease of learning by a fresh agent" is a standard proxy — [arXiv 2004.09124](https://arxiv.org/abs/2004.09124)
- **Probe-listener co-adaptation estimate [checked, secondary]** — [alphaXiv 2209.15342](https://alphaxiv.org/overview/2209.15342v2)
- **Entropy as predictor of human-likeness and transfer [checked]** — [arXiv 2510.03467](https://arxiv.org/abs/2510.03467)
- **Variation-tolerant compositionality measures [memory]:** Conklin & Smith 2023 propose measures robust to synonymy and order variation — [OpenReview](https://openreview.net/forum?id=-Yzz6vlX7V-)
- **Compute [memory]:** Chaabouni 2020-style attribute-value games (GRU sender/receiver, hidden size in the hundreds, REINFORCE) train in minutes to a few hours per seed on one GPU or a few CPU cores, and are typically run with 5–10+ seeds over a hyperparameter grid. Chaabouni 2022 "at scale" used ImageNet/CelebA with frozen pretrained encoders, large distractor sets, and populations, at accelerator scale (TPU, in JAX). That is much more than a single workstation run, though feasible on a single GPU if you cut populations and distractors.

### Inferences (recommendations)
- **(a) Baseline:** Reproduce Chaabouni et al. 2020 `compo_vs_generalization` (attribute-value reconstruction, held-out combinations) from a **pinned EGG commit** (archived Aug 2026), vendored locally. Success criterion: match the published held-out accuracy and the large-input-space emergence pattern, plus the "no correlation of metrics with generalization" result across seeds. Second calibration: add Rita 2022 listener early stopping and reproduce "metrics and generalization correlate once overfitting is controlled." Optional third, for image-based or harder cases: a Chaabouni 2022-style referential game with many distractors using a frozen pretrained encoder. The encoder is a deviation from "from scratch" and should be logged.
- **(b) Default levers, each a logged switch:** listener early stopping or periodic reset; heterogeneous learning-rate population (3–10 agents); iterated learning with a limited imitation budget; large input space; reconstruction objective, or many distractors if referential; small symbol noise; optional length cost if efficiency or Zipf properties matter. Leave out LLM priors and VQ codebooks by default as "built-in structure," or run them as explicit contrast conditions.
- **(c) Metrics:** held-out-combination accuracy (primary; also out-of-distribution splits such as `compo_vs_generalization_ood`); TopSim, posdis, bosdis, and a variation-tolerant measure; a fresh-listener probe (co-adaptation gap = trained listener accuracy minus fresh-probe accuracy); ease of learning by new agents (steps to criterion); message entropy, length, and vocabulary usage; for the expanding world, accuracy and message informativeness on new meanings before and after adaptation; optional XferBench as an external human-likeness score.
- **(d) Compute:** Attribute-value baseline grids fit the 32-core CPU server comfortably (embarrassingly parallel over seeds and configs, one process per core). Image-based games, large populations, and XferBench fine-tuning belong on the GPU workstation. 96 GB is ample for frozen-encoder referential games with thousands of distractors at reduced population size [inference].

### Gaps
- I could not verify exact wall-clock or GPU-hour figures for any paper this session. The compute estimates above are [memory] and inference, and should be confirmed by running one seed.
- I did not confirm the existence or contents of a DeepMind code release for Chaabouni 2022.
