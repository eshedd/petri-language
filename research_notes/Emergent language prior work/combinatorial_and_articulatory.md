# Combinatorial phonology (duality of patterning) and articulatory synthesizers in emergence/imitation

Scope: emergence of reuse of a small sound inventory across words (combinatorial phonology, Hockett's duality of patterning), in simulations and human lab experiments, plus articulatory-synthesizer work in imitation and emergent communication. Written for a project in which Pink Trombone agents (4D targets, words of 1-6 targets x 150 ms, DTW ear, imitation by nearest of 1,000 babbled words) do NOT show above-chance sound reuse unless given 8 built-in categories.

Verification note: two key PDFs (Zuidema & de Boer 2009; Oudeyer 2005 JTB) came back from fetching as unreadable binary, and no PDF text extractor was available locally. Claims about those papers below come from abstracts and index pages. Anything recalled from memory and not confirmed this session is marked **[unverified]**.

## Q1. Zuidema & de Boer (2009): what pressure produced combinatoriality?

### Takeaway
Zuidema & de Boer get combinatorial phonology by optimizing a repertoire of signals, each a trajectory through a continuous acoustic space, for perceptual distinctiveness under noise. Combinatorial structure is the noise-robust solution and, in their framing, the evolutionarily stable one. The pressure is explicit selection for whole-repertoire distinctiveness. Faithful imitation alone does not supply it.

### Cited Findings
- Citation: W. Zuidema & B. de Boer, "The evolution of combinatorial phonology," *Journal of Phonetics* 37(2), 2009, pp. 125-140 (the PDF header gives 125-144), doi 10.1016/j.wocn.2008.10.003. The abstract says the paper offers "a novel model to investigate the hypothesis that combinatorial phonology results from optimizing signal systems for perceptual distinctiveness." — [UvA DARE record](https://dare.uva.nl/id/3ebdf67b-51ae-4edc-aaa5-c13dbc0f6e27); [author PDF](https://staff.fnwi.uva.nl/w.zuidema/papers/zuidemadeboer09jop-published.pdf)
- Signals are trajectories through a 2-D acoustic space, so both holistic and combinatorial signals have temporal structure. In this abstract model of speech-sound evolution, combinatorial phonology is "a solution for robustness against noise and the only evolutionary stable strategy." — [ResearchGate abstract](https://www.researchgate.net/publication/228575769_The_evolution_of_combinatorial_phonology); [ILLC preprint PP-2005-30](https://eprints.illc.uva.nl/id/eprint/175/)
- From the PDF outline (section headings only), the model includes trajectory representation, confusion probabilities, a hill-climbing heuristic that optimizes distinctiveness, an individual-based model, "why trajectories stretch out," "distinctiveness as a non-linear function of distances," "optimal configuration depending on noise level," and a discussion of "crystallization in the perception-imitation cycle." — [author PDF](https://staff.fnwi.uva.nl/w.zuidema/papers/zuidemadeboer09jop-published.pdf) (outline only; body text not read)
- Follow-up: de Boer & Zuidema, "Multi-agent simulations of the evolution of combinatorial phonology," *Adaptive Behavior*, 2010. — [UvA DARE](https://dare.uva.nl/id/b67ab03e-7c58-4ac4-b22e-34ec3d19053a)
- Later papers cite de Boer (2000) and Zuidema & de Boer (2009) for showing that when computer agents interact through imitation games, a pressure to keep signals distinct produces discrete vowel systems and combinatorial organization. — [Verhoef 2012, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3638972)
- Zuidema & de Boer's 2018 review (*Current Opinion in Behavioral Sciences*) says combinatorial architecture is agreed to be a language universal, but "there is a lack of clarity regarding its building blocks." — [UvA PDF](https://pure.uva.nl/ws/files/35090043/The_evolution_of_combinatorial_structure_in_language.pdf)
- Later literature distinguishes "superficial" combinatorial structure (visible to an outside observer, but the users are not aware of it) from productive combinatoriality (users actively use it). — search snippets around [Zuidema & de Boer 2018](https://pure.uva.nl/ws/files/35090043/The_evolution_of_combinatorial_structure_in_language.pdf). This needs checking against the full text.

### Inferences
- The project's imitation-by-lookup over a fixed random babble set never optimizes the repertoire as a whole for mutual distinctiveness. No step pushes word A's target t away from word B's, or snaps near-identical targets together. So the project lacks the mechanism Z&dB rely on, and the null reuse result fits their framing.
- The section "distinctiveness as a non-linear function of distances" suggests the mechanism is that, under a saturating confusion function, the repertoire is most distinct when trajectory segments sit on a few maximally separated points and words differ by combining them. That is a pressure on positions in the space. A DTW ear that scores whole-word distance could in principle supply such a pressure, but only if some process moves word targets in response to confusions.
- Direct applicability: high. The model is closest to the project's setup (continuous trajectories, perceptual confusability).

### Gaps
- Exact quantitative results (reuse measure, how the optimum changes with noise level, number of signals) could not be read. The PDF is binary-only here. Recommend reading the PDF directly.
- From memory [unverified]: Z&dB report that combinatorial reuse emerges only when there is a temporal or dynamic coupling, because optimization acts on whole trajectories and a segment's optimal position depends on the other signals. Also from memory: the 2010 Adaptive Behavior paper shows that the same outcome arises in a multi-agent imitation game with no global optimizer. Check both before relying on them.

## Q2. Verhoef, Kirby & de Boer slide-whistle iterated learning: does combinatorial structure emerge culturally in humans, and under what conditions?

### Takeaway
Yes. In meaningless whistle sets passed down chains of human learners, combinatorial structure (recurring short elements, and constraints on how they combine) emerged within about 10 generations with only 12 whistles, far below signal-space saturation. Transmission error fell at the same time. Learnability and memory compression, not crowding, look like the driver. When meanings are attached and iconicity is possible, combinatorial structure still emerges but its onset is delayed.

### Cited Findings
- Verhoef (2012), "The origins of duality of patterning in artificial whistled languages," *Language and Cognition* 4(4):357-380. Four chains x 10 generations, 40 participants. Each participant learned 12 whistles from the previous generation and recalled them. All chains started from the same 12 whistles, chosen to have no combinatorial structure. — [PMC3638972](https://pmc.ncbi.nlm.nih.gov/articles/PMC3638972)
- Participants were not allowed to reproduce near-duplicate whistles, which imposed an artificial pressure for expressivity/distinctness. — [PMC3638972](https://pmc.ncbi.nlm.nih.gov/articles/PMC3638972)
- Results:
  - Entropy of the whistle sets fell significantly across generations (Page's trend test, p < 0.001). Entropy was measured on a coding of plunger movements, because the acoustic measure was unreliable.
  - Recall error fell significantly (p < 0.05).
  - By late generations, whistles shared recurring elements (short level tones, falling-rising slides) and constraints such as limits on movements per segment. The specific elements differed between chains. — [PMC3638972](https://pmc.ncbi.nlm.nih.gov/articles/PMC3638972)
- Productivity test (perceptual category game): participants learned good/bad alien categories from six sounds, which came either from one intact emergent language or from a mix of two broken-up languages. On new sounds, the intact condition scored a median of 47/54 vs the mixed condition's 23.5 (chance about 27), p < 0.001. The structure was usable by learners, not just superficial. — [PMC3638972](https://pmc.ncbi.nlm.nih.gov/articles/PMC3638972)
- Verhoef argues this contradicts Hockett's crowding account (a growing vocabulary fills the signal space). Structure emerged with only 12 whistles. She attributes it to learnability: whistles that fit learners' biases survive, and structure reduces memory load. The building blocks looked gestural (plunger movements) rather than acoustic. — [PMC3638972](https://pmc.ncbi.nlm.nih.gov/articles/PMC3638972)
- Verhoef, Kirby & de Boer (2014), *Journal of Phonetics*, is cited as showing that combinatorial structure can arise from continuous signals through iterated learning. — cited in [escholarship PDF](https://escholarship.org/content/qt9rh914kc/qt9rh914kc.pdf). Full text not retrieved.
- Verhoef, Kirby & de Boer (2016), *Cognitive Science* (doi 10.1111/cogs.12326): adding meanings that permit iconic mappings delays the onset of combinatorial structure. Iconicity appears quickly and then erodes over generations as combinatorial structure develops. — summarized in [escholarship](https://escholarship.org/content/qt9rh914kc/qt9rh914kc.pdf) and [core.ac.uk](https://core.ac.uk/download/322478087.pdf) (secondary summaries)

### Inferences
- Key mechanism: each learner reproduces from memory under a learning bottleneck, and their reproduction is regularized toward what they already produce. Errors are biased toward recombining existing parts (the paper reports overgeneralization by mirroring, combining and repeating). The project's babble-lookup imitator has no such bias. Its errors move a copy toward a random babbled neighbor, not toward the agent's own existing parts. That fits the observed ~75% loss of built-in part structure per copy.
- The no-duplicates rule in Verhoef's design is an explicit distinctness pressure, so her result is not "learnability alone." It is learnability plus distinctness.
- Direct applicability: high. Continuous, articulatory, meaningless or low-meaning signals passed by imitation are the closest human analog to the project.

### Gaps
- Exact quantitative results of the 2014 J. Phonetics paper ("economy" measure, number of chains) and of the 2016 paper were not retrieved.
- Whether structure emerges without the no-duplicates filter was not established here.

## Q3. Signal-space size and dimensionality, Hockett, Nowak & Krakauer, Roberts & Galantucci, Del Giudice, Little et al.

### Takeaway
The classic theoretical case (Hockett; Nowak & Krakauer 1999) is that combining a few easily discriminated units beats adding ever more holistic signals once errors and crowding bite. The experimental evidence for crowding as the trigger is weak. Structure shows up with small vocabularies (Verhoef). Conventionalization and learnability matter (Roberts & Galantucci; Del Giudice). Signal-space dimensionality affects structure largely through how easy iconicity is (Little et al. 2017). This remains contested.

### Cited Findings
- Nowak & Krakauer (1999), "The evolution of language," *PNAS* 96:8028-8033. Errors in signal production and perception limit how many objects a protolanguage can describe. The error limit is "not overcome by employing more sounds but by combining a small set of more easily distinguishable sounds into words." — [PNAS](https://www.pnas.org/doi/abs/10.1073/pnas.96.14.8028); [PDF](https://langev.com/pdf/nowak99theEvolution.pdf)
- Nowak, Krakauer & Dress (1999), "An error limit for the evolution of language," *Proc. R. Soc. B*: holistic signals have an error limit on the fitness of a signal system, which is overcome by combining phonemes into words. — [Royal Society](https://royalsocietypublishing.org/doi/10.1098/rspb.1999.0898)
- Roberts & Galantucci (2012), "The emergence of duality of patterning: Insights from the laboratory," *Language and Cognition* 4(4):297-318. This experimental-semiotics study tested two hypotheses: that duality of patterning (DP) is a necessary solution for conveying many meanings, and that it arises from conventionalization. Measuring DP proved hard, "suggesting that the concept of DP may need some overhauling." — [Glottolog ref](https://glottolog.org/resource/reference/id/429075); special-issue intro by de Boer, Sandler & Kirby [Cambridge PDF](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/2B00B63029F83AC53EA95D474124D6EB/S1866980800000685a.pdf/div-class-title-new-perspectives-on-duality-of-patterning-introduction-to-the-special-issue-div.pdf)
- Del Giudice (2012) is cited alongside Verhoef et al. (2014) as lab evidence that combinatorial structure arises through iterated learning. — [escholarship](https://escholarship.org/content/qt9rh914kc/qt9rh914kc.pdf)
- Little, Eryılmaz & de Boer (2017), "Signal dimensionality and the emergence of combinatorial structure," *Cognition* 168:1-15. Experiments had "failed to show a strong correlation between signal space crowding and the emergence of combinatorial structure." The paper relates signal-space dimensionality to both crowding and iconicity. The closer the signal and meaning topologies, the easier iconic structure is. — [UWE repository](https://uwe-repository.worktribe.com/output/879233/signal-dimensionality-and-the-emergence-of-combinatorial-structure); [MPG PDF](https://pure.mpg.de/pubman/item/item_2447913_5/component/file_2453523/little_etal_2017.pdf); [PubMed 28641078](https://www.pubmed.gov/28641078/)
- Related MPI item: Little & Eryılmaz, "Did the pressure for discrimination trigger the emergence of combinatorial structure?" — [MPI](https://www.mpi.nl/publications/item2351032/did-pressure-discrimination-trigger-emergence-combinatorial-structure)
- Loreto et al. (2012, *PLoS ONE*), "Naming a structured world," proposes a cultural route to DP; cited in a 2016 arXiv paper quantifying DP. — [arXiv 1602.03661](https://arxiv.org/pdf/1602.03661)

### Inferences
- The project has 4-D continuous targets and up to 6 targets per word, so the signal space is huge relative to vocabulary. By the Nowak/crowding logic there is no pressure to reuse until the vocabulary is large or noise is high. A test that follows from this: shrink the effective space (noise on targets, a coarser ear) or grow the vocabulary, and see whether reuse rises.
- Little et al. imply that if meanings have a topology and the signal space can mirror it, iconic and holistic solutions compete with combinatorial ones.

### Gaps
- Del Giudice (2012) details are not verified. From memory [unverified]: "The emergence of duality of patterning through iterated learning: Precursors to phonology in a visual lexicon," *Language and Cognition* 4(4), which used drawn graphical signs.
- The specific experimental manipulation and numbers in Little et al. 2017 were not retrieved. From memory [unverified]: participants used an audio "theremin"-like Leap Motion device with 1-D vs 2-D signal mappings.
- Hockett's (1960) original "duality of patterning" text was not fetched. The definition here comes from secondary use.

## Q4. Neural/RL emergent communication over continuous or audio channels

### Takeaway
Very little work exists. The main example (Eloff et al., arXiv 2021, revised 2023) has the speaker emit discrete phone sequences that a synthesizer renders and a noisy channel carries. The discrete units are given, not emergent. Its result is that acoustic noise yields redundancy (repeated bigrams) and somewhat more compositional protocols. I found no deep-RL multi-agent work in which discrete reused units emerge from a continuous articulatory vocal tract.

### Cited Findings
- Eloff, Räsänen, Engelbrecht, Pretorius & Kamper, "Towards Learning to Speak and Hear Through Multi-Agent Communication over a Continuous Acoustic Channel," arXiv 2111.02827 (Nov 2021, rev. May 2023). The speaker sees a target and generates a phone sequence, which is synthesized, passed through a realistic noisy acoustic channel, and decoded by the listener. — [arXiv](https://arxiv.org/abs/2111.02827v2); [ar5iv](https://ar5iv.labs.arxiv.org/html/2111.02827)
- Findings, all from the abstract with no numbers retrieved:
  - Unlike the discrete case, the acoustic speaker learns redundancy that improves listener coherence.
  - It develops more compositional protocols that "implicitly compensate for transmission errors."
  - DQN beats earlier REINFORCE methods.
  - Agents often repeat the same bigrams.
  - The authors name articulation as future work, suggesting imitation learning to guide exploration of the very large articulatory action space.
  - [arXiv abs](https://arxiv.org/abs/2111.02827v2); [arXiv PDF](https://arxiv.org/pdf/2111.02827)
- A Stellenbosch MSc thesis version (Eloff, 2023) exists. — [SUNScholar](https://scholar.sun.ac.za/handle/10019.1/127261)
- A MARL-for-language-evolution review notes that articulatory control is hard because of the vocal tract's complex morphology and the highly nonlinear articulatory-to-acoustic mapping. — [arXiv 2002.08878](https://arxiv.org/pdf/2002.08878)
- "On the Spontaneous Emergence of Discrete and Compositional Signals" (arXiv 2005.00110) studies discreteness emerging from continuous signals in neural agents. Not an audio channel. — [arXiv](https://arxiv.org/pdf/2005.00110)
- Georges et al. (2024, *Computational Linguistics* 50(4)), "Decode, Move and Speak!": an agent learns, by vocal imitation, to drive a pre-trained neural articulatory synthesizer and builds discrete units. Units learned from articulatory data are significantly longer than units learned from acoustic data. Single-agent imitation, not communication. — [ACL Anthology](https://aclanthology.org/2024.cl-4.5.pdf); [MIT Press](https://direct.mit.edu/coli/article/50/4/1345/123788/Decode-Move-and-Speak-Self-supervised-Learning-of)
- Lavechin & Hueber (EMNLP 2025): a self-supervised imitation model for acoustic-to-articulatory mapping driving an articulatory synthesizer. Which synthesizer was not confirmed. — [ACL PDF](https://aclanthology.org/anthology-files/pdf/emnlp/2025.emnlp-main.1217.pdf)
- "From Grunts to Lexicons" (arXiv 2505.12872, 2025): emergent language from cooperative foraging with discrete symbols, not vocal. Listed only to mark the boundary. — [arXiv](https://arxiv.org/pdf/2505.12872)

### Inferences
- Eloff et al. show that a noisy acoustic channel favors redundancy and compositional-like reuse, but on top of given phones. That fits the Nowak/Z&dB noise argument. For the project, noise in the ear or channel is a candidate pressure not yet tried.
- The project appears to be in a largely unoccupied niche: multi-agent, a physical articulatory synthesizer, and no built-in units.

### Gaps
- Eloff et al.'s TTS engine, noise model and numbers were not retrieved.
- I found no paper on "emergent communication through a vocal tract" with deep RL and emergent units. Absence is not proof; searches were limited.

## Q5. Articulatory synthesizers in imitation and emergence (VTL, Maeda, Pink Trombone, DIVA, Elija, Oudeyer, de Boer, and others)

### Takeaway
The classic population-level emergence work used articulatory or simplified vocal models with imitation games: de Boer's vowel systems (2000/thesis) and Oudeyer (2005). In Oudeyer's model, shared discrete and combinatorial codes self-organize from coupled perception-production maps in babbling agents, with no explicit communicative or distinctiveness pressure. Infant vocal-learning models (Elija; VocalTractLab-based Evoc-Learn; RL with VTL) focus on one learner and a caregiver. Pink Trombone appears in research mainly for inversion, parameter estimation and vocal sketching, not language emergence. I found no prior emergent-language study built on Pink Trombone.

### Cited Findings
- Oudeyer (2005), "The Self-Organization of Speech Sounds," *Journal of Theoretical Biology*: a basic neural setup for holistic vocal imitation yields shared combinatorial systems of vocalizations that "emerge spontaneously in a society of babbling individuals." Vocalizations come from randomly activating neurons on a spatial map. After several hundred time steps, the map's preferred vectors cluster into a discrete speech code shared across the population. — [arXiv cs/0502086](https://arxiv.org/pdf/cs/0502086); [JTB PDF](http://www.pyoudeyer.com/oudeyerJTB05.pdf)
- Oudeyer (2005), "The self-organization of combinatoriality and phonotactics in vocalization systems," *Connection Science*: a society of agents self-organizes a shared vocalization system that is "discrete, combinatorial and has a form of primitive phonotactics," starting from holistic inarticulate vocalizations. — [T&F](https://www.tandfonline.com/doi/full/10.1080/09540090500217145); [Cogprints](https://web-archive.southampton.ac.uk/cogprints.org/5148/)
- Oudeyer's book *Self-Organization in the Evolution of Speech* gives the full account. — [pyoudeyer.com](http://www.pyoudeyer.com/self-organization-in-the-evolution-of-speech/)
- de Boer's thesis: vowel-system emergence using an articulatory model and an imitation game. — [de Boer thesis PDF](https://www.ai.rug.nl/~bart/deBoerThesis.pdf)
- Howard & Messum, Elija:
  - An articulatory-synthesizer infant model that explores its vocal apparatus by babbling, then uses caregivers' natural responses (reformulations) to learn equivalences between its vocal actions and the caregiver's speech. — [Howard & Messum 2011, *Motor Control* 15:85-117](http://www.ianhoward.de/publications/HowMes_MC_2011.pdf)
  - Elija learned first words in three languages. — [ResearchGate](https://www.researchgate.net/publication/267273049_Learning_to_Pronounce_First_Words_in_Three_Languages_An_Investigation_of_Caregiver_and_Infant_Behavior_Using_a_Computational_Model_of_an_Infant)
  - Messum & Howard argue that the correspondence problem is solved by mirrored vocal interaction (caregiver imitates infant) rather than by infant imitation. — [ResearchGate](https://www.researchgate.net/publication/282663155_Creating_the_cognitive_form_of_phonological_units_The_speech_sound_correspondence_problem_in_infancy_could_be_solved_by_mirrored_vocal_interactions_rather_than_by_imitation)
- Related virtual-infant model (*Speech Communication* 2013): "Feedback and imitation by a caregiver guides a virtual infant to learn native phonemes and the skill of speech inversion." LeVI learns phonemes when a caregiver rewards its babbling. Authors not confirmed on the page; possibly Rasilo, Räsänen & Laine **[unverified]**. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0167639313000551)
- VocalTractLab (Birkholz): a 3-D articulatory synthesizer built from MRI data, with a Python wrapper on PyPI. — [VTL site](https://www.vocaltractlab.de/); [PyPI](https://pypi.org/project/VocalTractLab/)
  - Evoc-Learn (Xu et al., Interspeech 2022) simulates early vocal learning with VTL. — [PDF](https://www.vocaltractlab.de/publications/xu-2022-interspeech.pdf)
  - Krug et al. (IEEE 2023), "Artificial vocal learning guided by phoneme recognition and visual information," uses intelligibility as the success measure. — [PDF](http://www.homepages.ucl.ac.uk/~uclyyix/yispapers/Krug_etA_IEEE2023_accepted.pdf)
  - Shitov et al. (2023, *Sensors*): deep RL vowel-to-vowel imitation with VTL; the method is claimed to work with any synthesizer. — [PMC10147087](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10147087/)
  - "Exploration strategies for articulatory synthesis of complex syllable onsets." — [arXiv 2204.09381](https://arxiv.org/pdf/2204.09381)
- Pink Trombone in research:
  - Cámara, Blanco & Reiss, "Pink Trombone: parameter optimization for a physical model of the vocal system": a genetic optimizer fits PT parameters to human recordings using mel-spectrograms; listening tests show convincing mimicry. — [project page](https://mateocamara.github.io/pink-trombone/)
  - Cámara, Marcos & Blanco (AES 2024): projects latent audio representations onto PT parameters. — [arXiv 2406.14379](https://arxiv.org/abs/2406.14379)
  - Xu & Reiss (2025), "PinkVocalTransformer": seq2seq inversion to 44-D PT tract-diameter sequences; mentions a two-head VAE that predicts 6 PT control parameters. — [PDF](https://joshreiss.github.io/documents/2025/Yu2025PinkVocalTransformer.pdf)
  - MIT CSAIL "Sketching With Your Voice" (2024) uses a controllable vocal-tract model similar to PT (citing Thapen 2017) to generate human-like vocal imitations of sounds. — [arXiv 2409.13507](https://arxiv.org/html/2409.13507v1)
  - Saha & Fels (2020) learn forward and inverse maps for a 2-DOF articulatory synthesizer; whether it is PT was not confirmed. — [arXiv 2005.09463](https://pdf.arxiv.org/pdf/2005.09463)
- A 2016 infant speech perception/learning model (arXiv 1610.06214) lists approaches in which an articulation model is learned to imitate caregiver utterances. — [arXiv](https://arxiv.org/pdf/1610.06214)

### Inferences
- Oudeyer's result is the strongest precedent for the project's question. Shared, discrete, reused units arise without any functional pressure. However, his agents' production distribution is plastic: hearing a sound shifts the same map from which they babble. That positive feedback between perception and production makes the sound space collapse into clusters, and reuse follows because every target in every vocalization is drawn from the same collapsing map. The project's fixed set of 1,000 random babbled words, used only as a lookup table, has no such loop. The production-only entrenchment habit (E13) supplies half of it (production to production), not the perception-to-production coupling. That would explain why reuse stayed private and small, with no agreement gain.
- The infant-learning models (Elija, LeVI) get phonological units from a caregiver who already has them. That is not emergence, but it shows that mirrored imitation (the listener reflecting the speaker's sounds back) is a candidate mechanism for aligning units across agents.
- Pink Trombone is a legitimate research synthesizer (inversion and optimization papers exist). It has not been used for language emergence as far as these searches show, so the project would be novel there.

### Gaps
- Oudeyer's exact parameters (neurons, targets per vocalization, number of clusters, ablations removing the coupling) were not read; the PDF was unreadable here. From memory [unverified]: removing the perception-production coupling, or making perception non-adaptive, abolishes clustering; vocalizations are sequences of a few targets, and combinatoriality follows from shared target clusters.
- Not searched successfully: DIVA (Guenther), the Maeda model in emergence work, Philippsen (goal babbling with a VTL-based model, around 2014-2021), Rasilo & Räsänen 2017, Prom-on (target approximation, TA model / PENTAtrainer), Murakami, Anikin (soundgen), and Moulin-Frier et al. COSMO and deictic-origin emergence (around 2015). All are known to exist from memory [unverified details] but are not cited here with sources.

## Q6. Is reuse expected to arise from a production repertoire learned by lookup, or does it need specific pressures?

### Takeaway
The literature consistently says reuse needs a mechanism that couples a repertoire's units to one another. Four routes appear:
- (a) explicit distinctiveness optimization under noise (Zuidema & de Boer; Nowak & Krakauer)
- (b) a learning bottleneck with regularizing, self-biased reproduction across generations (Verhoef)
- (c) perception-production coupling that collapses the space into shared clusters (Oudeyer; de Boer)
- (d) a noisy channel favoring redundancy over given units (Eloff)

Imitation by nearest-neighbor lookup into a fixed random babble set has none of these. So a null result (reuse at chance) is the expected outcome, not an anomaly.

### Cited Findings
- Distinctiveness under noise yields combinatorial structure as the noise-robust or evolutionarily stable solution. — [Zuidema & de Boer 2009](https://www.researchgate.net/publication/228575769_The_evolution_of_combinatorial_phonology)
- Error limits are overcome by combining a few distinguishable sounds. — [Nowak & Krakauer 1999](https://www.pnas.org/doi/abs/10.1073/pnas.96.14.8028)
- Cultural transmission through learners with memory limits (plus a no-duplicates rule) yields structure with only 12 signals. Recall error falls with it. — [Verhoef 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3638972)
- Babbling agents with holistic imitation through coupled neural maps self-organize shared combinatorial codes. — [Oudeyer 2005](https://arxiv.org/pdf/cs/0502086); [Oudeyer 2005 Connection Science](https://www.tandfonline.com/doi/full/10.1080/09540090500217145)
- Experiments found no strong link between crowding and combinatoriality. — [Little et al. 2017](https://uwe-repository.worktribe.com/output/879233/signal-dimensionality-and-the-emergence-of-combinatorial-structure)
- In a noisy acoustic channel, speakers learn redundancy and more compositional protocols. — [Eloff et al. 2021/2023](https://arxiv.org/abs/2111.02827v2)

### Inferences
- Established: distinctiveness/noise pressures and perception-production coupling can each produce combinatorial phonology in simulation. Humans produce it culturally in meaningless continuous signals.
- Contested: whether crowding or vocabulary size is the trigger (weak experimental support), and whether emergent structure is productive or merely superficial.
- Open: whether these mechanisms work with a realistic physical vocal tract and a DTW ear, rather than abstract 2-D spaces. The project can test this.
- Candidate interventions suggested by the literature, each loggable and controllable (consistent with the project's allowed-learner-abilities policy):
  1. Make the babble or production distribution plastic toward heard sounds, i.e. perception-to-production coupling as in Oudeyer. This is the most direct test.
  2. Add channel or ear noise, and/or a repertoire-level distinctiveness step that pushes confusable words apart (Z&dB).
  3. Iterated learning with a memory bottleneck, where a learner re-generates words from its own existing parts (Verhoef's overgeneralization by recombination).
  4. Restrict effective signal-space resolution, or increase vocabulary (Nowak/crowding; expect a weaker effect).
- The built-in 8-category result works as a positive control. It matches the Nowak/Z&dB prediction that discrete units improve copying fidelity.

### Gaps
- No source directly tests nearest-neighbor imitation from a fixed random repertoire as a null model. The inference that it should give chance-level reuse is mine, though consistent with the above.
- Whether DTW-based whole-word perception (vs segment-wise) blocks unit formation is not addressed in the literature found.
