# Emergence of shared discrete speech-sound categories in simulated populations: mechanisms, necessity, and relevance to our setup

Scope note: primary texts read directly were de Boer's PhD thesis (1999, the basis of de Boer 2000/2001), Oudeyer (2005, JTB; arXiv full text), Tupper (2014, arXiv), Wedel (2006, Linguistic Review; preprint PDF), Wedel (2007, Phonology; preprint PDF), and the abstract and section headings of Zuidema & de Boer (2009). COSMO, Pierrehumbert 2001/2002, Kuhl & Miller 1975, Kluender et al. 1987, Maye et al. 2002, Stevens and Liljencrants & Lindblom are summarised from abstracts and secondary descriptions. Each item says which. Our setup, for reference: Pink Trombone with 4D targets; DTW ear; imitation by picking the nearest of 1,000 random babbled words; no gradual motor learning.

## 1. de Boer (2000, 2001) imitation games: mechanism, what is built in, results

### Takeaway
De Boer's vowel systems emerge only because each agent already has a discrete inventory of vowel prototypes: perception is nearest-prototype classification. Agents add prototypes, shift them, merge them, delete them and insert them, all driven by success/failure feedback after each exchange. Discreteness is built in. What emerges is the number and positions of the vowels, how they are shared, and their realism (dispersion-like configurations). This is close to our "8 learned categories" condition, not to whole-recording agents.

### Cited Findings
- Publications: de Boer, "Self-organization in vowel systems", *Journal of Phonetics* 28 (2000) 441–465; *AI Communications* 13 (2000) 27–39; book *The Origins of Vowel Systems* (OUP 2001). The PhD thesis (VUB Brussels 1999, supervised by Steels) is the full description. — [search summary](https://academic.oup.com/book/48411); [thesis PDF](https://www.ai.rug.nl/~bart/deBoerThesis.pdf)
- The game (thesis §3.5, read directly): the initiator picks a random vowel from its inventory, synthesises it and adds noise. The imitator finds the **closest vowel prototype in its own inventory** and produces that one, also with noise. The initiator classifies the imitation against its own prototypes. The game succeeds if the initiator recovers the vowel it started with, and the initiator then sends **non-verbal success/failure feedback**. — [de Boer thesis](https://www.ai.rug.nl/~bart/deBoerThesis.pdf)
- Inventory updates (thesis, read directly):
  - Every vowel carries use and success counts.
  - After a successful game, the imitator **shifts** the vowel it used toward the heard signal. It does this by hill-climbing over the 6 articulatory neighbours (±step in each of 3 articulatory parameters), because acoustics cannot be inverted directly.
  - After a failure, if the vowel used has a high success/use ratio (threshold θs), the agent **adds a new vowel**: it starts at articulatory (0.5, 0.5, 0.5) and hill-climbs toward the heard sound until there is no further improvement. If the ratio is low, the agent shifts the vowel toward the heard sound instead.
  - Periodic **cleanup** deletes vowels that have been used at least θu times and still have a success ratio below θc.
  - Two vowels that are so close they "will always be confused by the noise" are **merged** by discarding the worse one. Merging "was found to be necessary to prevent large clusters of unsuccessful vowels clustering around the positions where only one good vowel was necessary".
  - A new random vowel is added with low probability pi, "to keep a pressure on the agent to utilise the acoustic space maximally".
  - Inventories start empty. When an agent with an empty inventory must speak, it adds a random vowel.
  - [de Boer thesis](https://www.ai.rug.nl/~bart/deBoerThesis.pdf)
- Built-in versus emergent: the articulatory model (tongue position, height, lip rounding mapped to formants) and the perceptual distance in F1/F2' Bark space are fixed. Prototype discreteness, nearest-prototype perception, the merge rule and the add-on-failure rule are built in. The thesis claims all updates use only local information. — [de Boer thesis](https://www.ai.rug.nl/~bart/deBoerThesis.pdf)
- Noise results (thesis §4.3.1; acoustic and articulatory noise each tested at 0–0.25, 100 runs per cell):
  - Higher acoustic noise gives fewer vowel clusters, because neighbouring prototypes are confused and merged.
  - Realistic systems need acoustic noise of about 0.10–0.20. Below 0.10 the inventories get "unrealistically" large. Above 0.20 there are usually 2 vowels, and long runs at 0.25 end in 3-vowel triangles.
  - Articulatory noise mainly destabilises systems.
  - [de Boer thesis](https://www.ai.rug.nl/~bart/deBoerThesis.pdf)
- Robustness, per the thesis abstract and overview: systems emerge for many parameter settings and survive population turnover (old agents removed, new empty agents added). Dropping non-verbal feedback was tested (ch. 5.2). The conclusion was that "a little bit of non-verbal feedback will probably always be necessary". — [de Boer thesis](https://www.ai.rug.nl/~bart/deBoerThesis.pdf)
- Emergent configurations resemble the dispersion predictions of Liljencrants & Lindblom. — [Zuidema & de Boer 2009, J. Phonetics 37:125–144](https://staff.fnwi.uva.nl/w.zuidema/papers/zuidemadeboer09jop-published.pdf)
- Oudeyer (2005) reports that de Boer's model predicts the most common inventory size as 4, while real languages peak at 5. — [Oudeyer 2005](https://ar5iv.labs.arxiv.org/html/cs/0502086)

### Inferences
- De Boer answers "which categories, and are they shared", not "do categories exist at all". His agents are categorical listeners from the start, so citing de Boer supports *assuming* category-based hearing, plus a feedback-driven maintenance process. It does not show categories arising from holistic hearing.
- Our imitation step already does what de Boer's imitator does, but over whole words: nearest-item lookup in a repertoire. The parts we lack are (i) **shifting the chosen item toward what was heard** (in de Boer this is gradual articulatory hill-climbing), (ii) **merging** items that are always confused, and (iii) **success-gated add/delete**. Shifting needs either gradual motor learning or re-babbling near the target. With a fixed random repertoire of 1,000 words there is nothing to shift, so de Boer-style convergence cannot happen at the sub-word level.
- De Boer's population sharing comes from success feedback plus shifting toward others' productions. Our E13 entrenchment moved targets toward the agent's *own* other targets, and no signal from other agents entered the update. On this reading, no cross-agent agreement is the expected result.

### Gaps
- I could not read the 2000 J. Phonetics paper itself. The mechanism above comes from the thesis, which the paper summarises. Parameter values may differ slightly between the two.
- I did not extract exact success rates or vowel counts from the thesis figures (they are graphical).

## 2. Oudeyer (2005, 2006): coupled perception–production neural maps

### Takeaway
Oudeyer's result is the strongest available demonstration that discrete, shared categories can emerge without being built in. Each agent starts with uniformly distributed neurons, and agents neither imitate nor give feedback. The required ingredient is **coupling within each agent**: the same distribution (the perceptual map and the Hebbian-linked motor map) both shapes what the agent produces and is updated by what it hears, from itself and from others. That positive feedback crystallises the uniform distribution into a few attractors. A nonlinear articulatory-to-acoustic mapping is not necessary for discreteness, but it biases which categories appear.

### Cited Findings
- Citation: Oudeyer, "The self-organization of speech sounds", *Journal of Theoretical Biology* 233(3), 435–449 (2005); arXiv cs/0502086. Book: *Self-Organization in the Evolution of Speech* (OUP 2006). — [arXiv full text](https://ar5iv.labs.arxiv.org/html/cs/0502086); [Cogprints](https://web-archive.southampton.ac.uk/cogprints.org/4107/index.html)
- Architecture (read directly):
  - Each agent has a motor map and a perceptual map of 500 Gaussian-tuned neurons each (σ=0.05), with preferred vectors initialised **uniformly at random**. Unidirectional Hebbian connections run from perceptual to motor neurons.
  - Utterances are sequences of 2–4 motor-neuron targets, with interpolation between targets.
  - Hearing a sound (own or another agent's) moves perceptual preferred vectors toward it. Through the Hebbian coupling this changes which motor targets get produced: hearing a sound "raises the probability that the listener later reuses similar sounds".
  - [Oudeyer 2005](https://ar5iv.labs.arxiv.org/html/cs/0502086)
- What is absent: "agents DO NOT imitate each other in the simulations"; there are no roles, no feedback, no communicative function, and "no repulsive forces in the dynamics". — [Oudeyer 2005](https://ar5iv.labs.arxiv.org/html/cs/0502086)
- Results (read directly):
  - With 20 agents, "all the agents share the same speech code in any one simulation", but the code differs between runs.
  - A single agent listening to itself also crystallises. So the social component is "not necessary for discreteness and compositionality" and is needed only for *sharing*.
  - Discreteness and compositionality "arise thanks to the coupling between perception and production within agents".
  - [Oudeyer 2005](https://ar5iv.labs.arxiv.org/html/cs/0502086)
- Number of categories depends on σ: σ=0.05 gives about 3–10 clusters, σ=0.01 about 6–15. Very large σ collapses everything to 1 cluster; very small σ stays near the uniform, unstable equilibrium. — [Oudeyer 2005](https://ar5iv.labs.arxiv.org/html/cs/0502086)
- Nonlinearity:
  - With a linear 2D synthesiser the system still crystallises (3 shared attractors in the example), so nonlinearity is "not necessary".
  - With a realistic vowel synthesiser (formants mapped to a 2D perceptual space; 500 runs), the most frequent inventory size is 5, as in UPSID (451 languages). The most frequent system of each size below 8 vowels is predicted fairly well, but large inventories are not reproduced.
  - Two frequent simulated systems (9.1% and 6% of runs) never occur in UPSID.
  - [Oudeyer 2005](https://ar5iv.labs.arxiv.org/html/cs/0502086)
- Later framing (Oudeyer chapter): "a basic neural equipment for adaptive holistic vocal imitation, coupling directly motor and perceptual representations in the brain, can generate spontaneously shared combinatorial structure". — [Springer chapter](https://rd.springer.com/content/pdf/10.1007%2F978-3-642-36086-2_9.pdf)

### Inferences
- The mechanism is **one shared representation used for both hearing and speaking, updated by everything heard**. It has two halves: perceptual entrenchment (heard tokens attract the representation) and production that samples from that representation. Our E13 entrenchment had the production half only: targets were pulled toward the agent's own other targets. Nothing heard from others changed the production distribution except through which whole word got picked. Oudeyer predicts exactly our E13 pattern: some private clustering (a single agent self-crystallises) but no shared code.
- Oudeyer's units are **targets inside utterances**, and the maps are updated per target. A word-level DTW ear with no segment-level representation gives no per-target attractor to update. The minimal Oudeyer-style change for us:
  - keep a population of target prototypes per agent (like the neurons);
  - after hearing a word, align it (DTW already gives an alignment path) and pull the nearest prototypes toward the heard target frames;
  - generate new babble or productions from the prototypes rather than from a fixed uniform random repertoire.
- The key practical point: Oudeyer's production distribution is *continuously re-sampled from the adapted map*. A fixed babble repertoire of 1,000 words is frozen, so heard input cannot reshape what is producible. That alone blocks this mechanism.

### Gaps
- The paper reports no explicit ablation that removes the perception–production coupling. Its necessity is argued from the mechanism, not tested.
- I could not access the 2006 book text. The claims here come from the 2005 article.

## 3. Exemplar models (Pierrehumbert 2001/2002, Wedel 2004/2006/2007, Tupper 2014): is production-only entrenchment enough?

### Takeaway
In exemplar models, production-side entrenchment (averaging the sampled exemplar with its neighbours) mainly *narrows* existing categories and stops them broadening under noise. It does not create contrast between categories, and on its own it pulls categories together toward merger. Keeping categories distinct needs a **perception-side** process: storing tokens by how they are perceived (competition), and in Tupper's analysis **discarding** misclassified or ambiguous tokens. The perception–production loop (storing what is heard, producing from what is stored) is the backbone of every one of these models. A production-only habit inside one speaker is not the mechanism these papers study.

### Cited Findings
- Pierrehumbert (2001), "Exemplar dynamics: word frequency, lenition and contrast", in Bybee & Hopper (eds.), *Frequency and the emergence of linguistic structure*, pp. 137–157:
  - Production picks a random exemplar, shifts it by a lenition bias and adds noise. The output is stored back, so frequent words change faster.
  - "Entrenchment" (averaging over a neighbourhood of exemplars in production) counteracts noise-driven broadening.
  - [Pierrehumbert 2001 PDF](https://www.phonetik.uni-muenchen.de/~jmh/lehre/sem/ws2425/lectures/ma_desktop/ma2024_2025_lit/pierrehumbert2001.pdf); description via [Gafos & Kirov 2010](https://www.ling.uni-potsdam.de/~gafos/papers/Gafos%20-%20Kirov%202010.pdf)
- Gafos & Kirov (2010) note that Pierrehumbert does not fully spell out how entrenchment interacts with lenition. — [Gafos & Kirov 2010](https://www.ling.uni-potsdam.de/~gafos/papers/Gafos%20-%20Kirov%202010.pdf)
- Pierrehumbert (2002) tags segmental exemplars with their word. — via [PMC8387583](https://pmc.ncbi.nlm.nih.gov/articles/PMC8387583) (secondary)
- Wedel (2006), "Exemplar models, evolution and language change", *The Linguistic Review* 23(3): 247–274 (read directly):
  - "if all variant pronunciations… are stored and potentially reproduced… noise-driven accumulation of variation should cause categories to inexorably broaden, eventually… los[ing] all contrast with other, nearby categories."
  - Two narrowing forces: random *pruning* of lines of descent through memory decay, and Pierrehumbert-style *blending* (production target = average of the chosen exemplar and 2 more exemplars drawn from a Gaussian window around it). Blending "produces a steady reversion to the mean over the entire category" and gives a unimodal category.
  - Cross-category blending makes "category merger… the rule", so something else (selection or competition for contrast) must keep categories apart.
  - [Wedel 2006 preprint](https://langev.com/pdf../../pdf/wedel06exemplarModel.pdf); [publisher](https://www.degruyterbrill.com/document/doi/10.1515/TLR.2006.010/pdf)
- Wedel (2004) and the category-competition demos: an output stored in the *nearest* category rather than its source category ("variant trading") keeps categories from drifting into the same region. Without competition they can overlap. — [Wedel 2004 ACL SIGPHON](https://preview.aclanthology.org/fix_video/W04-0101.pdf); [1D demo](https://dingo.sbs.arizona.edu/~wedel/publications/1DCategoryCompetition.html); [2D demo](https://dingo.sbs.arizona.edu/~wedel/simulations/LexicalCompetition.html)
- Wedel & Fatkullin: with perception–production feedback, competition in the boundary region reduces overlap between categories. — [Wedel & Fatkullin](https://archive.math.arizona.edu/ibrahim/wedel.pdf) (from search snippet; not read in full)
- Wedel (2007), "Feedback and regularity in the lexicon", *Phonology* 24(1): 147–185 (read directly):
  - "under the influence of positive feedback, gradient biases in usage can convert an initially gradient and variable distribution of lexical behaviors into a more categorical, and often simpler, pattern."
  - Two named sources of attraction: **motor entrenchment in production** and the **perceptual magnet effect in perception** (warping toward category centres before categorisation; Guenther & Gjaja 1996).
  - Hybrid gestures stored as exemplars give "a pathway for increased sharing of gestures between similar sounds, up through and including full category merger". This is a cross-category attraction like our cross-word entrenchment.
  - [Wedel 2007 preprint](https://langev.com/pdf../../pdf/wedel07feedbackLexicon.pdf); [Cambridge](https://www.cambridge.org/core/journals/phonology/article/feedback-and-regularity-in-the-lexicon/DF72754843C8B9796CAABC09F6083B86)
- Tupper (2014), "Exemplar dynamics models of the stability of phonological categories", arXiv:1405.0049 (read directly):
  - Builds on Pierrehumbert 2001, Wedel 2006, Ettlinger 2007 and Blevins & Wedel 2009.
  - With entrenchment (α) and lenition (β), a single category reaches a Gaussian equilibrium with variance s² = σ²/(1−(1−(α+β))²).
  - "No competition": two categories evolve independently. "Pure competition" (p=1): slow merger. "Competition with discards": stable, distinct categories in 1D and 2D.
  - Conclusion: "it is necessary that anomalous speech tokens of a given category are discarded" for distinct categories to persist.
  - The model pools exemplars across the population rather than modelling individuals.
  - [Tupper 2014](https://ar5iv.labs.arxiv.org/html/1405.0049)
- Guenther & Gjaja (1996), *JASA* 100(2): 1111–1121: the perceptual magnet effect emerges from self-organising map formation, because cell preferences become non-uniform in proportion to the input distribution. This is a perception-side, input-driven attractor. — [BU repository](https://open.bu.edu/items/1b0f3734-2e58-4700-ad64-3b003afccd66); [PDF](https://brucehayes.org/251English/Readings/GuentherGjaja1996.pdf)

### Inferences
- E13's result (small private reuse, no cross-agent agreement, a communication cost) is what this literature predicts.
  - Production-only cross-word entrenchment is Wedel's "cross-category blending". It pulls distinct targets together (merger), which costs contrast and therefore understanding.
  - Nothing in it is tied to other speakers, so there is no route to agreement.
  - Nothing discards or repels confusable tokens, so contrast is not protected.
- The minimal exemplar-style recipe for shared categories in our setup has three parts. (1) Store *heard* targets: perception-side entrenchment and storage, including others' speech. (2) Produce from that store. (3) Add a contrast-protecting process: competition plus discarding tokens that were misunderstood, or tokens whose nearest category is ambiguous. Communicative success/failure in our games is a natural discard signal, much like de Boer's success-gated cleanup.
- "What prevents scatter?" Entrenchment or blending, and pruning through decay. "What prevents collapse?" Competition with discards, or functional selection (success-based). Both forces are needed.

### Gaps
- "Kirby/others" on exemplar categories: I found no specific Kirby paper on exemplar-based phonetic category emergence. Kirby's iterated-learning work (with Verhoef, Tamariz) addresses combinatorial structure in whistled or visual signals and was not covered here.
- I could not read the Wedel & Fatkullin paper or the Wedel 2004 dissertation in full.
- Pierrehumbert's own text on entrenchment was not read directly (the Indiana PDF host failed). The description relies on Wedel 2006 and Gafos & Kirov 2010.

## 4. COSMO (Moulin-Frier, Diard, Schwartz & Bessière 2015) and related Bayesian perceptuo-motor models

### Takeaway
COSMO is a Bayesian framework that models an agent's perception and production as inference over a joint model of motor, sensory and object variables (Communicating Objects using Sensory-Motor Operations). Agents interact in deictic games. It is reported to predict the main regularities of vowel, stop-consonant and syllable systems. The perceptuo-motor variant, which combines auditory and motor knowledge, is the one usually credited with the best match. I could not verify the variant-by-variant comparison.

### Cited Findings
- Citation: Moulin-Frier, Diard, Schwartz & Bessière (2015), "COSMO: A Bayesian modeling framework for studying speech communication and the emergence of phonological systems", *Journal of Phonetics* 53: 5–41 (open access). The abstract claims the model can "predict the main regularities in vowel, stop consonant and syllable systems". — [author page](https://clement-moulin-frier.github.io/bibliography/moulinfrier2015cosmo); [HAL hal-01230175](https://hal.archives-ouvertes.fr/hal-01230175)
- Precursors: Moulin-Frier et al. (2008, ISSP), "Emergence of a language through deictic games within a society of sensori-motor agents in interaction", shows convergence on a common phonological code. Also a 2011 chapter, "Emergence of articulatory-acoustic systems from deictic interaction games in a 'Vocalize to Localize' framework" (Advances in Interaction Studies, pp. 193–220). — [2008](https://clement-moulin-frier.github.io/bibliography/moulin-frier_emergence_2008); [2011](https://benjamins.com/catalog/ais.1.13mou)
- Moulin-Frier, Nguyen & Oudeyer review open challenges, including embodied self-organisation and active exploration in the emergence of speech forms. — [arXiv 1601.00816](https://arxiv.org/pdf/1601.00816)

### Inferences
- COSMO's deictic games give agents a shared referent (an object). That is a functional pressure like our referential games, and stronger than Oudeyer's purely self-organising setup. Like de Boer, COSMO's categories are indexed by the communicative object, so discreteness is partly supplied by the discrete set of referents.

### Gaps
- Not verified directly (HAL was bot-blocked and the author page gives only the abstract): which COSMO variant (motor-only, auditory-only, perceptuo-motor) reproduces which regularity; the quantitative fits; whether the categories come from discrete objects or from self-organisation in continuous space.

## 5. Quantal theory, dispersion theory, and nonlinearity as a source of categories

### Takeaway
Two classic non-agent accounts predict *where* categories sit, not whether discreteness arises. Quantal theory (Stevens 1972, 1989) holds that nonlinear articulatory-to-acoustic mapping creates stable acoustic plateaus. Dispersion theory (Liljencrants & Lindblom 1972; Lindblom 1986) holds that vowel inventories maximise perceptual contrast. In agent simulations, Oudeyer found nonlinearity *not necessary* for discreteness but it shapes which categories win. De Boer's emergent systems reproduce dispersion-like configurations.

### Cited Findings
- In quantal theory, the acoustic signal inherits quantal properties from nonlinearities in the articulation-to-acoustics mapping; Stevens (1989) elaborates Stevens (1972). — [Wikipedia summary](https://Www.wikipedia.org/wiki/Quantal_theory_of_speech) (secondary); [ICPhS 1991 paper](https://www.coli.uni-saarland.de/Phonetics/icphs/ICPhS1991/12_ICPhS_1991_Vol_4/p12.4_406.pdf)
- Quantal theory is criticised for wrong predictions, e.g. [ɛ], the fourth most common vowel, is not quantally stable. — [secondary source via search](https://core.ac.uk/download/200997798.pdf)
- Liljencrants & Lindblom (1972, *Language* 48) found vowel positions by maximising the distances between n vowels in formant space (a repulsion analogy). Dispersion–Focalization Theory (Schwartz et al. 1997) adds a focalization term. — [search summaries](https://publikationen.ub.uni-frankfurt.de/opus4/files/30844/ZASPiL_28_2002_09_Vallee_etal.pdf)
- Oudeyer 2005: a linear synthesiser still yields discrete shared categories, while a nonlinear vowel synthesiser biases them toward UPSID-like systems. — [Oudeyer 2005](https://ar5iv.labs.arxiv.org/html/cs/0502086)
- Zuidema & de Boer (2009), *J. Phonetics* 37: 125–144:
  - Signals are trajectories through acoustic space, and repertoires are hill-climbed to minimise confusion probability.
  - There is "a path of ever increasing fitness from unstructured, holistic signals to structured signals that can be analyzed as combinatorial", and the optimal configuration depends on the noise level.
  - The paper notes that earlier trajectory models (Lindblom et al. 1984; de Boer 1999 ch. 7) "were still about the emergence of categories, because the sequencing of sounds is taken as given".
  - [Zuidema & de Boer 2009](https://staff.fnwi.uva.nl/w.zuidema/papers/zuidemadeboer09jop-published.pdf) (abstract and intro read; results not read in full)

### Inferences
- Pink Trombone has strong nonlinearities (velum and lip closure produce near-step acoustic changes; formants saturate at extreme tongue positions). Quantal plateaus could bias any emergent categories toward stable regions. But by both Oudeyer and quantal theory, plateaus do not by themselves produce population-shared discreteness. You still need a feedback loop that concentrates productions.
- Zuidema & de Boer is the closest result to "words as whole trajectories under DTW-like confusability": optimising whole-signal distinctiveness under noise can by itself push holistic signals toward reused, combinable parts ("superficial combinatoriality"). That suggests a communicative-success-driven optimisation over whole words could produce sub-word reuse in our system, *if* agents can modify words gradually (hill-climbing). A lookup-only repertoire cannot.

### Gaps
- Stevens 1972/1989 and Liljencrants & Lindblom 1972 were not read directly. The details come from secondary summaries. I could not confirm Stevens 1989's exact title or pages (J. Phonetics vol. 17 per one citation).
- No simulation found that specifically isolates "nonlinearity creates shared categories" in a population with holistic hearing.

## 6. Categorical perception in animals and infant distributional learning: does it justify assuming categorical hearing?

### Takeaway
Partly. Animal studies show that some phonetic boundaries (e.g. voicing VOT boundaries) and category learning come from general auditory mechanisms. That supports a modest built-in tendency toward category-like hearing at natural acoustic boundaries, not a built-in inventory of categories. Infant distributional learning (Maye et al. 2002) shows that categories are *learned* from bimodal input statistics. Together they justify assuming a **general-purpose category learner in hearing** (like our online competitive learning). They do not justify fixing the categories in advance. Note also that distributional learning presupposes a clustered input distribution; it cannot explain where clustering first came from in a population.

### Cited Findings
- Kuhl & Miller (1975, *Science*; 1978, *JASA*): chinchillas show the same voiced–voiceless phonetic boundaries as humans, and the boundary location shifts with place of articulation as in humans. — [Kuhl & Padden 1982 PDF](https://ilabs.uw.edu/sites/default/files/1982%20Kuhl%20_%20Padden.pdf); [Springer review](https://link.springer.com/article/10.1007/s10071-011-0441-2) (secondary descriptions)
- Kluender, Diehl & Killeen (1987, *Science*): Japanese quail learned to categorise /d/-initial syllables against /b/ and /g/ across novel vowel contexts. — [Kluender, Lotto & Holt 2005](https://labs.la.utexas.edu/holtlab/files/2024/07/2005_KluenderLottoHolt.pdf) (secondary)
- Speech-perception abilities are widely shared with mammals (Kuhl & Miller 1975/78; Hienz et al. 1996) and birds (Kluender et al. 1987; Dooling & Brown 1990; Ohms et al. 2010). — [Springer review](https://link.springer.com/article/10.1007/s10071-011-0441-2)
- Maye, Werker & Gerken (2002), *Cognition* 82: B101–B111: 6- and 8-month-olds exposed to a bimodal distribution on a [da]–[ta] continuum discriminated the endpoints; infants exposed to a unimodal distribution did not. — [Arizona PDF](https://psychology.arizona.edu/sites/default/files/2024-01/2002%20Maye%2CWerker%26Gerken.pdf); [abstract](https://experts.arizona.edu/en/publications/infant-sensitivity-to-distributional-information-can-affect-phone/)
- Maye, Weiss & Aslin (2008): bimodal exposure can enhance sensitivity to a harder voicing contrast. — [PMC3646897](https://pmc.ncbi.nlm.nih.gov/articles/PMC3646897)
- Feldman et al. (2013, *Cognition* 127: 427–438): a lexical–distributional learner uses word-level context to separate overlapping phonetic categories. This is directly relevant to agents that hear whole words. — [Feldman et al. 2013](https://users.umiacs.umd.edu/~nhf/papers/LexicalDistributionalLong.pdf)

### Inferences
- A defensible position for our project: "agents have a general distributional category learner in hearing (biologically plausible: animals and infants), but which categories exist and whether they are shared must emerge." Our E-series "8 learned categories" already matches this, apart from the fixed count of 8 and the known segment boundaries. Both are extra assumptions. The number of categories could be made adaptive (de Boer-style add/merge, or Oudeyer-style σ-controlled crystallisation). Known boundaries could be replaced with DTW-derived alignment.
- Categorical hearing alone does not produce *shared* categories. In Oudeyer and de Boer, sharing comes from production being driven by the hearing representation, plus interaction. Our 8-category agents agreed more probably because heard tokens were mapped onto categories that also drive production: a de Boer/Oudeyer-type loop.

### Gaps
- Original Kuhl & Miller 1975 and Kluender et al. 1987 papers were not read. Details come from reviews.
- I did not verify claims that animals lack the perceptual magnet effect (Kuhl 1991, monkeys versus infants). Often cited, unverified here.
- No primary result found on whether animal or general auditory boundaries line up with Pink Trombone's acoustic plateaus.

## 7. Categories when imitation is lookup in a fixed random babble repertoire versus gradual motor learning

### Takeaway
I found no study where imitation is pure lookup from a fixed, randomly babbled whole-word repertoire and shared sub-word categories still emerge. Every successful model gives agents a way to *move* their production repertoire toward what they hear:
- de Boer: articulatory hill-climbing shifts and additions;
- Oudeyer: perceptual and motor maps that adapt and are re-sampled;
- Zuidema & de Boer: hill-climbing over trajectories;
- exemplar models: storing heard tokens and reproducing them;
- neural agents such as Georges & Lavechin: learned inverse models.

A frozen repertoire removes the positive-feedback channel that all these mechanisms rely on.

### Cited Findings
- de Boer: new vowels are created by starting from the articulatory centre and hill-climbing toward the heard sound; successful vowels are shifted toward heard sounds. This is gradual, analysis-by-synthesis motor adaptation, not lookup. — [de Boer thesis](https://www.ai.rug.nl/~bart/deBoerThesis.pdf)
- Oudeyer: motor targets are produced from Hebbian-linked maps whose preferred vectors move with every heard sound ("learning the perceptual/motor mapping through vocal babbling"), so the babble distribution itself changes. — [Oudeyer 2005](https://ar5iv.labs.arxiv.org/html/cs/0502086)
- Georges & Lavechin (2024), "Decode, Move and Speak!", *Computational Linguistics* 50(4):
  - An agent repeats auditory speech by controlling a virtual vocal tract.
  - It is noted that prior work generally does not learn the acoustic-to-articulatory mapping jointly with discrete units, and that earlier imitation agents (Beguš et al. 2023; Georges et al. 2022) imitate without explicitly decoding discrete units.
  - Follow-up: Lavechin & Hueber (EMNLP 2025), a self-supervised imitation model with feature extractor, inverse model and synthesiser.
  - [Georges & Lavechin 2024](https://aclanthology.org/2024.cl-4.5.pdf); [Lavechin & Hueber 2025](https://aclanthology.org/anthology-files/pdf/emnlp/2025.emnlp-main.1217.pdf) (from search snippets; not read in full)

### Inferences
- Under lookup from a fixed random repertoire, what an agent can say is fixed at birth, and interaction only changes *which* random words are used. Shared sub-word categories can then emerge only through selection among pre-existing random words. If the 1,000 words are independently random per agent, there are few shared sub-word regularities to select from. That fits our weak E13 result.
- Options that keep the "no gradual articulatory learning" flavour but restore the feedback loop:
  - **Re-babbling around heard material**: new babble is sampled near targets the agent has aligned from heard words (Oudeyer-like; the repertoire's distribution tracks input).
  - **Storing heard words as exemplars**, re-synthesised by local lookup per target (a per-target nearest prototype instead of a whole-word nearest neighbour).
  - **Success-gated add/merge/discard** of repertoire items (de Boer and Tupper).
  - All of these should be logged as learner-ability changes.

### Gaps
- No direct literature found on fixed-repertoire lookup imitation. This is an absence finding (searches were limited), not proof that none exists.
- Beguš et al. 2023 and Georges et al. 2022 were not read; their relevance (whether discrete categories emerged) is unverified.
