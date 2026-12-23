_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# When dictionary matches mislead

Audited controls for anagram-substitution decipherment: source dependence, word order and preserved final forms

Internal methods draft v0.2 - 27 September 2026. Not submitted, peer reviewed or published. Human authorship has not been assigned. This new version preserves v0.1 and extends the evidence through E095; it is an adaptive research record, not a confirmatory decipherment study.

## Abstract

Dictionary matches are weak evidence for an unknown-script reading when letter substitutions, internal word order and vocabulary can vary. We document separate failures of search, scoring, vocabulary coverage and interpretation in controlled anagram-substitution experiments. Earlier tests recovered several constructed keys after changing the objective, yet tied-key singleton answers still included wrong words. Subsequent supplied-language, known-key controls show that source-matched vocabulary and fitting breadth can dominate contextual decoding gains. Conditional order scores often distinguish natural order from within-segment shuffles, including length-preserving shuffles; an exact all-unknown counterexample and per-reference model selection expose limits of absolute scores and selected ranks. A separate training-only Voynich analysis gives exact, representation-dependent constraints on a mechanism that preserves distinct Hebrew final forms before within-word anagramming. None of these results supplies a sound mapping, language identification or translation. The contribution sought is a reproducible collection of controls and failure certificates; novelty and publication readiness remain unresolved.

## Plain-language explanation

The question is whether a computer that produces plausible words is actually reading anything. We first hide known text using a simplified cipher, then check its guesses against the original. A dictionary can suggest a real word that is still the wrong answer. If the original word is absent from the dictionary, even a single confident-looking choice can be wrong.

The newer tests use Latin natural history and an English herbal. Giving the program vocabulary from the same kind of source helps a great deal. Spreading the training sample across more Latin books helps further. But an English model trained on many entry openings can become worse at reading entry endings. A good result therefore depends partly on what the model has been shown.

We also ask whether the original word order scores better than shuffled versions. It often does, even when the shuffling preserves word lengths. This shows sensitivity to a kind of local order; it does not show that the program understands a sentence. We found that a score without these comparisons can sometimes rate a sequence of entirely unknown words above real text.

Your observation about Hebrew final letters motivated a separate, very specific test. Suppose all five special final shapes survive unchanged through a one-to-one cipher and letters are then rearranged inside each word. Under one common Voynich transcription, there is room for one frequent final symbol but very little room for a second frequent one. Two modern Hebrew samples have much more frequent second final forms. However, transcription choices and word boundaries change the constraints, and historical writing may behave differently. This narrows a proposed mechanism; it does not rule out Hebrew.

The next useful step is to test the order diagnostic after an unknown key has been selected, and to strengthen independent historical evidence. More favorable scores on already studied passages would not by themselves move us toward a translation. The manuscript remains undeciphered.

## 1. Scope and relation to prior work

The controlled cipher family maps letters by a fixed injective substitution and permits arbitrary within-word anagrams while preserving word boundaries. This is a test family, not an established model of Voynich. We distinguish recovery of a constructed key, accurate recovery of known words, a score's sensitivity to order, and evidence about the actual manuscript. Each requires its own checks.

Hauer and Kondrak [R1] combined character- and word-based models in their anagrammed-substitution approach and used language identification before decipherment. Our dictionary-hit baselines are not a reproduction of that entire pipeline. Their reported Hebrew lead is not a posterior probability that Voynich is Hebrew. Ravi and Knight [R2, R3] provide earlier probabilistic decipherment and search methods; type-based sampling there must not be equated with the type-weighted hit objective used here. Reddy and Knight [R4] review Voynich statistics and unresolved interpretation. Chu and colleagues [R5] demonstrate language-model decoding of historical dictionary codes, a different cipher family. These precedents motivate contextual evidence without licensing transfer of their results to this manuscript.

The reference-rank construction uses established permutation-test ideas. Phipson and Smyth [R6] explain why a zero count among sampled references should not be reported as a zero p-value. Hemerik and Goeman [R7] specify the role of a transformation group, invariance under the null, and inclusion of the observed configuration. Our use of conservative finite ranks follows those principles as a diagnostic; we do not assert that any broad hypothesis such as meaningless text, wrong language or incorrect translation implies the required invariance. Cawley and Talbot [R8] explain selection bias when model choice is omitted from evaluation. Our fixed-model maximum is recomputed for every reference, but this does not replay the project's historical choice of hypotheses, corpora or score designs.

The bounded E096 literature refresh added three primary papers to five preserved E080 sources. The Phipson-Smyth file is the author-hosted version corrected in February 2011; the Hemerik-Goeman file is the published article. This audit is insufficient to establish novelty or exhaust relevant prior art.

## 2. Sources, units and exposure

All raw sources retain byte checksums and separate derived views. Witnesses and tokenizations are not merged. Native Voynich calculations use the training partition only; the main validation and test partitions remain closed. Public manuscript examples encountered in literature have a separate exposure record and are not described as historically pristine.

The earlier decoder controls use related Arabic, English, Hebrew and Latin Bible exports. They are convenient known-answer material, not independent samples of their language families or of medieval manuscript practice. Fitting, model estimation and successive evaluation passages are recorded in E071-E079. Later experiments reuse some of these passages; their results remain developmental.

E083 checked two candidate historical handwriting resources. Neither was ready for a terminal-glyph control: uncertainty/normalization policy, image rights or folio mapping remained unresolved. E085-E087 instead prepared source-faithful digital controls. Latin Pliny is a pinned Perseus XML edition; the English herbal is the expanded 1850 Culpeper edition from Project Gutenberg. A short Hebrew introduction comes from one exact Sefaria export/version label. The Arabic Canon of Medicine source is preserved, but its structural hierarchy remains a gate to comparable extraction. These editions are not direct records of fifteenth-century glyph practice.

Extraction preserves element and byte provenance, notes, annotations and excluded spans. Latin reading text excludes note subtrees while retaining surrounding tails and marked additions; English page-number text is separate from paragraph reading text. No broken-word repair silently joins strings across editorial boundaries. Explicit views lowercase Latin/English and handle internal apostrophes; Latin has declared ligature expansion, English does not. Accents, j/i and u/v are not silently folded. Hebrew combining marks are removed only in its named letter view, which retains final forms.

Groups were prospectively assigned to fitting, calibration and evaluation before feature generation on the latter groups. Structural parsing had already exposed the full source layout, so this is not document-blind sampling. Latin groups are books and English groups are herbal entries within a single work per language. E088 opened evaluation-group beginnings under frozen models. E089 reused those queries for a fitting-breadth diagnostic. E090 opened the previously reserved calibration groups with models frozen, comparing beginnings, middles and endings. Those calibration groups are now consumed; E091-E093 reuse them adaptively. Unequal passage lengths and different group definitions prevent simple cross-language performance claims.

## 3. Decoder and scoring definitions

A word's candidate set contains dictionary entries with the same letter multiset after applying the proposed key. An empty set yields an unknown marker. A singleton is only unique within the supplied dictionary and key; it is not automatically the true word. Word accuracy is evaluated only on controls with known plaintext.

The occurrence-weighted dictionary objective counts matching token occurrences. A type-weighted alternative gives each distinct observed word type equal influence. Neither uses word order. E081 proves that whole-word permutations preserve the bag-score request and its key-search objective. Repeating an identical deterministic search on these collisions would add no evidence of coherence. E082 redistributed-letter controls also obtained dictionary matches, though the saved natural controls scored higher under proper denominators. Neither result supplies a general acceptance threshold.

Contextual decoding uses an explicitly frozen smoothed word bigram model and exact maximum-path decoding over candidate sets. A frequency-only baseline chooses the best unigram candidate. Later source controls reset context at paragraphs or verses, at excluded-word gaps and at a fixed segment cap. These boundaries differ from the earlier E079 verse/block setup; their results must not be pooled as one evaluation. No end-of-sequence factor is used. A sequence of unknown markers is scored, rather than dropped.

Let P_C be the product, over segments, of the best contextual path probabilities. Let P_U be the product of the highest unigram candidate probabilities. Define R = P_C/P_U and S = log(R)/N, where N is the number of slots. P_C is a maximum-path score, not a sum over all possible readings or a marginal ciphertext likelihood. Exact rational products determine comparisons; logarithms are descriptive. P_U is invariant to the registered within-segment permutations.

For each group and passage position, the reference numerator is 1 plus the number of shuffled scores at least as large as the observed score. There are 99 references, so the rank is reported out of 100, with ties conservative. A best rank of 1/100 means only that the observed score exceeded all these references. It is neither 99% translation confidence nor an estimate of the probability of Hebrew. We retain all groups, positions and model arms rather than selecting favorable examples.

When choosing among PREFIX, BALANCED and BIBLE models, the statistic is the maximum R over that fixed family. The maximum is recalculated for every reference. Choosing the observed winner and comparing it only against its own reference scores can make evidence look stronger. Language, key, transcription and research-hypothesis search outside this fixed family are not covered by that correction.

## 4. Dictionary evidence can reward the wrong answer

The earlier wrong-key certificate separates optimizer failure from objective failure. Under the occurrence objective, a selected wrong Hebrew key receives more dictionary hits than the true key on the estimation passage because repeated omitted words receive misleading replacements. The same selected key scores below the true key on both later passages; the certificate concerns the estimation objective and does not claim that its advantage generalizes. The saved decomposition records gains and losses rather than inferring success from total hits.

| Stage | True-key hits | Wrong-key hits | Wrong-key gain | Gained hits | Lost hits |
|---|---:|---:|---:|---:|---:|
| estimation | 1835 | 1878 | 43 | 77 | 34 |
| evaluation1 | 1418 | 1361 | -57 | 8 | 65 |
| evaluation2 | 1415 | 1362 | -53 | 8 | 61 |

Table 1. E073 hit decomposition. These are dictionary hits, not correct words. Stage names retain their registered meaning in the earlier pipeline.

Changing to type weighting repaired several controlled key-recovery failures, but did not eliminate uncertainty. Candidate key pools and singleton policies still produced wrong answers. Expanding the vocabulary improved coverage while admitting additional wrong alternatives. These effects motivate reporting correct, wrong and empty outputs separately.

| View | Tied keys | Primary correct / emitted | Singleton correct / emitted | Wrong singleton words |
|---|---:|---:|---:|---:|
| Arabic | 1 | 1179/1265 | 1076/1111 | 35 |
| English | 4 | 1657/1684 | 1549/1563 | 14 |
| Hebrew | 2 | 1203/1407 | 857/932 | 75 |
| Latin | 1 | 1367/1408 | 1154/1167 | 13 |

Table 2. E077 evaluation under the type-weighted objective. A singleton can be unanimously wrong when the true word is missing. The tied-key pool is a finite explored set, not a posterior distribution over all keys.

## 5. Source coverage, fitting breadth and position

E088 compared equally sized fitting samples from a matched source and from the earlier Bible material. The language and identity key were supplied; this is vocabulary/context transfer, not a cipher-breaking result. PREFIX denotes the beginning of the source-ordered fitting stream. E089 added BALANCED fitting, taking prefixes across fitting groups before returning them to source order. The query set was reused, so its comparison is exploratory.

| Control/model | Words | Truth in vocabulary | Correct / wrong / empty | Context gain |
| --- | --- | --- | --- | --- |
| LA BIBLE | 1750 | 767 | 733/76/941 | -2 |
| LA PREFIX | 1750 | 986 | 969/73/708 | 2 |
| LA BALANCED | 1750 | 1189 | 1160/67/523 | 2 |
| EN BIBLE | 1950 | 1353 | 1328/47/575 | 2 |
| EN PREFIX | 1950 | 1828 | 1820/15/115 | 23 |
| EN BALANCED | 1950 | 1839 | 1828/16/106 | 19 |

Table 3. Known-key query recovery. Correct / wrong / empty exhaust the word denominator. Context gain is contextual correct minus frequency-only correct. BALANCED shares the E088 queries but was introduced later.

Latin improves markedly with fitting breadth while retaining substantial missing vocabulary. The English matched-source models are much stronger than the Bible vocabulary on these queries. Improvements in coverage and context must be separated: source matching changes the dictionary, frequencies and transitions simultaneously. Equal fitting word counts do not imply equal vocabulary size or equivalent information.

Overlap auditing found exact phrases shared between fitting and query text, especially in the English source. Context gains partly occur in these repeated phrases; gains outside the observed overlap do not prove semantic generalization, and overlapping windows are not independent observations. The analysis measures overlap, not a causal effect of memorization.

E090 then used frozen models on a different group allocation and compared passage positions. The beginning-trained BALANCED English model does worse at later positions than PREFIX. Beginning passages are not uniformly easiest for every model. Latin and English totals have different denominators and should not be read as a language ranking.

| Control/model | Words per position | Beginning | Middle | End |
| --- | --- | --- | --- | --- |
| LA PREFIX | 1750 | 950 | 811 | 842 |
| LA BALANCED | 1750 | 1161 | 1025 | 1098 |
| LA BIBLE | 1750 | 707 | 653 | 676 |
| EN PREFIX | 1950 | 1797 | 1844 | 1801 |
| EN BALANCED | 1950 | 1816 | 1789 | 1671 |
| EN BIBLE | 1950 | 1310 | 1361 | 1289 |

Table 4. Correct words with frozen models on E090 calibration groups, now exposed. Each position uses the listed denominator; intervals within each group are disjoint. Book/entry groups are not independent works.


Figure 1. E090 saved figure, reproduced unchanged. Fitting-source allocation and query position interact. These are known-key controls, not native Voynich results.

## 6. Order evidence and an empty-answer certificate

E091 evaluates candidate-only requests, excluding truth and correctness labels from the scorer. Within each fixed segment, reference orders permute records without changing candidates or the unigram product. Many actual-order controls outrank all sampled references, including cases with negative absolute S. A zero threshold on S would therefore conflate scale effects with order evidence.

E092 gives a stronger counterexample to absolute-score interpretation. If every candidate is the unknown marker, all transition counts from that marker are absent. With smoothing mass 20, B fitting starts, J query segments and N slots, the exact ratio is R_UNK = (20/(B+20))^J. Every permutation has the same value. The resulting conservative rank is 100/100, yet the absolute unknown-only score exceeds the corresponding natural score in 301 of 648 saved comparisons. It is lower in 347 and tied in none. Empty output can look favorable on this absolute scale without containing a recovered word.

Replaying the fixed three-model selection weakens some ranks, as it must relative to freezing the observed winner. E093 asks a different question: does order evidence survive when words move only among slots of the same length within each segment? All candidate records and multiplicities remain unchanged; the local length sequence is fixed. This removes a particular length-order cue, not every possible source of nonsemantic regularity.

| Control/position | Groups | Unrestricted: best rank | Same-length: best rank |
| --- | --- | --- | --- |
| LA PREFIX | 7 | 7 | 7 |
| LA MIDDLE | 7 | 6 | 5 |
| LA TAIL | 7 | 6 | 6 |
| EN PREFIX | 65 | 65 | 65 |
| EN MIDDLE | 65 | 65 | 64 |
| EN TAIL | 65 | 63 | 61 |

Table 5. Groups whose selected observed score exceeded all 99 references. Both columns select the best of the same three models separately for each reference. Same-length references change the null group, so ranks need not weaken monotonically in a finite sample. Counts are descriptive, not independent replications or multiplicity-adjusted discoveries.

The result supports sensitivity to order beyond the preserved length sequence on many supplied-language controls. It does not demonstrate discrimination against arbitrary generated text, wrong-key candidate paths or every wrong-language model. The present diagnostic conditions on candidate sets and supplied keys. End-to-end unknown-key behavior remains a required next test.

## 7. A conditional preserved-final mechanism

Hebrew has distinct word-final letter forms, but terminal concentration alone does not identify Hebrew or an allograph pair. E084, E094 and E095 examine one exact mechanism: 22 ordinary identities and five distinct final identities; final forms assigned before internal anagramming; injective substitution; preserved unit counts and word boundaries; no errors or silent folding. A valid word contains at most one final-form occurrence in total. A symbol repeated within a word therefore cannot be a final identity, and two symbols occurring in the same word cannot both be final identities.

These conditions define an incompatibility graph and a finite enumeration of allowed sets. MISSING_ALLOWED allows some final identities to be absent, subject to the inventory capacity. OBSERVED_FIVE requires all five to occur. Neither convention is selected after inspecting the outcome. EVA and STA are declared representation choices, not competing identified alphabets.

The primary comparison uses strict, witness-matched training loci separately for IT and ZL transcriptions. EVA permits the missing-final mechanism, while observed-five feasibility differs between witnesses. STA exceeds the exact mechanism's inventory capacity. This is a representation-dependent result, not a decision that one transcription is correct.

E094 showed why a rare maximum-cardinality compatible set need not imply low total final support: a different allowed set can contain a frequent symbol. E095 sorts the member occurrence counts of every feasible set and takes coordinatewise maxima. Because members cannot co-occur or repeat in a word under this mechanism, their occurrence counts equal their supported word counts.

| View/source | Words | Ranked counts: 1 / 2 / 3 / 4 / 5 | Second / words |
| --- | --- | --- | --- |
| IT EVA | 5702 | 1037 / 52 / 9 / 3 / 0 | 0.912% |
| ZL EVA | 5647 | 1037 / 54 / 12 / 2 / 2 | 0.956% |
| Hebrew Bible | 20000 | 2812 / 893 / 859 / 330 / 120 | 4.465% |
| Hebrew introduction | 2041 | 216 / 212 / 29 / 16 / 6 | 10.387% |

Table 6. Native rows are coordinatewise upper envelopes under MISSING_ALLOWED; Hebrew rows are observed sorted profiles in two modern digital samples. The native coordinates are not jointly attainable. Percentage arithmetic is 100 times the second count divided by words. This table deliberately does not equate a modern reference profile with unknown historical plaintext.

The second-largest preserved final identity has support below one percent in these native primary views. Thus two distinct preserved final identities cannot both be common under this exact setup. Changing word-boundary handling substantially changes the aggregate caps, and historical allograph practices, errors, abbreviations, many-to-one mappings or alternative glyph segmentation lie outside the model. No universal Hebrew final-frequency floor has been established. The result constrains a mechanism, not Hebrew in general.

The juniper proposal remains a separate clue. The earlier literature review found that plant identification, the chosen word/core, reading direction and historical name attestations require independent evidence. Repeated-letter resemblance alone cannot choose a language. The final-letter and plant-name clues must not be combined as if they were independent confirmations of an accepted reading.

## 8. Verification, deviations and reproducibility

Each major study has a protocol, frozen-input hashes, outputs, scientific tests and an independent verification path. Exact paths, group products, candidate sets and final-set profiles are preserved rather than only summary scores. Independence is specific: different implementations check important computations, but some XML checks share an underlying parser, and no external team has replicated the project. A passing implementation check is not evidence that a cipher hypothesis is historically correct.

E094 had a documented process failure. Its original test fixture supplied an empty corpus to an existing builder that intentionally rejects empty input. PowerShell continued into production after the nonzero test exit. The original failed test and production artifacts were preserved. A separately registered fixture correction added the appropriate rejection check; the corrected suite and independent verification passed without changing scientific inputs, algorithms or results. Dependent commands now use explicit failure gates. The later reproduced failure log is labeled as a reproduction, not as the original console capture.

E096 itself performs no new corpus analysis. Its numerical ledger links table values to exact selectors and source hashes, with explicit percentage arithmetic. The all-unknown comparison total sums already saved group-comparison fields. The figure is copied byte-for-byte from E090. The PDF is checked against the manuscript text and rendered for visual inspection. Original manuscripts and sealed artifacts remain unchanged.

To reproduce the displayed claims, begin with results/E096/v1/numeric_evidence.json, tables.json and derived.json. Follow selectors into the sealed E073-E095 results and their protocol/verification records. Source PDFs and page-text derivatives are inventoried in data/metadata/E080_source_manifest.json and E096_source_manifest.json. Provenance is local and reviewable; an independent executable replication package and rights review are still required before public distribution.

## 9. Interpretation and next evidence

The strongest present contributions are failure certificates and controlled comparisons. Dictionary uniqueness is conditional on vocabulary. Bag-score collisions preserve optimized evidence while changing word order. Absolute contextual scores can favor entirely unknown output. Fixed-model selection must be included in the reference statistic. Preserved-final constraints depend on unit and boundary assumptions. Together these results set requirements for a credible decoder; they do not establish a decoder for Voynich.

The immediate next study should test the frozen order statistic after an unknown key is selected by an order-blind procedure. First audit which parts of the key-search pipeline are invariant to the registered permutations, including initialization, candidate generation, tie handling and sampling. If any selection component depends on order, it must be replayed inside each reference or redesigned and frozen before evaluation. Known keys are an oracle comparison, not the primary endpoint. Wrong-key and nonlinguistic controls are necessary, with failures retained and no threshold tuned on the inspected queries.

Historical work should proceed separately: acquire a legally usable, versioned sample with a documented terminal-glyph policy or a blinded botanical/label assessment with traceable medieval name attestations. Existing BiblIA/Vienna readiness gaps and Arabic structural gates remain real limitations. No external researcher contact is authorized in this project session. More native holdout access is not justified until a discriminating model and its failure controls are frozen.

Publication readiness also requires human scientific review and accountable authorship, independent replication, a more representative corpus, adequate rights/attribution packaging and a clearer account of prior art. A limited search cannot establish novelty. No manuscript, source bundle or code has been submitted or published as part of this update.

## References

[R1] Hauer, B., and Kondrak, G. (2016). Decoding Anagrammed Texts Written in an Unknown Language and Script. Transactions of the Association for Computational Linguistics 4:75-86. https://aclanthology.org/Q16-1006/

[R2] Ravi, S., and Knight, K. (2008). Attacking Decipherment Problems Optimally with Low-Order N-gram Models. EMNLP, 812-819. https://aclanthology.org/D08-1085/

[R3] Ravi, S., and Knight, K. (2011). Bayesian Inference for Zodiac and Other Homophonic Ciphers. ACL, 239-247. https://aclanthology.org/P11-1025/

[R4] Reddy, S., and Knight, K. (2011). What We Know About the Voynich Manuscript. LaTeCH, 78-86. https://aclanthology.org/W11-1511/

[R5] Chu, C., Valenti, R., and Knight, K. (2020). Solving Historical Dictionary Codes with a Neural Language Model. EMNLP, 5845-5854. https://aclanthology.org/2020.emnlp-main.471/

[R6] Phipson, B., and Smyth, G. K. (2010). Permutation P-values Should Never Be Zero: Calculating Exact P-values When Permutations Are Randomly Drawn. Statistical Applications in Genetics and Molecular Biology 9, Article 39. Author version corrected 9 February 2011. https://gksmyth.github.io/pubs/PermPValuesPreprint.pdf

[R7] Hemerik, J., and Goeman, J. (2018). Exact testing with random permutations. TEST 27:811-825. Published online 30 November 2017. https://doi.org/10.1007/s11749-017-0571-1

[R8] Cawley, G. C., and Talbot, N. L. C. (2010). On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation. Journal of Machine Learning Research 11:2079-2107. https://www.jmlr.org/papers/volume11/cawley10a/cawley10a.pdf

## Authorship and assistance

This work was conducted with AI-assisted programming, source review and drafting. Human scientific responsibility and authorship remain to be assigned. Internal verification, including exact arithmetic and source hashes, does not substitute for independent replication or expert historical and linguistic review.
