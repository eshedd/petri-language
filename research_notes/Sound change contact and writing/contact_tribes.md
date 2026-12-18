# Language contact, borrowing and creole formation in simulations, emergent communication and lab experiments (for the "Tribes" milestone)

Verification legend: **[checked]** = the source page, abstract or full text was retrieved this session. **[snippet]** = seen only in a search-result summary, not opened. **[memory]** = from prior knowledge, not re-checked this session; verify before citing. Searched 2026-12-17.

## Q1. Naming-game and agent-based models of contact between populations (Baronchelli, Steels, Castelló/San Miguel, Abrams-Strogatz, Kirby/Smith, Lou-Magnuson & Onnis)

### Takeaway
Physics-style naming games say what "taking the walls down" does to word inventories. With weak links between communities, groups keep separate conventions in metastable states, which become true multi-language phases below a critical inter-community link density. Once links are dense, the naming game reaches a single convention: one community's word wins and no compromise word appears, because the model has no way to make one. Language-competition models (Abrams-Strogatz and bilingual extensions) cover whole-language survival, not word or sound mixing. None of this work involves form-level blending or sound.

### Cited Findings
- **Naming game on community-structured social networks:** strong community structure can stop global agreement, so clusters of coexisting conventions persist. Lu, Korniss & Szymanski, J. Econ. Interact. Coord. 4:221-235 (2009) — [arXiv 1008.1096](https://ar5iv.arxiv.org/html/1008.1096) [snippet]
- **Metastable multi-language states:** on community networks the path to consensus passes through metastable multi-language states. These become genuine multi-language phases in the thermodynamic limit when the fraction of inter-community links falls below a critical threshold. The paper also gives how the thresholds scale with the number and size of communities. Palombi & Toti — [arXiv 1610.08672](https://arxiv.org/html/1610.08672) [snippet]
- **Plateaus:** in language games on complex networks, the number of distinct words during a plateau equals the number of communities, because thin inter-community links do not let words cross. — [Dall'Asta, Baronchelli et al., arXiv physics/0607054](https://arxiv.org/pdf/physics/0607054) [snippet]
- **Committed minorities and coexistence:** a Baronchelli tutorial (2016) reviews the naming game on fully connected graphs, lattices, small worlds and other structures. It covers committed minorities steering which convention wins, and rule changes that let several conventions coexist indefinitely. — [Baronchelli, openaccess.city.ac.uk](https://openaccess.city.ac.uk/id/eprint/16245/1/Baronchelli_2.pdf) [snippet]
- **Convergence scaling [memory]:** on the fully connected minimal naming game, convergence time scales as about N^1.5 and peak memory per agent as about N^0.5. Baronchelli, Felici, Loreto, Caglioti & Steels, J. Stat. Mech. (2006) P06014.
- **Abrams & Strogatz (2003), "Modelling the dynamics of language death", Nature 424:900:** two competing monolingual groups. Speakers switch toward the language with higher "status" s (s values roughly 0.26-0.46 in their fits) and more speakers. The model was fitted to Welsh, Scottish Gaelic and Quechua and predicts that one language dies; stable coexistence is impossible. — [PDF](https://dmabrams.esam.northwestern.edu/pubs/Abrams%20and%20Strogatz%20-%20Modelling%20the%20dynamics%20of%20language%20death%20-%20Nature%202003.pdf); [Cornell news](https://news.cornell.edu/node/280886) [snippet]. The often-quoted volatility exponent a ≈ 1.31 is **[memory]**; it was not confirmed in this session.
- **Agent-based Abrams-Strogatz with a bilingual state:** Stauffer, Castelló, Eguíluz & San Miguel, Physica A 374:835 (2007) built the microscopic version. Vazquez, Castelló & San Miguel (2010) added a bilingual intermediate state and studied order-disorder transitions and network topology. — [arXiv 1002.1251](https://arxiv.org/pdf/1002.1251); review [arXiv 1206.2960](https://arxiv.org/pdf/1206.2960) [snippet]. Carro, Toral & San Miguel, New J. Phys. (2016) coupled node and link dynamics. — [arXiv 1609.00078](https://arxiv.org/pdf/1609.00078) [snippet]
- **Castelló, Eguíluz & San Miguel (2006), New J. Phys. [memory]:** "Ordering dynamics with two non-excluding options: bilingualism in language competition". A bilingual state speeds up extinction of one language on small-world networks, but community structure can sustain metastable coexistence.
- **Bilingual extension fitted to Spanish/Galician:** Mira & Paredes (2005) showed that coexistence becomes possible when the two languages are similar enough. — [arXiv physics/0501097](https://arxiv.org/pdf/physics/0501097) [snippet; the similarity result is from memory]
- **Steels:** Talking Heads (around 1999-2002) kept a shared lexicon despite a continuous influx of new agents. Steels (1998) treats contact between populations as a source of variation, but no dedicated robot-population contact experiment was found. — [Steels 2002, langev](https://langev.com/pdf../../pdf/steels02crucialFactors.pdf); [Vogt & Coumans 2003, JASSS](https://jasss.soc.surrey.ac.uk/6/1/4.html) [snippet]
- **Lou-Magnuson & Onnis [memory]:** "Social network limits language complexity", Cognitive Science (2018). In iterated learning on networks, more clustered networks kept more complex (less regular) languages. Not re-checked.

### Inferences
- In a standard naming game, "taking the walls down" gives one predicted answer: words are replaced, not merged. The winner depends on group size, connectivity and committed minorities. Showing that the larger tribe's words win, or that tribes coexist under sparse links, would be **verification**.
- A **novel** element would be a mechanism that can yield a third form, such as a phonetic blend or a sound-adapted variant. Symbolic naming games cannot do this by construction.

### Gaps
- I did not locate a canonical paper titled "naming game: two populations merge after isolation" with numbers for word survival by group-size ratio. Palombi & Toti is the closest.
- I found no primary Kirby or Smith simulation framed as contact, beyond the human experiments in Q4.

## Q2. Emergent communication (neural agents) and contact

### Takeaway
Graesser, Cho & Kiela (EMNLP 2019) is the anchor result. When separately trained neural communities meet, the majority protocol takes over if sizes are unbalanced. Balanced contact gives a mixed, lower-entropy "creole". Chains of communities give dialect continua. Kim & Oh (NeurIPS 2021) and later population papers confirm dialects under local connectivity. All of this work uses discrete symbols (8-bit messages or token strings), never sound.

### Cited Findings
- **Graesser, Cho & Kiela, "Emergent Linguistic Phenomena in Multi-Agent Communication Games", EMNLP-IJCNLP 2019, pp. 3700-3710.** — [ACL Anthology](https://aclanthology.org/D19-1384/); [ar5iv full text](https://ar5iv.labs.arxiv.org/html/1901.08706) [checked]
  - Setup: communities, typically 10 agents each and fully connected, are trained in isolation and then linked with inter-group connectivity p_inter. Agents play a partial-view image referential game (choosing among 10 captions) with 8-bit binary messages over multiple rounds.
  - Agents that never interacted directly reached 65.6% success at a 2:1 interaction ratio and 52.4% at 1:2. Varying p_inter gave 42.1%, 51.1%, 65.55%, 66.65% and 66.3% for p_inter = 0.1, 0.15, 0.2, 0.5 and 0.75, so gains saturate around 0.2. "Bridge" agents learned the shared protocol first.
  - **Majority vs creole:** with unbalanced populations the result converges to the majority's original protocol, and the minority's old protocol scores near chance against it. Near-balanced populations produce a mix that keeps above-chance accuracy with both originals, which the authors call "creole-like".
  - **Simplification:** message-distribution entropy falls on contact. It falls further for balanced pairs (10-10, 10-9) than for imbalanced ones (10-4, 10-3).
  - **Continuum:** five communities in a chain. Neighbours understand each other nearly as well as within a community, while the two ends are near chance (about 10%). Dense all-to-all links remove the continuum.
  - Limitations the authors state: a very simple task, and community-size effects might need many more agents.
- **Kim & Oh, "Emergent Communication under Varying Sizes and Connectivities", NeurIPS 2021:** at hundreds of agents, groups speak mutually dissimilar languages yet keep their success rates. Dialects emerge when connectivity is local only. Optimized communication graphs develop hubs and scale-free structure. The authors link their dialects to Graesser's continuum. — [NeurIPS proceedings](https://proceedings.neurips.cc/paper/2021/hash/92dfa194391a59dc65b88b704599dbd6-Abstract.html) [snippet]
- **Tieleman, Lazaridou, Mourad et al., "Shaping representations through communication: community size effect in artificial learning systems", arXiv 1912.06208 (NeurIPS 2019 workshop):** community autoencoders (random encoder-decoder pairing) were tested at sizes 1, 2, 4 and 8. Larger communities produce less idiosyncratic representations that align better with human feature norms. Follow-ups describe the gain as small but consistent, and others find population size alone does not reliably help. — [arXiv](https://arxiv.org/pdf/1912.06208); [Rita et al. 2022, arXiv 2204.12982](https://arxiv.org/pdf/2204.12982) [snippet]
- **Rita et al. 2022, "On the role of population heterogeneity in emergent communication" (ICLR 2022):** population size tends to synchronise agents on a language whose properties are close to the best single pair. Heterogeneity in learning speed matters more than size. — [arXiv 2204.12982](https://ar5iv.labs.arxiv.org/html/2204.12982) [snippet; the heterogeneity point is from memory]
- **Kosela, "Emergent Communication in Merging Artificial Agent Populations", ICCS 2025:** two separately pre-trained populations were merged. Communication success was significantly higher than when all agents trained together from the start, and the advantage persisted. — [ICCS PDF](https://www.iccs-meeting.org/archive/iccs2025/papers/159080249.pdf) [snippet; the PDF could not be text-extracted, so the model type and numbers are unverified]
- **"Revisiting Populations in Multi-Agent Communication" (ICLR 2023):** scaling to populations has not yielded clear benefits. Partially connected populations improve zero-shot communication with new agents. — [ICLR 2023 poster](https://iclr.cc/virtual/2023/poster/11098) [snippet]
- **NeLLCom-X (2024):** a neural-agent framework for language learning plus group communication, usable for contact-style setups. — [arXiv 2407.13999](https://arxiv.org/html/2407.13999) [snippet]
- **Bullard et al. and Mu & Goodman [memory]:** Bullard et al. (2020-2021) studied zero-shot coordination ("quasi-equivalence discovery") between independently trained emergent-communication agents. Mu & Goodman (NeurIPS 2021), "Emergent communication of generalizations", is not about contact. Neither was re-checked.

### Inferences
- "Majority wins / balanced gives a simpler mixed code / chain gives a continuum" is now an established claim for symbolic neural agents. Reproducing it with any agents would be **verification** (a replication with a new substrate).
- Graesser's "creole" means a mixed code with lower entropy. It is not a creole in the linguist's sense, with restructured grammar and a new generation of native learners. No generational transmission was involved.

### Gaps
- I found no emergent-communication contact study using continuous or acoustic channels.
- The Kosela ICCS 2025 details remain unverified.

## Q3. Loanword adaptation, borrowing hierarchies, pidgin and creole simulations

### Takeaway
Simulations of loanword nativization exist but are few. They model adaptation into a fixed, real phonology (for example English into Japanese), not between two emergent inventories. Creole simulations are mostly population-dynamics equations (Nakamura, Hashimoto & Tojo) or grammar-level iterated learning. L2-driven simplification has agent-based models (Dekker & de Boer) with mixed results. I found no simulation of a borrowing hierarchy, such as nouns being borrowed before verbs or content words before function words.

### Cited Findings
- **Agent-based model of Japanese loanword nativization:** coronal obstruents before /i/ in English loans. A connectionist adaptation model for the initial borrower is combined with agent-based transmission over a speaker network. Transmission nonlinearly amplifies nativization effects over time. — [UPenn Working Papers in Linguistics vol. 14(1)](https://repository.upenn.edu/pwpl/vol14/iss1/5/); [dissertation PDF](https://typeset.io/pdf/adaptation-and-transmission-in-japanese-loanword-phonology-2nv8xuj0hp.pdf) [snippet]
- **Multi-agent accent learning of loanwords:** a 2002 JAIST master's thesis. — [JAIST](https://dspace.jaist.ac.jp/dspace/bitstream/10119/1526/5/1562abstract.pdf) [snippet]
- **Nakamura, Hashimoto & Tojo, "Exposure Dependent Creolization in Language Dynamics Equation" (LNCS 2005-2007):**
  - A child's exposure ratio α to other-language speakers is the key parameter; the higher the exposure, the easier creolization becomes.
  - Creoles emerge when the source languages are dissimilar.
  - Contact during acquisition lowers learning accuracy and prevents a dominant language from emerging.
  - Spatial extension (LATA 2009): early local colonies tend to induce full creolization.
  - Later iterated learning on social networks (Nakamura, Matoba & Tojo 2015): exposure hindered local common languages and made grammars non-compositional.
  - — [Springer](https://link.springer.com/chapter/10.1007/978-3-642-00982-2_52); [handout](https://www.r.minpaku.ac.jp/ritsuko/english/symposium/pdf/symposium_0903/Nakamura_handout.pdf); [JAIST](https://dspace.jaist.ac.jp/dspace/handle/10119/7878) [snippet]
- **Dekker, Klamer & de Boer (Alorese):** an agent-based model with L1 and L2 agents across generations. The 2019 abstract says phonotactic mechanisms (L2 avoidance of consonant clusters) play a role in contact-induced morphological simplification. A JCoLE 2022 paper found the standard model showed no substantive loss of complexity as the L2 proportion rose. Only a variant with L1 generalization declined. — [Leiden](https://scholarlypublications.universiteitleiden.nl/handle/1887/4245780); [JCoLE 2022](https://evolang.org/jcole2022/proceedings/papers/JCoLE2022_paper_189.pdf); [slides](https://sites.utu.fi/affixes/wp-content/uploads/sites/1247/2023/09/Dekker-Gipper-Klamer-de-Boer.pdf) [snippet]
- **Kauhanen (2022):** a mathematical model in which features hard for L2 learners disappear once L2 speakers are numerous enough. — cited in [JCoLE 2022](https://evolang.org/jcole2022/proceedings/papers/JCoLE2022_paper_189.pdf) [snippet]
- **Kulanthaivelu & Sproat (arXiv 2606.12748, June 2026), "Agent-based models for the evolution of morphological alternation patterns":** a multi-agent model with realistic word forms and phonological rules, lexicons of hundreds to thousands of entries, and populations of tens to hundreds. Scale-free networks and random Bernoulli adoption gave the most plausible morphologies, judged by an LLM "AI Historical Linguist". It is not a contact model, but it is a recent example of form-level, phonologically realistic agent-based models. — [arXiv](https://arxiv.org/abs/2606.12748) [checked abstract]
- **Satterfield and Briscoe [memory]:** Satterfield (around 2001-2008) built agent-based simulations of Sranan or Caribbean creole genesis (for example, the "Bigtown" model). Briscoe (2000-2002) studied creolization through parameter-setting learners in an "Evolutionary Linguistics" framework. Neither was re-checked.

### Inferences
- Loanword adaptation between two emergent sound systems, where each tribe's inventory was invented and the borrower maps a foreign form onto its own categories through perception, is not represented in what I found. Real-language adaptation models assume a fixed target phonology.

### Gaps
- I found no simulation of a borrowing hierarchy (Haugen, Thomason & Kaufman style).
- The full texts of the Satterfield and Briscoe work were not retrieved.

## Q4. Human experiments on dialect or language contact with artificial languages

### Takeaway
Lab work shows two things. Social meaning and frequency of interaction drive variant adoption and divergence (Roberts; Sneller & Roberts 2018). Adult learning simplifies at the individual level, but mixing input from several speakers cancels that out at the population level (Atkinson, Smith & Kirby 2018; note it is 2018, not 2015). Larger groups make more systematic languages (Raviv et al.).

### Cited Findings
- **Roberts (2010), "An experimental study of social selection and frequency of interaction in linguistic diversity", Interaction Studies 11(1):138-159:** participants played an economic game in an "alien language" over instant messaging. Frequency of interaction and pressure to mark identity each drove rapid divergence, but neither was sufficient alone. — [Benjamins](https://benjamins.com/online/ebop/publications/53973) [snippet]
- **Sneller & Roberts (2018), "Why some behaviors spread while others don't: A laboratory simulation of dialect contact", Cognition (doi 10.1016/j.cognition.2017.10.014):** two "alien species" dialects in contact. Adoption of a dialect feature depended on its social meaning, not just exposure. Variants tied to alienable traits spread more than those tied to inalienable ones (the CogSci companion paper). — [escholarship](https://escholarship.org/content/qt0vd0g5wd/qt0vd0g5wd.pdf?t=sgid4e); [Bohrium summary](https://www.bohrium.com/paper-details/why-some-behaviors-spread-while-others-don-t-a-laboratory-simulation-of-dialect-contact/813088789042823171-7415) [snippet]. Search summaries disagreed on which group's features spread. One said even Wiwo participants adopted the "tougher" Burls' dialect; another said the reverse. Treat the direction as unverified.
- **Atkinson, Smith & Kirby (2018), "Adult Learning and Language Simplification", Cognitive Science 42(8):** three experiments.
  - Individual adults simplified a morphologically complex miniature language.
  - Mixing input from multiple speakers cancelled the individual simplification at the population level.
  - Interaction between speakers of differing competence was examined; accommodation by more competent speakers toward non-natives was proposed as a likely linking mechanism.
  - — [PMC6492256](https://pmc.ncbi.nlm.nih.gov/articles/PMC6492256); [Edinburgh](https://www.research.ed.ac.uk/en/publications/adult-learning-and-language-simplification/) [snippet]
- **Raviv, Meyer & Lev-Ari (2019), Proc. R. Soc. B, "Larger communities create more systematic languages":** larger interacting groups develop more systematic languages, and do so faster. — [PMC6661353](https://pmc.ncbi.nlm.nih.gov/articles/PMC6661353) [snippet]
- **Phonetic convergence across dialects:** listeners' expectations about a speaker's dialect modulate imitation. — Wade, Embick & Tamminga (2023), [Penn Today](https://penntoday.upenn.edu/news/Penn-linguistics-people-imitate-accent-features-they-expect-to-hear) [snippet]

### Inferences
- Atkinson et al. predict that contact does not automatically simplify. Simplification needs many partially competent learners plus accommodation. A sim could test that directly, by varying how many "L2" agents learn late with frozen categories.

### Gaps
- I found no lab experiment on contact between two groups who each invented their own spoken (vocal or non-linguistic sound) system. Verhoef's slide-whistle studies are the nearest paradigm **[memory]**, but they did not address contact.

## Q5. Contact in sound-based emergent systems (vowel systems, articulatory synthesizers)

### Takeaway
De Boer's vowel imitation games (with an articulatory synthesizer and perception) show that vowel systems survive population turnover and age structure. Oudeyer showed shared, categorical sound systems self-organise from coupled perception and production. I found no study that grows two sound inventories in isolation and then merges the populations. That gap is the clearest opening.

### Cited Findings
- **De Boer (thesis 1999 / book 2001, "The Origins of Vowel Systems"):** agents have an articulatory vowel synthesizer, a perception model and a vowel memory. They play imitation games, and the emerging vowel systems resemble human typology. A stable system is kept even with population replacement. — [thesis PDF](https://www.ai.rug.nl/~bart/deBoerThesis.pdf); [Language review](https://doi.org/10.1353/lan.2004.0182); [IJCAI 1999](https://ijcai.org/proceedings/1999/53) [snippet]
- **De Boer & Verhoef:** age structure (children learning faster) preserves vowel systems better, and preservation is better when speakers of all ages are involved in contact than with adult-to-adult contact only. Here "contact" means intergenerational, not between tribes. — [snippet via search summary](https://www.ai.rug.nl/~bart/deBoerThesis.pdf) [snippet; exact citation not retrieved]
- **Open implementations:** de Boer vowel model code is at [github.com/mlml/deboerVowels](https://github.com/mlml/deboerVowels), and the VoSS ABM sandbox at [github Language-Science-Models-Lab/voss](https://www.github.com/Language-Science-Models-Lab/voss) [snippet].
- **Oudeyer (2005, J. Theor. Biol.; 2006 book "Self-Organization in the Evolution of Speech") [memory]:** neural maps coupling perception and production yield shared discrete sound categories with no explicit communicative pressure. Inventory statistics resemble human vowel typology. The project's E15 experiments are already testing this.

### Inferences
- **Novel:** contact between two independently evolved sound inventories produced by an articulatory synthesizer, measuring whether the merged population's inventory is a union, one side's, an intermediate set, or reduced. This includes word-level borrowing, where foreign words are re-articulated through the borrower's categories (sound substitution), and tracking whether loanwords nativize or import new categories. I found no prior example.
- **Verification (worth doing as calibration first):**
  1. Majority-wins vs balanced-mix by size ratio (Graesser 2019).
  2. Dialect continuum in a chain of tribes (Graesser 2019; Kim & Oh 2021).
  3. Persistence of separate conventions below a critical inter-group link density (Palombi & Toti; Lu et al. 2009).
  4. Bridge agents adapt first (Graesser 2019).
- **Contested or open questions a sim could inform:**
  1. Does contact simplify? Entropy fell in Graesser, but Atkinson et al. found mixed input cancels simplification, and Dekker's model mostly showed no simplification.
  2. Does contact with "L2" learners (fixed adult categories) drive inventory reduction more than contact among flexible learners? This parallels Kauhanen and Dekker.
  3. Do borrowed words carry foreign sounds into the inventory or get adapted, and does that depend on frequency or prestige?
- **Practical caveat for the project:** recent project notes (E15b) say that hearing-shapes-speaking merged sounds to about one category. A contact experiment needs a stable within-tribe inventory first, or "merging" will be confounded with the existing collapse.

### Gaps
- Searches for Oudeyer, de Boer or articulatory-synthesizer work with two populations merging found nothing. This is probably a genuine gap, but absence of evidence comes from 2-3 searches, not an exhaustive review.
- I did not check EVOLANG proceedings exhaustively for vowel-system contact abstracts.
