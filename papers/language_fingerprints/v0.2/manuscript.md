_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# Anagram-invariant language proximity: what a controlled Voynich-methods pilot can establish

Internal research note v0.2 | VoynichAI | 22 September 2026

Not peer reviewed or submitted. Authorship and venue are unassigned. This note reports adaptive methods development, not a decipherment or a language identification.

## Abstract

Language-proximity scores are useful clues only when their invariants, source preparation and rejection behavior are explicit. We distinguish exact globally sorted words from arbitrary within-word anagrams, summarize certified whole-token exception bounds in fixed Voynich representations, and evaluate anagram-invariant fingerprints on preserved Hebrew, Arabic, Latin and English controls. Conditional repetition and ranked-frequency proxies fail strict acceptance calibration. Unchanged published Hauer-Kondrak functions perform strongly on the replacement controls: the primary joint-pattern score ranks 29/32 and 32/32 evaluation queries correctly in two batches. Word length alone ranks 30/32 and 31/32 correctly, with 31/32 identical predictions in each batch. All tested shared-distance acceptance gates nevertheless fail. An exact decomposition shows how the published metric combines length overlap and conditional repetition overlap. These results characterize a narrow statistical method and its controls; they do not establish the manuscript's language, historical mechanism or meaning.

## Plain-language explanation

A method can guess which of four known languages a sample resembles and still be unable to recognize that its correct language is missing from the list. Our tests show both sides: some scores recognize the known samples very well, yet misleading matches can receive smaller distances than genuine ones.

Word length is another important ingredient. The original published repeated-letter score also includes length, and a length-only comparison makes almost the same choices in these controls. That is useful information about the score, not proof that any language proposal is false.

We have also ruled out one narrow sorting mechanism under our fixed transcriptions. We have not ruled out arbitrary letter rearrangements or Hebrew. No Voynich sentence has been translated here. The next useful step is to test whether a fixed, known-key decoding setup can recover actual word forms with explicit ambiguity and vocabulary coverage, rather than search for another favorable proximity score.

<!-- pagebreak -->

## 1. Separate encoding hypotheses before testing them

Reported Hebrew and juniper clues motivate distinct questions. Hauer and Kondrak's general decoder permits arbitrary rearrangement within words; sorted alphagrams are an internal representation [1]. Their fitted alphabet-order observation is a separate proposal. A pattern such as ABAB is inconsistent with exact sorting under any total order on distinct A and B, but is compatible with arbitrary anagrams. Neither statement identifies a language.

E049 tests exact sorting under a fixed bijection, unchanged word boundaries and two fixed representations: EVA codepoints and canonical STA units. It uses strict matched training passages from two correlated witnesses, ZL and IT. Within a word, a repeated symbol separated by another symbol creates an immediate contradiction. Across otherwise feasible words, required precedence relations still form cycles. Reversing a global order or bijectively renaming its symbols cannot repair those cycles [3].

E050 then bounds the minimum number of whole-token exceptions. Individually impossible tokens are mandatory exceptions. Additional occurrence-disjoint pairs of opposite precedence constraints certify a lower bound. A deterministically constructed retained acyclic set supplies an explicit upper bound; it need not be optimal. Thus the interval is a proof bracket, not a confidence interval or an estimated transcription-error rate.

| Witness / units | Tokens | Required-exception bracket | Fraction bracket |
|---|---:|---:|---:|
|ZL EVA|5647|2221 to 2577|39.33 to 45.63%|
|ZL STA|5647|2029 to 2408|35.93 to 42.64%|
|IT EVA|5702|2263 to 2586|39.69 to 45.35%|
|IT STA|5702|2035 to 2408|35.69 to 42.23%|

Table 1. Fixed-representation exception bounds from E050. Each configuration concerns the same scoped training design, not four independent manuscripts. STA units are a documented sensitivity, not a recovered historical alphabet.

These bounds reject a small-exception exact-sort account only when its budget falls below the relevant lower bound. They do not reject arbitrary anagrams, nonbijective ciphers, different segmentation, Hebrew or natural language generally. The original paper's nonzero approximate ordering distance already differs from an exact-order claim [1,3].

## 2. What the invariant fingerprints preserve

A word's multiplicity partition is the descending list of counts of its distinct letters: ABBA gives(2,2), while ABCA gives(2,1,1). It preserves repeated-symbol structure but discards order and letter names. Corpus-wide descending character frequencies additionally preserve relative symbol abundance. Both remain unchanged by any fixed bijective relabeling and arbitrary within-word permutations. Reversal and sorting controls confirm this exactly; successful proximity cannot recover word order or semantics.

<!-- pagebreak -->

## 3. Controls, preparation and adaptive scope

Four source families were acquired and pinned: the Open Scriptures Hebrew Bible base text, the Arabic Van Dyck edition distributed by eBible, the World English Bible updated edition distributed by eBible, and SacredBible's 1914 Clementine Latin edition. Source terms, bytes, checksums, repository/archive versions and extraction records are retained [4]. These are modern editorial sources containing related translations of five books, not four independent historical manuscript samples.

Strict parsers preserve original verses, notes, alternative readings, markup and source offsets. Hebrew alternate readings are not silently substituted for the base text. Annotation removal separates Hebrew glosses in English footnotes and English notes in Hebrew material. The one verse containing two source-tagged Aramaic words is excluded as a whole from Hebrew comparison sequences, with its nine word records preserved [4].

Eight acquisition views freeze orthographic choices before counts. Hebrew has final-preserved and five-final-folded views. Arabic removes named vowel marks and tatweel while retaining distinct letters. Latin has literal-ligature, expanded-ligature and artificial vowel-deleted views. English has ordinary and artificial vowel-deleted views. The artificial abjads delete only a/e/i/o/u. All zero outputs, original word surfaces and selected token IDs remain inspectable. No generic Unicode normalization or i/j/u/v merger is introduced.

GEN/EXO fit 10,000 tokens per view. LEV supplies four 500-token calibration queries, and NUM/DEU supply eight 500-token evaluation queries per view. B055 and B057 are successive nonoverlapping within-book blocks, already exposed during development. They are not independent book-level confirmation. The main Voynich 47/28/26 physical-group split remains unchanged; these studies do not open its validation or test text.

## 4. Metrics and verification

E056's PARTITION proxy averages five total-variation distances equally across exact lengths 2..6. E057 adds ranked global character-frequency total variation and a fixed equal-weight combination. Length support floors, ties, book roles and rejection rules are registered prospectively for each experiment. These are our diagnostics, not the original published metric [5].

E060 verifies the unchanged published ProbDist.pm on synthetic fixtures [2,6]. Its word-pattern distribution includes all retained lengths and uses Bhattacharyya distance. It excludes words longer than 50 characters, unlike its separate wordlength function. Leading whitespace can create an empty pattern; case/removal semantics also depend on options. These observations are preserved rather than patched. Original CLI tied scores select the first candidate, which our scientific inference treats as unresolved instead.

E061 serializes the frozen named-view words with single spaces and no leading whitespace, disables further removal and uses threshold 0. No selected word exceeds 50 characters. The original module supplies pattern and frequency outputs; an independent 50-digit reconstruction verifies all 1,008 used query/candidate pairs,12,504 length contributions and 1,152 configured query decisions [6]. No original 2016 dataset or published accuracy is reproduced.

<!-- pagebreak -->

## 5. Strong ranking does not establish calibrated identification


Figure 1. PRIMARY panel, two already-exposed control batches. Left: correct nearest-language ranks among four candidates. Right: a single threshold accepting every genuine calibration match would also admit a closer absent-language match. These are dependent pilot counts and distances, not confidence intervals or language posteriors.

| Batch / panel | Joint pattern | Frequency | Length only | Pattern/length agreement |
|---|---:|---:|---:|---:|
|B055 PRIMARY|29|28|30|31|
|B055 FINAL_FOLDED|29|27|30|31|
|B055 ABJAD|30|31|30|32|
|B055 LITERAL|29|26|30|31|
|B057 PRIMARY|32|29|31|31|
|B057 FINAL_FOLDED|32|25|31|31|
|B057 ABJAD|32|29|31|31|
|B057 LITERAL|32|27|31|31|

Table 2. Every count has denominator 32. Agreement counts identical unique predictions, not explained variance. PRIMARY preserves Hebrew final forms and expands Latin ligatures; FINAL_FOLDED folds Hebrew finals; ABJAD also deletes Latin/English vowels; LITERAL keeps Latin ligatures. No best panel is selected retrospectively.

The original joint score is strong on this replacement corpus, and the positive result must remain visible. Similar length-only rankings do not show that conditional repetition contributes nothing. Different distances can share a nearest candidate. The four-language and related-genre scope prevents extrapolation to the original 380-language benchmark or the manuscript.

<!-- pagebreak -->

## 6. Metric decomposition and rejection limits

A whole-word multiplicity partition determines its length L. If p_L,q_L are length masses, the joint Bhattacharyya coefficient obeys:

`BC_joint = sum_L sqrt(p_L*q_L) * BC(P(.|L), Q(.|L)).`

With positive overlap, write `BC_length = sum_L sqrt(p_L*q_L)`. Then:

`D_joint = -log(BC_length) - log(BC_joint/BC_length).`

The second term measures conditional pattern overlap under length-overlap weights. It is not an equal-weight conditional comparison or a causal percentage. Zero-overlap and undefined components are retained. The length marginal must come from the same retained joint-pattern population, especially after long-word exclusions or pattern-count thresholds [6].

In PRIMARY original-pattern calibration, all 16 nearest-language ranks are correct in both batches. Nevertheless, the largest genuine distance exceeds the smallest absent-language distance:0.0690192554 versus 0.0237055608 in B055, and 0.0530039906 versus 0.0291506859 in B057. No single shared threshold can accept all those genuine matches while rejecting all missing-language cases. All 24 E061 configurations fail the frozen acceptance gate; the perfect B057 evaluation ranking does not reverse that failure.

The earlier proxies also contain information but fail their gates. E058 enumerates every possible threshold outcome on their already saved scores. These oracle curves are optimistically selected after seeing labels, so they are not usable calibrated performance estimates.

| E057 PRIMARY proxy | Correct ranks /32 | Oracle zero-error correct /32 | Errors at 24 correct: known / absent |
|---|---:|---:|---|
|PARTITION|16|1|Unreachable|
|FREQUENCY|27|4|5 / 9|
|COMBINED|24|6|6 / 14|

Table 3. Zero error requires both no wrong known-language acceptances and no absent-language false acceptances. The two error categories are paired scenarios with separate denominators, not independent failures to add together. A target is unreachable when fewer than 24 queries have correct fixed rankings. No oracle threshold was deployed [5].

Failure of this shared absolute-distance rule does not prove that every candidate-specific or learned rejection rule must fail. Such a method needs its own justified design and independent controls; no post-outcome rescue is presented here. A closest candidate is weaker evidence than a calibrated identification, and neither establishes a coherent reading.

<!-- pagebreak -->

## 7. Limits, implications and next research gate

This is an internal adaptive study, not a new independently confirmed decipherment result. Native ordering claims depend on fixed transcription units and boundaries. Witnesses are correlated. Control books are related translations; views and adjacent blocks share source material. Four candidate languages are a deliberately narrow pilot, and artificial vowel deletion is not a historically established encoding. Original Hauer-Kondrak benchmark inputs and complete upstream normalization are missing. We have not independently established novelty, botanical identities, sign values, sounds, manuscript language or a semantic translation.

The evidence nevertheless improves research decisions. Exact sorting, arbitrary anagrams and Hebrew are not interchangeable hypotheses. A local spelling model can account for much of one repeated-unit average without explaining an entire manuscript. An invariant score may recognize known sources while remaining unable to reject misleading alternatives. The original joint metric's strong result should not be erased by our weaker conditional proxy; its length dependence should not be hidden either.

Further normalization or threshold search is paused. A more direct next gate is a known-key decoding ceiling: with the substitution already solved, how many scrambled words are in a fitting-only lexicon, how many have unique compatible readings, and how many remain ambiguous or unseen? That experiment would test necessary vocabulary/ambiguity conditions before interpreting dictionary-hit percentages. It must retain all excluded and failed cases, preserve global mappings, and use fixed known-answer controls. Deferred generator prefix-lineage tracing remains an alternative mechanism lane.

## Reproducibility and status

Original source bytes, hashes, view transformations, prospective protocols, failures, independent verifiers and local commits are retained inside VoynichAI. The companion E062 evidence ledger links each table/figure value to an immutable result selector. The note adds no new corpus measurement. Original software is credited to Bradley Hauer and Grzegorz Kondrak and remains under CC BY-SA4.0. This manuscript was prepared with AI-assisted analysis and writing; human authorship, responsibility, expert assessment and publication venue remain unassigned. It is not submitted, peer reviewed or published.

## References and evidence

[1] Hauer, B. and Kondrak, G. (2016). Decoding Anagrammed Texts Written in an Unknown Language and Script. Transactions of the Association for Computational Linguistics 4:75-86. https://aclanthology.org/Q16-1006/ DOI 10.1162/tacl_a_00084. Read with the project's preserved L001 documentary review and its input limitations.

[2] Hauer-Kondrak source repository, commit e86ef47f79fef9a68438260436050a37e29d4c45. ProbDist.pm and langid_probdist.pl. https://github.com/bmhauer/hk-langid/tree/e86ef47f79fef9a68438260436050a37e29d4c45 CC BY-SA4.0. Original input data are not included.

[3] VoynichAI E049-E050: exact ordering feasibility and certified whole-token exception bounds. Local protocols, results, occurrence/pair certificates and independent checks, September 2026.

[4] VoynichAI E053-E055: source readiness, preserved text layers, named orthographic views and book-role preparation. Source attribution and rights details accompany the raw-source manifests.

[5] VoynichAI E056-E058: conditional multiplicity, complementary rank-frequency controls and exact post-outcome acceptance frontiers. All failed gates and both query batches preserved.

[6] VoynichAI E060-E061: unchanged original-module synthetic fidelity, replacement-control comparison and exact length/repetition decomposition. Original-source and high-precision numerical checks preserved.
