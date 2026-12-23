_Edited archive copy. Some lines were omitted. See [edition notes](../../../EDITION.md)._

# Identifiability and confidence limits in unknown-script inference

Internal methods addendum v0.8, 12 October 2026. Unsubmitted and unpublished. Focused retrospective extension of [v0.7](../v0.7/manuscript.md), preserving all 936 inherited claim definitions and their original evidence scope. [Exact claim table](claim_table.md). No decipherment, language, key, sounds or meanings of Voynich are established.

## Abstract

A candidate system can fit supplied word clues yet fail to determine a key or predict additional words. We extend the project's controlled inference work from literal character mappings to injective nonempty string expansions. Twelve known-source document/unit-view systems use exact supplied cribs. Four simple character systems recover a unique correct key; compound-unit systems remain ambiguous or censored. On already exposed TRAIN continuation queries, fifty-three wrong readings are unanimous among the returned keys of a truncated search. This is false candidate-list agreement, not a measured manuscript error rate. A separate zero-update known-script reader fails its agreement threshold against provisional native transliterations, despite passing blank and mismatched-label controls. Numerical correctness, within-source agreement and apparent consensus therefore remain distinct from independently grounded physical units and meanings.

## 1. Scope and relationship to earlier evidence

The previous edition retains all source/key aliases, near-null refusal limits, missing-word false uniqueness, fixed native lexical failures, image-component losses and unresolved picture/inscription bindings. This addendum does not repair them, replace their protocols or claim a second global archive scan. E383's archive audit remains separately dated; current checks freshly verify selected new inputs and link earlier immutable results.

E468 stored engineering views of known reference text: literal codepoints, a base with following marks, and a restricted Devanagari virama-joining operator. These are encoding controls, not complete orthographic-syllable parsers, period paleography or physical glyph truth. The supplied-key round trip in E468 is distinct from the actual key inference in E475.

The four modern reference translations are related text witnesses. Word selection is bounded and source ordered, with duplicates retained. Different views can select different eligible words. No comparison here isolates unit representation, establishes independent language samples or ranks historical languages. Native protected text and final evaluation remain closed under the original exposure log.

## 2. Actual inference from exact word clues

An opaque integer unit maps to one nonempty literal substring of at most sixteen codepoints; different units have distinct expansions. All occurrences share the same expansion. The solver receives aligned exact word cribs, not the true key. Ascending expansion lengths and source word order define its search. Node and candidate-count caps are conservative: reaching either cap marks CENSORED, even if one returned key looks convincing.

There are 12 (C937) systems and 36 (C938) cases, including correct cribs, cyclically rotated cribs and deliberate exclusion of one true expansion. Across the batch, 25 (C939) searches complete and 11 (C940) are censored. The actual key appears in 6 (C941) correct-case returned lists, while 4 (C942) correct systems have a proved unique key. These are the four codepoint systems. The Sanskrit base/mark system has multiple complete keys; all other compound systems are censored.

No unique wrong key appears in this rotated-crib corpus batch: 0 (C943). The corresponding missing-expansion unique-key count is 0 (C944). These zero observations do not establish a guarantee; a separately exhaustive fixture demonstrates a unique key for wrong exact cribs. The missing-answer cases include eight complete and four censored searches, as corrected in the preserved E475 report edition v2.

The independently implemented iterative stack reproduces 275097 (C955) search nodes and validates 956 (C956) returned keys. Agreement between recursive and iterative algorithms qualifies the specified model and cap accounting. It is not external linguistic replication or evidence that the true manuscript mechanism lies in this family.

## 3. Candidate-list agreement beyond the supplied clues

Keep every inferred key and query every subsequent eligible word. A unit unseen in the clues causes abstention rather than an invented expansion. Multiple returned readings prove ambiguity. One reading from a complete key list is model-unique; one reading from a truncated list is only uncertified partial-list unanimity.

| Query class | Count |
|---|---:|
| All eligible continuation word/view queries | 9807 (C945) |
| Unseen-unit abstentions | 7673 (C946) |
| Complete model-unique readings | 1351 (C947) |
| Proved ambiguous readings | 101 (C948) |
| Covered words with no returned keys | 162 (C949) |
| Uncertified partial-list unanimity | 520 (C950) |
| Wrong partial-list unanimous readings | 53 (C951) |

All 1351 (C952) complete model-unique readings equal known truth. This follows within these controls because every complete correct-crib list contains the feasible true key; it is not a native decoder accuracy estimate. Candidate-key ambiguity can persist while a particular word's reading is unique.

The 53 (C951) wrong unanimous readings occur among 520 (C950) partial-list unanimous predictions, about 10.2% in this reused controlled population. Their agreement does not include the unreturned correct key. A search that has returned zero keys can likewise remain compatible with a valid answer. These effects prevent interpreting candidate-list votes or an incomplete zero count as semantic confidence or language exclusion.

Fixed cyclic wrong-target controls retain 2 (C953) exact hits caused by identical neighboring query words. Repeated words, translations and unit views are not independent trials; no confidence intervals or manuscript error probabilities are assigned. The audit directly reconstructs 80214 (C954) key/word predictions. This is already exposed TRAIN continuation, not pristine validation.


Figure 1. Left: all saved continuation-query categories, with every query retained. Right: the partial-unanimity subset, separating correct and wrong literal readings. The two panels have different denominators. Counts describe known-source controls only; they are not native rates or language rankings.

## 4. Native label availability and failed reader transfer

The fixed annotation source supplies 47 (C959) proposed token labels; 19 (C960) duplicate entries agree internally. Its documentation attributes edited EVA ancestry and separately identifies interpretive glosses. This is not independent witness confirmation or a verified edit history. The interpretive gloss layer is not used in these experiments.

All 47 (C961) broad baseline contexts are geometrically in support. Their 852390 (C962) sampled pixels are independently reconstructed. That verifies calculated image sampling, not physical word boundaries, source direction, glyph completeness or correct typed labels. Shared height can include neighboring writing and decoration. Earlier frame-fit refusals remain unchanged.

The established known-script CATMuS reader is applied with unchanged weights, codec and preprocessing. It makes 150 (C963) literal edits against 188 (C964) provisional typed characters: ratio 0.797872 (C965), approximately79.8%. Exact full-label agreement occurs in 1 (C966) case. Mismatched labels yield 225 (C967) edits. White and median backgrounds each have 47 (C968) and 47 (C969) empty outputs, respectively.

The raw-context transfer usefulness gate is False (C970). Blank-control success and better agreement than mismatched labels do not rescue poor native agreement. Failure can reflect model, notation, context boundaries and material differences; it is not a language or cipher-family rejection. The independent audit replays 141 (C971) native/control recognition cases exactly. No model training, native phonetic key or translation follows.

## 5. Other bounded clues and remaining research

The fixed page-affix model for peripheral labels has minimum 93 (C957) shared literal values; all 8 (C958) affix combinations were independently enumerated. This closes only a small fixed-value compound model, not calendars, central month captions, variable descriptions or general picture-based anchors.

The user's Indic joining/style hypothesis remains untested because the bounded catalog route did not admit period/script/image comparators under its original rules. Metadata readiness failure is not a broad script refutation. The Hebrew, Juniper, final-form and illustration-name clues likewise remain unconfirmed. Modern encoding groups, source labels and visual resemblance cannot select a historical language.

Next obtain independently constrained physical units and picture/inscription relations, improve source comparability, and require genuinely new reading predictions under a specified mechanism. Report complete versus censored search, unseen-unit coverage, alternative keys and alternative readings. Preserve failure rather than expanding word-specific edits or image settings to create a favorable fit.

## Plain-language explanation

**Question.** How do we tell a convincing-looking decoding result from a reliable one?

**Approach.** We hide keys in known texts, give a few exact word clues, keep every possible key and test additional words. Separately, we check whether an existing handwriting reader agrees with provisional manuscript labels.

**Findings.** Simple keys can be recovered, but joined units leave many possibilities. An incomplete list of keys can agree unanimously on a wrong word. The existing reader also performs poorly on the manuscript contexts, despite clean blank controls.

**Limitations.** These results concern controlled inference and provisional readings. They do not decipher Voynich, identify its language or prove that a picture supplies a word's meaning. More clues can still leave units uncovered.

**Next step.** Seek stronger physical and semantic anchors, then require predictions beyond the examples used to construct a key. Keep uncertainty visible.

Internal, unsubmitted and unpublished. Human authorship/responsibility, novelty, source redistribution, external review and blind paleographic replication remain unresolved. This editorial build performs no new corpus aggregation, source-pixel inspection, model inference, protected evaluation, publication or researcher contact.
