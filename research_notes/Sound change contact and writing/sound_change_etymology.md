# Agent-based and computational models of sound change, and reconstructing history from simulated languages

Scope note: about 20 search/fetch calls (2026-12-17). Tags: **[checked]** means confirmed against an abstract, publisher record or full text fetched this session. **[memory]** means taken from the researcher's prior knowledge and not re-verified this session; check it before citing. Several PDFs could not be read (compressed binaries), so for some papers only the abstract-level claims are checked.

---

## Q1. Agent-based models of regular (Neogrammarian) sound change: do they produce regularity, chain shifts and mergers?

### Takeaway
The main models do produce sound change. These are Harrington et al.'s interactive-phonetic agent-based models (ABMs), exemplar models (Pierrehumbert, Wedel, Todd et al.) and population-dynamics models (Kirby & Sonderegger). Regularity, meaning a change that applies to a sound in all words, falls out of them in a specific way: words share sub-lexical categories (phonemes, phonological classes), and the change happens in the category. Regularity is therefore usually built into the architecture rather than emerging. Mergers are well studied. Chain shifts from agent models are much thinner, and I found no checked source for them. None of these models start from agent-invented words. All seed a real lexicon or a fixed category inventory.

### Cited findings
- **Harrington, Kleber, Reubold, Schiel & Stevens (2018)**, "Linking cognitive and social aspects of sound change using agent-based modeling," *Topics in Cognitive Science* 10(4): 707–728 (the PDF header shows pp. 1–22; page numbers conflict across sources). It reports ABM simulations of /u/-fronting in Standard Southern British, a change in progress, within the interactive-phonetic (IP) model. **[checked: abstract-level]** — [PhilArchive](https://dc2.philarchive.org/rec/HARLCA-7); [PDF](https://www.phonetik.uni-muenchen.de/~jmh/papers/harringtontopics18.pdf)
- The IP model predicts an asymmetry: when speakers of fronted and retracted variants interact, the retracted speakers should move more toward the fronted ones ("When A and B speak to each other, then A should shift more towards B than B towards A"). **[checked: lecture slides]** — [LMU ABM slides](https://www.phonetik.uni-muenchen.de/~jmh/lehre/sem/ws2425/lectures/abm_ma4.pdf); [Harrington & Schiel presentation](https://www.phonetik.uni-muenchen.de/labphon15-satellite-sociophonetic/presentations/harrington_schiel.pdf)
- In the LMU architecture there is one agent per real speaker, seeded with that speaker's recorded tokens. A probabilistic mapping links words, phonological classes and speech signals, and it is updated during interaction. Because word tokens are pooled into phonological classes, a shift in a class carries across the words in it. That is regularity by design. **[checked at summary level; the regularity inference is the researcher's reading]** — [search summary of LMU papers](https://www.phonetik.uni-muenchen.de/~jmh/papers/harrington2019.pdf)
- **Stevens, Harrington & Schiel (2019)**, *Glossa*: an ABM that tests whether agent communication advances /s/-retraction in /str/ (e.g. *string*). **[checked: title/abstract via search; full text 403]** — [DOAJ record](https://doaj.org/article/618b534cc8814d398d77f437d569a379)
- **soundChangeR** (Cronenberg et al., ICPhS 2023) is an open R package that implements the LMU agent-based exemplar model with selective memorisation. It is a ready-made tool that could serve as a baseline comparison. **[checked: exists]** — [LMU epub PDF](https://epub.ub.uni-muenchen.de/104937/1/cronenberg2023.icphs.pdf)
- **Kirby & Sonderegger (2015 arXiv; "Bias and population structure in the actuation of sound change")**:
  - Channel bias favours change; inductive bias favours stability. Both stability and change occur only when both biases are active.
  - Population structure can itself be a source of stability.
  - With two or more teachers per learner, the switch from stable variation to change is a **phase transition**, which matches abrupt real changes. Single-teacher models lack this.
  - The abstract gives no numerical thresholds.
  - **[checked: arXiv abstract]** — [arXiv 1507.04420](https://arxiv.org/abs/1507.04420)
- **Kirby & Sonderegger (2024)**, "Actuation without production bias": production bias, the default driver in most models, does not account for most sound changes and does not by itself decide whether a change spreads. Teacher social weight and how strongly the bias is realised matter. **[checked: abstract]** — [arXiv 2407.11202](https://arxiv.org/abs/2407.11202); [De Gruyter chapter](https://www.degruyterbrill.com/document/doi/10.1515/9783110765328-014/html)
- **Baker, Archangeli & Mielke (2011)**, "Variability in American English s-retraction suggests a solution to the actuation problem," *Language Variation and Change* 23(3): 347–374. Interspeaker variation plus coarticulatory bias starts change; change is predicted to favour phonetic effects with high interspeaker variability. This is empirical and theoretical. I could not confirm that it contains a simulation, though the request lists it as an ABM. **[checked: citation and abstract]** — [Arizona record](https://experts.arizona.edu/en/publications/variability-in-american-english-s-retraction-suggests-a-solution-/)
- **Wedel (2006)**, "Exemplar models, evolution and language change," *The Linguistic Review* 23(3): 247–274. It treats exemplar categories as populations of variants and names three evolutionary pathways: pruning of inheritance lines, blending inheritance, and selection. It simulates each in a simple production-perception exemplar model. **[checked: abstract]** — [De Gruyter](https://www.degruyterbrill.com/document/doi/10.1515/TLR.2006.010/pdf)
- **Mergers in exemplar dynamics.** Tupper (arXiv 1405.0049) builds on Pierrehumbert (2001), Wedel (2006) and Blevins & Wedel (2009). Whether two categories merge depends on whether misclassified exemplars are discarded or stored. A companion paper (arXiv 1412.1841) argues that listener classification of heard exemplars decides merger. **[checked: search abstracts]** — [arXiv 1405.0049](https://arxiv.org/pdf/1405.0049); [arXiv 1412.1841](https://arxiv.org/pdf/1412.1841)
- **Blevins & Wedel (2009)**, "Inhibited sound change," *Diachronica* 26: lexical competition (minimal-pair contrast) can block regular sound change. **[checked: citation only]** — [search result](https://www.degruyterbrill.com/document/doi/10.1515/TLR.2006.010/pdf)
- **Wedel, Kaplan & Jackson (2013)**, *Cognition* 128(2): 179–186, a corpus study of neutralizations in nine languages:
  - Phoneme pairs that merged distinguished significantly fewer minimal pairs than pairs that did not merge.
  - Higher phoneme probability correlates positively with merger, more strongly for pairs with zero minimal pairs.
  - Older work (King 1967) found functional load weak.
  - **[checked]** — [Arizona record](https://experts.arizona.edu/en/publications/high-functional-load-inhibits-phonological-contrast-loss-a-corpus/)
- **Blythe & Croft (2012)**, "S-curves and the mechanisms of propagation in language change," *Language* 88(2):
  - S-curve trajectories arise only when propagation includes **replicator selection** (variants weighted differently). Neutral evolution does not give S-curves; weighted interactor selection needs fine-tuning.
  - The authors surveyed about 40 empirical cases.
  - Later work disputes how universal S-curves are (e.g. for spelling changes).
  - **[checked: abstract/secondary]** — [Project MUSE PDF](https://muse.jhu.edu/journals/language/v088/88.2.blythe.pdf); [ar5iv 1703.00203](https://ar5iv.labs.arxiv.org/html/1703.00203)
- **[memory]** Ohala (1981, "The listener as a source of sound change," CLS Parasession) and Ohala (1993): change comes from listener misparsing of coarticulation, through hypo- and hypercorrection. Garrett & Johnson (2013, in Yu ed., *Origins of Sound Change*, OUP) give a taxonomy of phonetic biases (motor planning, aerodynamic, gestural, perceptual). Pierrehumbert (2001, in Bybee & Hopper eds., *Frequency and the Emergence of Linguistic Structure*) is the exemplar dynamics model: production entrenchment plus a lenition bias gives gradual category drift, with frequent words leading.

### Inferences
- In the established models, regularity comes from **shared sub-lexical categories**. If words are stored as whole units, as the project's current state does with whole-word drift, change will look like lexical diffusion or random drift, not Neogrammarian change. Once the emerging shared sound categories are actually used to make words (word = sequence of category labels, each realised through a shared category target), regular change should follow for the same architectural reason. That would be **verification** of an established mechanism.
- What would be newer is regular change emerging when categories are not imposed: words made of continuous vocal-tract targets, with categories that emerge themselves (as in the E15 line). The question is whether regularity shows up only as much as categories exist. One measurable version: the correlation of a target's drift across different words that contain the "same" emerged category.
- Chain shifts (push/pull) in agent models with an articulatory synthesizer and real words seem underexplored. The search found no checked example.

### Gaps
- Could not extract the full Harrington 2018 text (compressed PDF). The number of agents, iteration counts and effect sizes are not recorded here.
- Found no checked ABM that reports a chain shift. de Boer's work (Q3) reportedly shows vowel drift, but I could not confirm a push/pull chain shift.

---

## Q2. Lexical diffusion vs regular change in simulations; frequency effects

### Takeaway
This is contested empirically (Labov's "paradox": both patterns are attested). In simulation, models show that both patterns can come from one mechanism, depending on perceptual parameters or network structure. Frequency effects are best modelled by Todd, Pierrehumbert & Hay (2019): perceptual asymmetries predict different frequency directions for different kinds of change.

### Cited findings
- **Todd, Pierrehumbert & Hay (2019)**, "Word frequency effects in sound change as a consequence of perceptual asymmetries: An exemplar-based model," *Cognition* 185:
  - It is a listener-centred exemplar model of **regular** sound change. It reproduces the word-frequency effects seen in corpora, and these come from perception, not production.
  - Different perceptual asymmetries predict different frequency effects for different kinds of change.
  - It contrasts with the Frequency Actuation Hypothesis (Phillips 1984; Bybee 2002).
  - Code is on Mendeley Data.
  - **[checked: abstract]** — [eScholarship](https://escholarship.org/uc/item/77g9151v); [PDF](https://sjtodd.github.io/uploads/Todd-Pierrehumbert-Hay_2019.pdf); [code/data](https://data.mendeley.com/datasets/29j986ng3y)
- Todd's 2019 Stanford dissertation (*The listener in language change*) attributes the differing frequency effects to one bias: high-frequency words are recognised more easily when the acoustics are ambiguous. **[checked: summary]** — [Stanford PURL](https://purl.stanford.edu/mm624dn7355)
- Bybee (2012): the most common diffusion pattern runs from high- to low-frequency words, mainly in reductive changes. **[checked: search summary]** — [Bybee 2012 PDF](https://ling.unm.edu/assets/documents/bybee2012patternslexdif.pdf); [Kapatsinski review](https://blogs.uoregon.edu/ublab/files/2023/11/FreqDiffusionWileyKapatsinski.pdf)
- Au (ICPhS 2007): a multi-agent model in which both Neogrammarian and lexical-diffusion patterns emerge, depending on how consistent speakers' perceptual responses are. **[checked: search summary only]** — [ICPhS 2007](https://icphs2007.de/conference/Papers/1627/1627.pdf)
- Ogura & Wang: lexical diffusion vs regularity treated as the relative rates of word-to-word vs speaker-to-speaker diffusion. **[checked: search summary only]** — [ICEHL18 paper](https://cuhk.edu.hk/lin/clhc/Media/ICEHL18.pdf)
- General framing: lexical diffusion means a change that is abrupt per word but spreads gradually through the lexicon; Neogrammarian means all applicable words change together. — [Wikipedia: Lexical diffusion](https://en.wikipedia.org/wiki/Lexical_diffusion)
- **[memory]** Phillips (1984, *Language* 60): "The impetus of lexical diffusion" — physiologically motivated changes hit frequent words first; other changes hit infrequent words first. Labov (1994, *Principles of Linguistic Change* vol. 1): vowel shifts in low-level phonetic features are regular, while changes in abstract features diffuse lexically.

### Inferences
- The project's whole-word drift is already a "lexical diffusion" baseline: each word changes on its own. Once categories exist, one experiment could measure, along one continuous axis, where the system sits between "each word drifts independently" and "category drifts, all words follow". It would also test whether frequent words lead. Reproducing Phillips/Bybee frequency effects would be **verification**. Showing the diffusion-to-regularity transition arising *as categories emerge*, in a system with no built-in categories, looks **novel** as far as I found.
- Word frequency is free in a naming game (topic frequency). Making it Zipfian is cheap and allows a direct test against Todd et al.'s predictions.

### Gaps
- Did not read Au 2007 or Ogura & Wang in full. Their parameter details are unverified.

---

## Q3. Emergent languages from scratch with sound change over generations (de Boer, Oudeyer, Steels)

### Takeaway
de Boer and Oudeyer showed that shared sound systems emerge, and that systems drift under generational turnover and noise. These models generally have **no lexicon**: they deal in single vowels or syllables. I found no checked model where agent-invented words and an emergent phonology coexist and regular sound change is then studied in those words. That gap is the project's niche.

### Cited findings
- **de Boer (2000, *Journal of Phonetics*; 2001, *The Origins of Vowel Systems*, OUP)**:
  - Agents with an articulatory vowel synthesizer, a perception model and a vowel memory play imitation games with an open vowel set.
  - Coherent, natural vowel systems emerge.
  - Reported sound change comes from stochasticity plus learning by successive generations.
  - **[checked: abstract/secondary]** — [OUP book](https://academic.oup.com/book/48411); [de Boer thesis PDF](https://www.ai.rug.nl/~bart/deBoerThesis.pdf); [Language review](https://doi.org/10.1353/lan.2004.0182)
- de Boer's AI Communications abstract says more complex utterances are needed both for other universals and "for explaining realistic sound change." **[checked: abstract]** — [IOS Press](https://content.iospress.com:443/articles/ai-communications/aic198)
- **Oudeyer (2005, "The Self-Organization of Speech Sounds," *J. Theoretical Biology*; arXiv cs/0502086)**: shared, discrete speech-sound systems self-organise from coupled perception-production neural maps, with no imitation game. Oudeyer extended the work to syllables. **[checked: arXiv]** — [arXiv cs/0502086](https://arxiv.org/pdf/cs/0502086)
- Critique: de Boer's model is about cultural evolution of speech, not origins, and imitation is programmed in. **[checked: secondary]** — [de Boer thesis/related](https://www.ai.rug.nl/~bart/deBoerThesis.pdf)
- **Kim & Oh (NeurIPS 2021)**: in neural emergent communication, larger groups make agents' languages diverge while success stays high. Local connectivity gives dialects. These are symbol strings with no phonetics. **[checked]** — [NeurIPS PDF](https://proceedings.neurips.cc/paper_files/paper/2021/file/92dfa194391a59dc65b88b704599dbd6-Paper.pdf)
- **Kulanthaivelu & Sproat (arXiv June 2026)**, "Agent-based models for the evolution of morphological alternation patterns":
  - Multi-agent simulations with realistic phonological rules, lexicons of hundreds to thousands of entries, and populations of tens to hundreds.
  - Forms come from phonological change or lexical variants and spread across paradigm slots.
  - An LLM "AI Historical Linguist" judges how plausible the simulated morphologies are.
  - Scale-free networks plus random Bernoulli adoption give more plausible morphologies.
  - The sound rules are **imposed**, not emergent. This is the closest recent "simulated language with a history" work.
  - **[checked: arXiv abstract]** — [arXiv 2606.12748](https://arxiv.org/abs/2606.12748)
- **[memory]** Other related work:
  - Oudeyer (2006), *Self-Organization in the Evolution of Speech*, OUP.
  - Steels's line on phonology (e.g. Steels & Oudeyer 2000 on syllables). I could not confirm a work titled "Origins of Phonology" by Steels; treat that title as unverified.
  - Zuidema & de Boer (2009, *J. Phonetics*) on combinatorial phonology emerging from optimising distinctiveness of whole signals.
  - Verhoef, Kirby & de Boer (2014, *J. Phonetics*), using slide whistles: iterated learning gives combinatorial structure in human experiments.
  - Graesser, Cho & Kiela (2019, EMNLP, "Emergent linguistic phenomena in multi-agent communication games") show dialect continua and creole-like contact languages in neural agents. — [ACL D19-1384](https://aclanthology.org/D19-1384.pdf) (URL surfaced in search; content not re-read)

### Inferences
- Emergent shared vowel/sound inventories (the E15 work) are **verification** of de Boer (2000) and Oudeyer (2005). This includes the finding that categories collapse without a functional pressure, which E15b showed with merging to about 1 category. That is consistent with Wedel's and Tupper's point that storage and classification rules decide merger. The E15c "learn only from understood words" fix resembles the Wedel/Blevins idea of lexical contrast maintenance. Labelling it as a test of that existing claim seems appropriate.
- **Novel territory:** (a) emergent categories *and* a lexicon of invented multi-segment words in one articulatory system; (b) regular change measured across those words; (c) the resulting language family used as a test bed for reconstruction (Q4).

### Gaps
- Could not confirm a checked report of vowel chain shifts in de Boer's generational simulations.

---

## Q4. Reconstructing history from simulated languages; has the comparative method been applied to an emergent agent-invented spoken language?

### Takeaway
Simulated languages are routinely used to test phylogenetic methods, but the simulators are **stochastic character or string-mutation models with known trees**, not agent-based emergent languages. Bouchard-Côté et al. (2013) automated comparative-method reconstruction on real Austronesian data. I found **no** work that applies comparative-method reconstruction, or cognate/correspondence detection (LingPy, LexStat), to an agent-invented emergent spoken language. Several directed searches came back empty, which is good (though not conclusive) evidence of novelty.

### Cited findings
- **Greenhill, Currie & Gray (2009)**, "Does horizontal transmission invalidate cultural phylogenies?" *Proc. R. Soc. B* 276: 2299–2306:
  - It simulated lexical evolution under the stochastic Dollo model with borrowing.
  - Bayesian tree topologies are robust to realistic borrowing levels.
  - Divergence dates are less robust and tend to be **underestimated**.
  - **[checked: abstract]** — [PMC2677599](https://pmc.ncbi.nlm.nih.gov/articles/PMC2677599); [author page](https://simon.net.nz/articles/does-horizontal-transmission-invalidate-cultural-phylogenies/)
- Currie, Greenhill & Mace (2010): the *mode* of horizontal transmission matters for inferences about trait evolution. **[checked: abstract]** — [PMC2981909](https://pmc.ncbi.nlm.nih.gov/articles/PMC2981909)
- The stochastic Dollo model is attributed to Nicholls & Gray (2006, 2008). **[checked: secondary]** — [PMC2677599](https://pmc.ncbi.nlm.nih.gov/articles/PMC2677599)
- **[memory]** Kelly & Nicholls (2017), "Lateral transfer in stochastic Dollo models," *Annals of Applied Statistics*: a model that explicitly handles borrowing, applied to Indo-European.
- A BEAST2 thesis/paper (arXiv 1607.07931) added stochastic-Dollo synthetic language generation and tested how borrowing and missing data affect inference. **[checked: search summary]** — [arXiv 1607.07931](https://www.arxiv.org/pdf/1607.07931)
- Barbançon, Evans, Nakhleh, Ringe & Warnow (2013, *Diachronica*): phylogeny methods compared on simulated data from a parametric model with borrowing (Warnow et al. 2006). **[checked that the paper exists; authors from memory]** — [UT Austin PDF](https://www.cs.utexas.edu/~tandy/Diachronica-barbanson.pdf)
- **Wichmann & Rama (2021)**, *Phil. Trans. R. Soc. B* 376: 20200202, "Testing methods of linguistic homeland detection using synthetic data":
  - Uses the Holman & Wichmann (2017) simulator. Proto-words undergo phonological changes plus lexical replacement at each step, with probabilities "tuned to reality". Speciation and extinction follow a birth–death process.
  - Setup: 20 languages, 100-item lists, 120 steps.
  - Output includes cognacy, and could be used to test automated cognate recognition.
  - Results: BayesTraits fixed-rates did best (mean relative error 781), tied with the minimal-distance baseline (794). Incomplete sampling roughly doubled errors.
  - It is not stated whether the sound changes are regular. No borrowing.
  - **[checked]** — [PMC8059642](https://pmc.ncbi.nlm.nih.gov/articles/PMC8059642)
- Wichmann (*Journal of Linguistics*): a computer simulation of language families that reproduces empirical family-size distributions. **[checked: existence]** — [Cambridge](https://www.cambridge.org/core/journals/journal-of-linguistics/article/computer-simulation-of-language-families1/C54A8E5907862EB89F11411D85D60412)
- **Bouchard-Côté, Hall, Griffiths & Klein (2013)**, "Automated reconstruction of ancient languages using probabilistic models of sound change," *PNAS* 110(11): 4224–4229:
  - Data: thousands of words, more than 600 Austronesian languages.
  - Sound change is modelled as string transducers with change probabilities tied across cognate sets, which captures **regularity**. Context is only the previous character.
  - More than 85% of reconstructions came within one character of the linguist-accepted proto-form.
  - Its error rate falls between random assignment and the disagreement between two linguists.
  - It groups more than 90% of words into correct Oceanic cognate sets.
  - It gives "decisive support" for the functional load hypothesis.
  - **[checked: commentary + press]** — [PMC3600463 (Atkinson commentary)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3600463); [Scientific American](https://www.scientificamerican.com/article/software-revives-dead-tongues/); [UBC page](https://www.stat.ubc.ca/automated-reconstruction-ancient-languages-using-probabilistic-models-sound-change)
- **LingPy / List**: LingPy is the standard toolkit for automatic cognate detection (SCA, LexStat) and alignment. Its authors note that few test datasets exist, which is why simulated benchmarks matter. Lexibench (Häuser & List 2025) is a benchmark built on Lexibank; I found no sign it uses simulated data. A short study used artificial wordlists to test whether lookalikes fool LingPy's SCA baseline. **[checked: search summaries]** — [List 2017 ANU PDF](https://openresearch-repository.anu.edu.au/bitstream/1885/249103/1/01_List_The_Potential_of_Automatic_2017.pdf); [LingPy tutorial (HAL)](https://hal.archives-ouvertes.fr/hal-01799294/file/main.pdf); [CALCIP](https://ojs.uni-passau.de/index.php/calcip/article/download/341/306/661)
- Searches for "phylogenetic analysis of emergent-communication languages" and "iterated learning + tree reconstruction" returned **no** matching work. — [search summary noting absence; e.g. review arXiv 2407.03302](https://arxiv.org/pdf/2407.03302)

### Inferences
- Running LingPy (LexStat/SCA) cognate detection, plus correspondence and tree inference, on a family of languages that split from one emergent ancestor, with ground truth from simulation logs, would to my knowledge be **novel**. It also gives a clean validity check: do methods tuned on human data recover agent-invented histories?
- Real comparative reconstruction (Bouchard-Côté style) *needs* regular sound correspondences. On whole-word random drift it should do poorly: cognates are recognisable but correspondences are irregular. That gives a crisp, falsifiable metric of "regularity" for the project: correspondence-based reconstruction accuracy, or the consistency of correspondence sets. This turns "is our sound change regular?" into a measurable, published-method question.
- Replicating Greenhill et al.'s robustness-to-borrowing result with an emergent-language family plus contact would be **verification** of an established claim, but in a new kind of generating process. Label it that way.
- A practical bridge: map the continuous vocal-tract targets to discrete symbols (cluster to emerged categories, then to ASJP-like codes) so LingPy can read them. The discretisation step itself has to be reported as a researcher-imposed choice.

### Gaps
- Kelly & Nicholls (2017) and Barbançon et al. (2013) details are from memory or existence only.
- I could not confirm whether the Holman & Wichmann (2017) simulator applies **regular** (context-conditioned, all-words) changes.
- The absence of prior emergent-language comparative-method work is based on about 4 searches. A Google Scholar pass on "emergent language" + "cognate" / "comparative method" / "LingPy" is advisable before claiming novelty publicly.

---

## Q5. Etymology trees and lineage tracking in emergent communication

### Takeaway
Lineage tracking of individual words exists in cultural-evolution and morphology ABMs (form inheritance, paradigm spread) and in stochastic phylogenetic simulators (cognacy logs). I found no emergent-communication work that keeps per-word etymology trees: lineage, splits, borrowings, sound-change history. This also looks open.

### Cited findings
- Wichmann & Rama (2021) keep cognacy and unchanged-proto-form logs in their simulator, which is a minimal form of etymology tracking. **[checked]** — [PMC8059642](https://pmc.ncbi.nlm.nih.gov/articles/PMC8059642)
- Kulanthaivelu & Sproat (2026) track how novel forms spread across paradigm slots and case studies of attested historical changes, with code released. **[checked: abstract]** — [arXiv 2606.12748](https://arxiv.org/abs/2606.12748)
- Kim & Oh (2021) and Graesser et al. (2019) measure divergence and dialects at the population level, not per-word lineage. **[checked Kim & Oh; Graesser from memory]** — [NeurIPS 2021](https://proceedings.neurips.cc/paper_files/paper/2021/file/92dfa194391a59dc65b88b704599dbd6-Paper.pdf)

### Inferences
Near-term experiment classification:

**Verification (label as such):**
- Emergent shared sound categories (de Boer 2000; Oudeyer 2005).
- Category merger without functional pressure, and blocking of merger by lexical contrast (Wedel 2006; Blevins & Wedel 2009; Wedel et al. 2013; Tupper).
- S-curve adoption needing replicator selection (Blythe & Croft 2012).
- Phase-transition actuation with multiple teachers (Kirby & Sonderegger 2015).
- Frequent words leading reductive change (Phillips 1984; Bybee; Todd et al. 2019).
- Tree robustness to borrowing (Greenhill et al. 2009).

**Novel (as far as found):**
1. Regular sound change *emerging* as categories emerge, in invented multi-target words with an articulatory synthesizer. Measured by cross-word correlated drift of shared categories.
2. Per-word etymology logging (birth, mutation, borrowing, split) in an emergent spoken language.
3. Running established historical-linguistics tools (LingPy cognate detection, correspondence extraction, Bayesian or distance trees, Bouchard-Côté-style reconstruction) on a family of emergent languages with known ground truth. This tests both the simulation's regularity and the tools' generality.
4. Chain shifts arising in an articulatory-space ABM with a real lexicon.

### Gaps
- No primary source found for etymology-tree tracking in emergent communication. This absence is from a limited search, not a systematic review.
