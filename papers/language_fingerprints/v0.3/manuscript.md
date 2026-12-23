_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# Language proximity under rejection and representation constraints: a controlled Voynich-methods study

Internal research note v0.3 | VoynichAI | 4 October 2026

Not peer reviewed or submitted. Authorship and venue are unassigned. This note reports adaptive methods development, not a decipherment or a language identification.

## Abstract

An alphabet-invariant proximity score is conditional on representation and is weaker evidence than an identified language or translation. We retain earlier exact-sort exception bounds and four-language replacement controls, and add a recovered historical SeedLing archive with 388 files and 360 literal base IDs. The original fixed pattern metric identifies 329/388 source IDs on a separately frozen query role, versus 271/388 for length alone; positive repetition information beyond length is therefore source-dependent. All six shared-distance known/absent acceptance gates still fail. A reference-only controlled terminal-allograph experiment then identifies 321/388 ordinary queries,125/388 with five prefix-selected terminal splits, and76/388 when all endings are split while references remain ordinary. Matching the transformations on both sides restores 311/388 and 297/388 respectively; length-only results remain 241/388 throughout. These experiments establish finite-source ranking signal, failed rejection and representation dependence without an exact 2016 replication, native alphabet, manuscript language or semantic reading.

## Plain-language explanation

A good resemblance score can guess a known source yet still choose misleading alternatives when the right source is missing. Our recovered-source experiment recognizes 329 of 388 cases using repeated-letter patterns, more than the 271 found using wordlength alone. That is a useful positive result, but every tested rule for accepting known sources while rejecting absent ones fails.

Special ending shapes matter too. We changed only the symbols used at word endings and preserved every wordlength. A second test falls from 321 correct cases to 76 when queries have these special forms but references do not. Applying the same rule to references recovers 297 cases. The two tests use different query divisions, so their counts are not before/after measurements of one evaluation set.

This helps interpret the Hebrew clue: ending-only symbols can be made in any language, and a statistical comparison needs a justified representation. We have not translated a Voynich sentence or established its language. Next we need independently supported physical/historical encoding rules and predictions that survive correct and misleading controls; another favorable score alone is insufficient.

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

## 7. Recovered historical source, with unresolved replication units

The cited SeedLing source archive is now recovered at pre-release commit15b39d62fe954a4f41f3d90ee2af4ca76ead5e0d[7]. E192 qualifies the actual5,457,920bytes and Gitblob2696bc9792fae0d0db2d2d039c89a6f790c74ef4with independent headers/payload hashes; an initial root-directory rejection and its registered root-only correction remain preserved. This improves provenance over replacing the dataset with a later collection. It does not identify the original380selected files or reproduce their exclusions, normalization or splits.

| Preserved source quantity | Observed |
|---|---:|
| Archive bytes | 5457920 |
| Archive headers | 389 |
| Regular files | 388 |
| Literal base IDs | 360 |
| Nonempty allocated body references | 380 |

Source inventory. Observed file/ID counts are not certified counts of independent languages. Eight files with only1–3LFsource lines yield empty body allocations, plausibly but not demonstrably the original eight formatting exclusions. Published352languages, original380benchmark selections,388files and360literalbaseIDs are different units. Every source variant/short file remains preserved.

E193 freezes each exact payload into first-four-line reference prefix,66%body reference,17%CAL and remainingFINALranges. The firstfourlines include translated content rather than reliable metadata, so E194 explicitly pools the already-exposed prefix with referenceTRAIN. Only its separately registered CALrole supplies queries. FINAL and native holdouts remain closed. Two fixed Unicode views and three unchanged original score equations were registered before CALdecoding; all388nominal queries remain, including eight unscorable cases. Originalpattern/frequency functions are preserved and independently cross-checked[8].

| View | Metric | Correct base IDs /388 | Accuracy % | Eligible for absence gate | Max known distance | Min absent distance |
|---|---|---:|---:|---:|---:|---:|
| LITERAL_WS | ORIGINAL_PATTERN | 334 | 86.082474 | 367 | 0.66243746197 | 0.0199898515366 |
| LITERAL_WS | ORIGINAL_FREQUENCY | 87 | 22.422680 | 367 | 0.0244297768553 | 0.00123125799541 |
| LITERAL_WS | LENGTH_ONLY | 263 | 67.783505 | 367 | 0.0656859689863 | 0.00416324388958 |
| LETTER_RUN_NFC_LOWER | ORIGINAL_PATTERN | 329 | 84.793814 | 369 | 0.647484745043 | 0.0140725217763 |
| LETTER_RUN_NFC_LOWER | ORIGINAL_FREQUENCY | 253 | 65.206186 | 369 | 0.0271997817952 | 0.00102904950829 |
| LETTER_RUN_NFC_LOWER | LENGTH_ONLY | 271 | 69.845361 | 369 | 0.0610816383526 | 0.00388801670112 |

Table4. All six configurations are shown without winner selection. The primary letter-run pattern score329/388exceeds length271/388; paired comparisons contain74pattern-correct/length-wrong cases and16reverse cases. This positive conditional pattern signal narrows the interpretation of the earlier four-Bible highagreement: length is important, but those small controls did not prove that repetition contributes nothing in every corpus.

All six acceptance gates fail. They require at least 300 eligible queries, all eligible known-source predictions uniquely correct, and strict separation between largest known match distance and smallest match when the entire correct base-ID group is removed. No threshold is chosen. The failure concerns this rule, not a theorem that every possible rejection method must fail. Related translations/orthographic variants, documentary IDs, source selection and representation still limit generalization.

## 8. Terminal-allograph transport changes the detector's invariants

Ordinary one-to-one relabeling and within-word permutation preserve multiplicity partitions. A position-conditioned symbol split need not: replacing a repeated ending symbol with a new form splits its count. E199tests this elementary condition, not a new mathematical theorem or an actual historical alphabet[9]. Only the already-exposed E193prefix/referenceTRAIN text is used; its firstfloor75%tokens supply references and the rest engineeringqueries. CAL/FINALremain unused. These are reused adaptive data, and their queryroles differ from Table4.

The fixed operators map codepoints to positive opaque IDs and optionally make the final ID negative. TOP5chooses the five most frequent reference-prefix types, tiesascendingID; ALLmarks every ending. Both are exactly reversible by absolute value. Negative symbols are terminal and at mostone occurs per word in every source language by construction. Existing final codepoints/attachedmarks are retained; codepoint counts do not certify physicalletters. QUERY_ONLY leaves candidate references ordinary; BOTH transforms both sides under the same rule. No inventory/threshold/key is chosen from query success.

| Fixed scenario | Pattern correct /388 | Frequency correct /388 | Length correct /388 |
|---|---:|---:|---:|
| MONO | 321 | 242 | 241 |
| TOP5_QUERY_ONLY | 125 | 12 | 241 |
| ALL_QUERY_ONLY | 76 | 4 | 241 |
| TOP5_BOTH | 311 | 189 | 241 |
| ALL_BOTH | 297 | 164 | 241 |

Table5. All 15 outcomes retain388queries,387scorable. All three registered pattern predictions pass: both query-only operators impair recognition, and ALLboth restores part of the ALLquery-onlyloss. Restoration remains partial; it does not recover an unknown real mapping. All five length matrices/decisions are bit-exact, with241correct cases. Patterns and sortedfrequencies change through representational splitting rather than altered wordlength.

A selected terminal split changes an individual pattern iff that type also appeared earlier in the word. Each changed retained word increases distinct-type count by one; every length and>50exclusion stays fixed. Separately coded Unicode segmentation/encoding/integercounts and2,258,160 scalar affinity scores verify all results within fixed tolerances, after 2,904 small generated cases and 45 scientific fixtures. This identifies a detector assumption and gives a constructive example of terminal-only symbols in arbitrary languages. It neither shows the manuscript uses this operator nor confirms/refutes Hebrew generally; known/absent acceptance remains unvalidated.


Figure2. Every fixed metric in both recovered-source views and allfive encoding scenarios. Bars show nominal known-source accuracy with denominator388, not confidence/posterior probability. Panels use different text roles and are not pooled or interpreted as a same-split improvement. No source text or model was rerun to make the plot.

<!-- pagebreak -->

## 9. Limits, implications and next research gate

This is an internal adaptive study, not a new independently confirmed decipherment result. Native ordering claims depend on fixed transcription units and boundaries. Witnesses are correlated. Control books are related translations; views and adjacent blocks share source material. Four candidate languages are a deliberately narrow pilot, and artificial vowel deletion is not a historically established encoding. The cited historical source archive is recovered; the exact Hauer-Kondrak selected cohort, exclusions, upstream normalization, splits and native Currier input remain unresolved. We have not independently established novelty, botanical identities, sign values, sounds, manuscript language or a semantic translation.

The evidence nevertheless improves research decisions. Exact sorting, arbitrary anagrams and Hebrew are not interchangeable hypotheses. A local spelling model can account for much of one repeated-unit average without explaining an entire manuscript. An invariant score may recognize known sources while remaining unable to reject misleading alternatives. The original joint metric's strong result should not be erased by our weaker conditional proxy; its length dependence should not be hidden either.

Further normalization or threshold search remains closed on these exposed controls. Later known-key and constrained-decoding studies already test lexical coverage and ambiguity; successful dictionary matches still do not certify a mapping. The new evidence strengthens a different next gate: independently justify representation, physicalglyphs and historical encoding assumptions before interpreting native language proximity. Competing executable mechanisms should retain correct-source, wrong-source and absent-source controls and make frozen unseen predictions without word-by-word repairs. No new native score or outcome-selected inverse mapping is proposed here.

## Reproducibility and status

Original source bytes, hashes, view transformations, prospective protocols, failures, independent verifiers and local commits are retained inside VoynichAI. The original E062 ledger remains preserved; E200 adds exact saved selectors/source hashes for the new tables and figure. The note adds no new corpus measurement. Original software is credited to Bradley Hauer and Grzegorz Kondrak and remains under CC BY-SA4.0. This manuscript was prepared with AI-assisted analysis and writing; human authorship, responsibility, expert assessment and publication venue remain unassigned. It is not submitted, peer reviewed or published.

## References and evidence

[1] Hauer, B. and Kondrak, G. (2016). Decoding Anagrammed Texts Written in an Unknown Language and Script. Transactions of the Association for Computational Linguistics 4:75-86. https://aclanthology.org/Q16-1006/ DOI 10.1162/tacl_a_00084. Read with the project's preserved L001 documentary review and its input limitations.

[2] Hauer-Kondrak source repository, commit e86ef47f79fef9a68438260436050a37e29d4c45. ProbDist.pm and langid_probdist.pl. https://github.com/bmhauer/hk-langid/tree/e86ef47f79fef9a68438260436050a37e29d4c45 CC BY-SA4.0. Original input data are not included.

[3] VoynichAI E049-E050: exact ordering feasibility and certified whole-token exception bounds. Local protocols, results, occurrence/pair certificates and independent checks, September 2026.

[4] VoynichAI E053-E055: source readiness, preserved text layers, named orthographic views and book-role preparation. Source attribution and rights details accompany the raw-source manifests.

[5] VoynichAI E056-E058: conditional multiplicity, complementary rank-frequency controls and exact post-outcome acceptance frontiers. All failed gates and both query batches preserved.

[6] VoynichAI E060-E061: unchanged original-module synthetic fidelity, replacement-control comparison and exact length/repetition decomposition. Original-source and high-precision numerical checks preserved.


[7] Emerson,G.,Tan,L.,Fertmann,S.,Palmer,A.,Regneri,M.(2014). SeedLing: Building and Using a Seed Corpus for the Human Language Project. ComputEL,77–85. https://aclanthology.org/W14-2211/ DOI10.3115/v1/W14-2211. Historical repository: https://github.com/alvations/SeedLing/tree/15b39d62fe954a4f41f3d90ee2af4ca76ead5e0d . Preserved documentary reviewLR006 and byte/headerqualificationE192.

[8] VoynichAI E193–E194: role-preserved recovered-source qualification, alloriginal known-source scores and failed known/absent acceptance gates, October2026. These are reconstructed source controls, not exact 2016 replication.

[9] VoynichAI E199: reference-only terminal-allograph transport, fixedoperators/allscenario outcomes/integerlemmas/scalarverification, October2026. Earlier E055/E075 orthographic/final-set controls remain separate.
