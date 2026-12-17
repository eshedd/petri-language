# Compositional structure via iterated learning and emergent communication; bottlenecks, critical periods, population turnover

Scope note: compiled 2026-12-17 from about 20 searches and fetches. Claims marked **[V]** were checked this session against a primary source or a close review (Kirby 2017 PB&R, which summarises the Edinburgh experiments). Claims marked **[M]** come from memory of the paper and were NOT re-checked this session. The URL given is the expected primary location. Treat [M] numbers as approximate.

---

## Q1. Necessary conditions in the Kirby line: bottleneck + expressivity; learner biases; unstructured meanings?

### Takeaway
In humans and in simple models, compositionality needs **both** a transmission or learning bottleneck (pressure toward compressibility) **and** a pressure to stay expressive (communication, or filtering out homonyms). A bottleneck alone gives degenerate, ambiguous languages. Communication alone gives expressive but holistic ones. In every classic demonstration the meanings were already structured (feature vectors, or a 3x3x3 scene space), so compositionality "reuses" structure that is already in the meanings. With continuous, uncategorised meanings (Carr et al. 2017), you get categories and sound symbolism, and only weak, probabilistic sublexical structure, and only when communication is present.

### Cited Findings
- **Kirby, Cornish & Smith (2008, PNAS 105:10681).** Participants learned labels for 27 scenes (3 colours x 3 shapes x 3 motions). Half the items were withheld each generation (the bottleneck). There were 4 chains of 10 generations. Languages became easier to learn (transmission error fell) but **not compositional**. They became highly ambiguous, falling from 27 distinct strings to as few as 2. **[V]** via [Kirby 2017 review](https://pmc.ncbi.nlm.nih.gov/articles/PMC5325872). The same paper's Experiment 2 filtered out homonyms from the training data (an artificial expressivity pressure). This produced languages with systematic, partly compositional structure, and transmission error fell sharply. **[M]** [PNAS](https://www.pnas.org/doi/10.1073/pnas.0707835105) (the fetch was blocked, 403).
- **Kirby, Tamariz, Cornish & Smith (2015, Cognition 141:87-102), "Compression and communication".** Transmission alone gave degenerate languages. Dyadic communication alone (director/matcher, no transmission) gave expressive but **holistic** languages. Transmission plus communication gave **compositional** languages. A simulation of Bayesian learners with a simplicity (compression) prior reproduced the pattern. The authors locate compressibility pressure in learning and expressivity pressure in communication. **[V]** [Kirby 2017 review](https://pmc.ncbi.nlm.nih.gov/articles/PMC5325872); [Stirling repository](https://dspace.stir.ac.uk/handle/1893/22564). The exact meaning-space size and the exact effect sizes were not verified (the ScienceDirect fetch returned 403).
- **Older simulations (Kirby 2000/2001; Kirby 2001 IEEE Trans. Evol. Comp. 5:102 "Spontaneous evolution of linguistic structure").** Structured, regular languages emerged from random holistic ones under transmission across very different learner architectures. Holistic languages survive only if learners see nearly every meaning-signal pair. Tighter bottlenecks sped up the emergence of compositionality, up to a point. **[V]** (review summary) [Kirby 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5325872). Kirby 2001 also showed that frequent meanings stay irregular (a frequency-irregularity link). **[M]** [IEEE TEC](https://ieeexplore.ieee.org/document/918430)
- **Learner biases needed in the classic models.** The learners were grammar inducers that *already represent* compositional rules: chunking and merging of rules (Kirby), or MDL/compression over grammars (Brighton 2002, "Compositional syntax from cultural transmission", Artificial Life 8:25-54). A learner that can only store holistic pairs cannot produce compositionality. Smith, Kirby & Brighton (2003, Artificial Life 9:371) argue that the bottleneck plus a generalising learner is the key, and that structure is an adaptation of language to its own transmission. **[M]** [Brighton 2002](https://doi.org/10.1162/106454602753694756); [Smith, Kirby & Brighton 2003](https://doi.org/10.1162/106454603322694825)
- **Carr, Smith, Cornish & Kirby (2017, Cognitive Science 41:892-923).** Meanings were continuous, open-ended random triangles (about 6x10^15 possible), with no experimenter categories. There were 3 experiments, each with 4 chains of 10 generations.
  - Transmission only: unique strings fell from 48 to 6-7, and one chain collapsed to a single word. Category systems emerged that divided the space. There was **no sublexical/compositional structure**.
  - Artificial expressivity cap: languages stayed expressive, with little stable categorisation and no sublexical structure.
  - Transmission plus communication: rapid category structure, strong early shape sound-symbolism, and sublexical structure in 2 of 4 chains (peaking around generation 6). The authors say this is "not compositional in the traditional sense", since the mappings were probabilistic and hard to decompose.
  - Transmission error fell from about 80% to about 50% (communication condition) and to about 66% (expressivity-cap condition).
  - **[V]** [PMC5484388](https://pmc.ncbi.nlm.nih.gov/articles/PMC5484388)
- **Vogt (2005, IJCAI; and Artificial Intelligence 2005).** Grounded Talking-Heads iterated learning model with 3 adults and 3 children, 250 iterations of 6,000 games, and 120 objects (the bottleneck condition used 60 per iteration). Compositionality at iteration 250 (mean ± SD):

  | Meanings | No bottleneck | Bottleneck |
  |---|---|---|
  | Meanings develop from scratch | 0.16 ± 0.11 (collapsed toward holistic) | 0.93 ± 0.01 |
  | Predefined categorical features | 0.76 | 0.93 |
  | Fully predefined structure | 0.35 | 0.91 |

  Without a bottleneck, compositionality was high early (0.74 at iteration 2) but collapsed when meanings developed from scratch. Vogt attributes the collapse to children overgeneralising developing categories, which makes words drift. He concludes that predefining meanings substantially changes the results. **[V]** [IJCAI 2005 p.14](https://ijcai.org/proceedings/2005/14)
- **Beckner, Pierrehumbert & Hay (2017, J. Language Evolution 2:160).** Online replication on MTurk (24 chains x 10 generations). Compositionality rose under iterated learning but levelled off before generation 10. Their reanalysis of earlier lab data showed a rise followed by an apparent decline. **[V]** (search summary) [JoLE doi 10.1093/jole/lzx001](https://academic.oup.com/jole/article/2/2/160/3804437)

### Inferences
- Applied to E9: the null TopSim result (about 0) is close to what the 2008 Experiment 1 pattern predicts. The E9 setup had no real bottleneck (newborns heard every object before speaking) and weak transmission fidelity (75% structure loss per copy). The literature's recipe needs a bottleneck where learners must produce forms for meanings they have *not* heard, plus ongoing communicative pressure. E9 removed the first ingredient.
- The 75%-loss-per-copy finding resembles "noise swamps structure". In the Kirby models, structure accumulates only when the learner generalises *more faithfully than it memorises*. If copying is lossy for both holistic and structured forms, structured forms gain nothing.
- With unstructured or continuous meanings (as in E8/E11n), expect categories, sound symbolism, and maybe probabilistic sublexical reuse. Do not expect clean compositionality (Carr 2017). This matches the project's E13 result: small private sound reuse, no shared categories.
- Vogt 2005 is the closest classic analogue to a grounded agent sim. It suggests that a bottleneck matters *more*, not less, when meanings are learned rather than given.

### Gaps
- Exact meaning-space counts and structure scores for Kirby et al. 2015 (paywalled fetch).
- Whether the 2008 Experiment 2 structure was full compositionality or partial: from memory it was partial (a mix of compositional and holistic segments). This needs checking.

---

## Q2. Compression and convergence to the prior: does structure just reflect learner bias?

### Takeaway
Under Bayesian iterated learning with posterior *sampling* learners, the stationary distribution equals the prior (Griffiths & Kalish 2007). Culture then only reveals the bias. With MAP or "maximising" learners, culture **amplifies** weak biases, and the strength of the bias barely matters (Kirby, Dowman & Griffiths 2007). In both cases the outcome is a function of the learner's inductive bias plus the bottleneck. So "emergent" compositionality always means "compositionality the learner could represent and slightly preferred", amplified by transmission.

### Cited Findings
- **Griffiths & Kalish (2007, Cognitive Science 31:441-480).** With learners that sample from the posterior, iterated learning is a Markov chain whose stationary distribution is the prior over languages, independent of bottleneck size. With MAP learners, outcomes are "strongly influenced by" the prior but are not equal to it. **[V]** [PDF](https://cogsci.syr.edu/wp-content/uploads/2021/03/GriffithsK2007.pdf)
- **Kirby, Dowman & Griffiths (2007, PNAS 104:5241).** The existence of a regularity bias matters, but its strength did not change the stationary distribution (for MAP-type learners). Culture amplifies the bias, and narrower bottlenecks give more regular languages. **[V]** (via review) [Kirby 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5325872)
- **Thompson, Kirby & Smith (2016, PNAS).** In gene-culture coevolution, culture "masks" the strength of biases. Strong universals arose with the weakest genetic bias, so domain-specific innate constraints are likely weak. **[V]** (via review) [Kirby 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5325872)
- **Brighton (2002); Kirby et al. (2015).** The compression/MDL prior is the formal version of a simplicity bias: a compositional grammar has a shorter description and wins under a bottleneck. **[M]** for Brighton; **[V]** for the 2015 simulation using a simplicity prior ([Kirby 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5325872)).

### Inferences
- For the user's goal ("no built-in composition rules, a general learner"): the theory says some bias toward reuse or simplicity is unavoidable. The question is whether it is *domain-general* (compression, smooth function approximation, exemplar similarity) or *language-specific* (a glue rule). Kirby and Thompson explicitly argue the needed bias can be weak and domain-general. A defensible design is a general learner with a measurable, logged simplicity or smoothness bias (cf. the project memory: "smarter learners OK if logged and controlled").
- A practical consequence: if E-series learners effectively *sample* (stochastic exemplar production), turnover will converge to whatever their prior is. Turnover cannot produce structure the prior does not favour. This fits the E8/E11n finding that turnover changes words only as much as use does.

### Gaps
- No verified quantitative bottleneck-size curves from Kirby, Dowman & Griffiths were retrieved.

---

## Q3. Does the learner need a built-in compositional bias? Neural-network learners

### Takeaway
Generic neural networks (LSTMs/GRUs trained with RL on referential games) do **not** reliably produce compositional languages by default. TopSim is often around 0.2-0.4, and the languages are frequently "anti-efficient" or holistic. Compositionality appears when you add iterated learning with resets (a bottleneck), capacity limits, ease-of-teaching pressures, or heterogeneity. The bias that does the work is the network's *smoothness and generalisation*: compositional mappings are learned faster. No explicit compositional rule is required, so this is the closest literature to the user's constraint. In all of these studies the meanings are structured attribute-value vectors.

### Cited Findings
- **Ren, Guo, Labeau, Cohen & Kirby (2020, ICLR), "Compositional languages emerge in a neural iterated learning model".** Setup: 2 attributes x 8 values (64 objects), message length 2-3, vocabulary 8-72, 80-100 generations. Each generation resets both agents and runs three phases:
  - learning: the speaker imitates the previous generation's data for I_a steps;
  - interacting: a REINFORCE referential game;
  - transmitting: the speaker's outputs become the next generation's data.

  Results:
  - TopSim with no resets was about 0.3 (one converged example 0.23). With NIL it was about 0.79-0.99 (0.986 ± 0.01 at length 2, vocabulary 8). Game success was about 0.95 in both cases.
  - The **bottleneck is the number of imitation steps**. TopSim was 0.203 at I_a=100, 0.706 at 200, 0.935 at 1500-2000, and 0.837 at 8000. Too few steps transmit nothing; too many copy the parent's language faithfully, so structure stops increasing.
  - Held-out accuracy (8 unseen objects) was 0.847 with both agents reset versus 0.136 with no reset. Across settings, TopSim and held-out accuracy correlated at r=0.928.
  - Mechanism: a gradient update on one pair also raises probabilities for objects sharing attributes. In a compositional language these updates help; in a holistic one they interfere. A ρ=1 language was learned faster than a permuted ρ=0.21 one.

  **[V]** [ar5iv 2002.01365](https://ar5iv.labs.arxiv.org/html/2002.01365)
- **Chaabouni, Kharitonov, Bouchacourt, Dupoux & Baroni (2020, ACL, pp. 4427-4442).** Compositionality does not correlate with generalisation in emergent languages. However, new receivers learn more compositional languages faster (r≈0.90) and generalise better (r≈0.80). Compositionality is "not necessary for generalization, but provides an advantage in terms of language transmission". **[V]** [ACL Anthology](https://aclanthology.org/2020.acl-main.407)
- **Conklin & Smith (2023, ICLR), "Compositionality with variation reliably emerges in neural networks".** Reanalysis: emergent languages *are* compositional but have natural-language-like variation (synonymy/homonymy) that TopSim misses. Reducing model capacity increases regularity. **[V]** (abstract-level) [ICLR 2023](https://iclr.cc/virtual/2023/poster/10921)
- **Li & Bowling (2019, NeurIPS), "Ease-of-teaching and language structure from emergent communication".** Periodically resetting the listener (new learners) favours languages that are easy to teach, which raises compositionality (TopSim) without an explicit bias. **[M]** [arXiv 1906.02403](https://arxiv.org/abs/1906.02403)
- **Kottur, Moura, Lee & Batra (2017, EMNLP), "Natural language does not emerge 'naturally' in multi-agent dialog".** Unconstrained agents invent effective but non-compositional codes. Compositional, generalising languages emerged only when vocabulary was limited and the A-bot was memoryless. **[M]** [arXiv 1706.08502](https://arxiv.org/abs/1706.08502)
- **Lazaridou, Hermann, Tuyls & Clark (2018, ICLR).** Agents trained on disentangled symbolic inputs give higher TopSim than agents trained on raw pixels. Structure in the input representation propagates to the language. **[M]** [arXiv 1804.03984](https://arxiv.org/abs/1804.03984)
- **Resnick, Gupta, Foerster, Dai & Cho (2020, AAMAS), "Capacity, bandwidth, and compositionality in emergent language learning".** Compositionality emerges only in a narrow band of network capacity: too much capacity memorises holistically, too little fails. **[M]** [arXiv 1910.11424](https://arxiv.org/abs/1910.11424)
- **Galke & Raviv (2024), review "Learning and communication pressures in neural networks: lessons from emergent communication".** Argues that the mismatches between neural emergent communication and human languages are resolved by adding human-like pressures: learnability/bottleneck, population, and production effort. **[V]** (existence and topic) [arXiv 2403.14427](https://arxiv.org/abs/2403.14427)

### Inferences
- This is the most transferable result for the project. Ren et al. get compositionality with **no compositional rule**, only two things: (a) a general smooth function approximator, and (b) a bottleneck where the newborn trains *briefly* on parent data, then must produce for *all* meanings, including ones it got little data on. The analogue in the project is a short imitation phase in which newborns cannot have heard every object. That is the opposite of E9's "heard every object before speaking".
- The I_a curve explains the project's "critical period" null. A *too short* period gives "learn almost nothing" (TopSim 0.2), so you see faster change and harder learning (E8/E11n). The sweet spot is intermediate. But it only helps when meanings are structured *and* the learner generalises across shared features. The vocal-tract exemplar learner must share parameters or similarity across objects for the Ren mechanism to apply. A lookup table of whole-word exemplars gets no benefit from compositional structure.
- Capacity matters (Resnick; Conklin & Smith). Smaller or more constrained learners regularise more. This is a domain-general knob, acceptable under the user's constraints.

### Gaps
- The quantitative numbers for Li & Bowling, Kottur, and Resnick were not re-verified this session.
- No neural iterated-learning study with continuous articulatory signals was found (see Q5).

---

## Q4. Bottleneck, critical period, turnover, and population/group size effects on structure and change

### Takeaway
Population effects are real but conditional:
- In human lab groups (Raviv et al. 2019), larger groups make more systematic languages, mainly because of **input variability**.
- In neural populations, size alone does nothing (Chaabouni et al. 2022). Size helps only with heterogeneity, such as different learning speeds (Rita et al. 2022).
- Cross-linguistically, large, exoteric populations with many adult learners have simpler morphology (Lupyan & Dale 2010; Wray & Grace 2007).

All the *structure-building* effects were demonstrated on **structured** meaning spaces. I found no evidence that turnover or short learning produces structure when meanings are unstructured. With unstructured meanings, the models predict faster drift and loss of irregular or holistic material, which is the project's E8n/E11n pattern.

### Cited Findings
- **Raviv, Meyer & Lev-Ari (2019, Proc R Soc B 286:20191262).** 144 Dutch adults in 12 groups of 4 and 12 groups of 8. They invented languages for 23 scenes (shape x angle x fill) over 16 rounds.
  - Larger groups gained structure faster (β=1.92, p=0.004) and ended more structured (β=0.11, p=0.006).
  - Small groups varied more, and some stayed holistic.
  - Convergence and communicative success did not differ by group size.
  - Input variability predicted structure gain in the next round (β=0.015, p<0.0001) and was the only significant predictor when entered together with shared history.
  - **[V]** [PMC6661353](https://pmc.ncbi.nlm.nih.gov/articles/PMC6661353)
- **Chaabouni et al. (2022, ICLR), "Emergent communication at scale".** "Little to no systematic benefit" from larger populations on language properties or generalisation. TopSim does not track generalisation with natural images. **[V]** [ICLR poster](https://www.iclr.cc/virtual/2022/poster/6459)
- **Rita, Strub, Grill, Pietquin & Dupoux (2022, ICLR), "On the role of population heterogeneity in emergent communication".** Reproduces the paradox that population size alone does not help. What matters is the *relative* difference in training speed or capacity between speaker and listener. With training-speed heterogeneity, larger communities develop more stable and structured languages. **[V]** [arXiv 2204.12982](https://arxiv.org/abs/2204.12982). The numeric effect sizes were not retrieved.
- **Michel et al. (2023, ICLR), "Revisiting populations in multi-agent communication".** Population scaling can help, but *how* you scale matters (e.g., partitioning). **[V]** (title and claim via search) [ICLR 2023](https://www.iclr.cc/virtual/2023/poster/11098)
- **Kim & Oh (2021, ICLR), "Emergent communication under varying sizes and connectivities".** Larger and more connected groups give more compositional or shared languages, and network topology affects dialects. **[M]** [OpenReview](https://openreview.net/forum?id=JfNM4TS4YP7) (URL not verified)
- **Lupyan & Dale (2010, PLoS ONE 5:e8559).** Across 2,236 languages, larger speaker populations correlate with simpler inflectional morphology, and population size is the strongest predictor among the social variables. They propose the Linguistic Niche Hypothesis: esoteric niches with few speakers and child learners favour redundant morphology, while exoteric niches with many adult L2 learners favour lexical or analytic strategies. **[V]** [PLoS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0008559). This is correlational and contested (confounds, phylogenetic non-independence). **[M]**
- **Wray & Grace (2007, Lingua 117:543).** Esoteric (in-group) communication tolerates opaque, irregular, holistic forms. Exoteric communication with strangers pushes toward transparent, compositional, regular forms. **[M]** [Lingua](https://doi.org/10.1016/j.lingua.2005.05.005)
- **Nettle (1999, Linguistic Diversity, OUP; also Nettle 1999 Lingua "Is the rate of linguistic change constant?").** Simulations suggest smaller populations change faster. Later work disputes this (e.g., Bromham et al. 2015 PNAS: larger populations gain new words faster, smaller ones lose words faster). **[M]**
- **Hurford & Kirby (1999), "Co-evolution of language size and the critical period".** A critical period can evolve when there is selection on acquiring a language of a given size. **[M]**
- **Smith & Hurford (2003, ECAL), "Language evolution in populations: extending the iterated learning model".** With populations and multiple teachers, the population effects on stability and structure depend on details. **[M]**

  Neither of these two papers addresses "short critical period → more structure on unstructured meanings".
- **Kirby (2001).** Frequency protects irregularity: frequent meanings stay holistic, while rare ones regularise under the bottleneck. **[M]** (see Q1)
- **Vogt (2003/2005).** Adults replaced each iteration. Without a bottleneck and with developing meanings, structure collapsed through children's overgeneralisation and drift. **[V]** [IJCAI 2005](https://ijcai.org/proceedings/2005/14)

### Inferences
- Do turnover or short learning produce structure only when meanings are structured? In every source found, yes or untested. A bottleneck can only reward reuse when there is something shared across meanings to reuse. With unstructured meanings, the predicted effects of turnover and short learning are:
  - faster drift;
  - regularisation of *signal* form (shorter, more confusable sets, category collapse; Carr 2017 Experiment 1, Kirby 2008 Experiment 1);
  - possibly sublexical sound reuse.

  This matches E11n: a short critical period gave a harder-to-learn, faster-changing language.
- The Raviv result suggests a project-relevant lever that is neither a composition rule nor turnover: **input variability**, meaning more partners and less shared history per pair. In a naming game this is a population-mixing parameter.
- Rita et al. suggest that speaker/listener asymmetry in learning rate (e.g., newborns as fast learners and adults as slow ones) is the active ingredient, not the population count per se.

### Gaps
- I found no direct study of a critical-period *length* manipulation in neural or agent iterated learning on structured meanings, apart from Ren's I_a sweep, which is functionally a critical-period-length sweep.
- Smith & Hurford, Hurford & Kirby, Wray & Grace, and Nettle details were not re-verified this session.
- The contested status of Lupyan & Dale (later replications or critiques) was not checked.

---

## Q5. Continuous / vocal-channel signals with structured meanings

### Takeaway
There is solid evidence that **combinatorial (phonological) structure** (reused sub-signal building blocks) emerges under iterated learning of continuous acoustic signals, even without structured meanings (Verhoef's slide-whistle work). There is evidence that categorisation plus weak sublexical structure emerges with continuous meanings plus communication (Carr 2017). I found **no** study combining structured meanings, a continuous or articulatory channel, and iterated learning that reports clean emergent *compositionality*.

### Cited Findings
- **Verhoef, Kirby & de Boer (2014, J. Phonetics 43:57-68), "Emergence of combinatorial structure and economy through iterated learning with continuous acoustic signals".** Participants learned whistles produced with a slide whistle (chosen to minimise interference from linguistic knowledge). Reproductions became the next participant's input. The signal sets became more learnable and developed reused building blocks (combinatorial structure and economy), without any meaning structure. **[V]** for the paradigm via [Verhoef thesis](https://crl.ucsd.edu/~tessa/Verhoef_thesis.pdf) and [CogSci 2014 paper](https://dare.uva.nl/id/4d4a584b-9333-491f-8588-fde4d87e5e4b). The journal citation details are **[M]**.
- **Verhoef, Kirby & de Boer (2016, Cognitive Science 40), "Iconicity and the emergence of combinatorial structure in language".** When signals had to map onto meanings, iconicity competed with combinatorial structure. **[V]** (existence) [search](https://escholarship.org/content/qt9rh914kc/qt9rh914kc.pdf). The direction of the effect is **[M]**.
- **Del Giudice (2012, Language and Cognition), "The emergence of duality of patterning through iterated learning".** Drawn-signal chains developed reused sub-elements. **[M]**
- **Carr et al. (2017).** Continuous meanings with string signals; results are in Q1. **[V]** [PMC5484388](https://pmc.ncbi.nlm.nih.gov/articles/PMC5484388)
- **Vogt (2005).** Perceptually grounded continuous meanings (robot vision), with symbolic signals. **[V]** [IJCAI](https://ijcai.org/proceedings/2005/14)
- **Oudeyer (2005) and de Boer (2000).** Vocal-tract and self-organisation models of shared vowel or syllable systems (sound categories, not compositional meaning). **[M]** These are relevant to E13-style "shared sound categories" questions, not to compositionality.

### Inferences
- In vocal or continuous channels, the literature predicts that the first structure to emerge is **phonological** (a reusable sound inventory, duality of patterning), driven by learnability and transmission. This is independent of meaning structure. Compositional morphology on top would need structured meanings plus a bottleneck plus a learner that generalises across meaning features.
- For the project, the natural ordering is to get shared sound categories (E13 territory) first, then test whether colour x shape objects reuse them under a Ren-style imitation bottleneck.

### Gaps
- No vocal-tract or neural-articulatory iterated learning paper on structured meanings was found in this session's searches. This may exist in recent EVOLANG or CogSci proceedings (2022-2026), but it was not located.
- Verhoef 2016's iconicity effect direction and numbers were not verified.
