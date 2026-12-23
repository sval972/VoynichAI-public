# E273 — Known-system errors include overgeneralization and irreducible word-only ambiguity

2026-10-04. Scientific checks and all four registered diagnostic predictions **PASS**. This diagnoses E272's unchanged results; it does not improve or correct them. No native language, key, sound or translation is established.

## Original predictions and error categories

Count exact raw/canonical word pairs on each original training fold. For every E272case preserve all observed training alternatives, original references and old/new mode/true-word prior and channel likelihood ratios. Preserve annotations separately from all possible paths. The diagnoses are disjoint; they do not supply new writing rules.

| Existing model / source | Correct | Competing text wins | True text outside candidates | Zero evidence | Wrong supported: seen true pair, unseen chosen pair |
|---|---:|---:|---:|---:|---:|
| OLD_POSITION/OPEN_M2 | 479 | 19 | 1 | 1 | 15 |
| OLD_POSITION/LEX90_M2_10 | 491 | 7 | 1 | 1 | 2 |
| OPPORTUNITY_POSITION/OPEN_M2 | 482 | 16 | 1 | 1 | 13 |
| OPPORTUNITY_POSITION/LEX90_M2_10 | 492 | 6 | 1 | 1 | 1 |

The opportunity mixture's eight errors comprise six competing text modes, one absent true preimage and one zero-support observation. In one supported mistake, the actual raw/true pair occurs in training but the chosen raw/alternative pair never does. Productive action composition can therefore create an unobserved spelling that beats a familiar observed pairing. This is a specific overgeneralization diagnostic, not proof that every unobserved expansion is invalid. The remaining five competing modes are not automatically caused by the same issue.

Thirty-seven selected raw observations have at least two canonical alternatives in their training fold. The diagnostic retains source-alphabet versus missing-channel-preimage reasons and missing annotated actions. A missing annotated path need not imply absence of all writing paths; no such equivalence is imposed. Ratios reproduce the original full-text posterior odds exactly.

## Frozen lookup baseline

A raw-word lookup chooses the most frequent training expansion, breaking ties lexically; it abstains on unseen spellings. It receives no target answer or length and has no tuned backoff. It supports414/500cases, gets409right, makes5supported mistakes and abstains on86. All abstentions count in its overall409/500score. This is below the sealed productive decoder's492/500, as predicted.

Its exact count/total choice probabilities describe the empirical training labels; they are not calibrated answer confidence. Memorizing observed pairs alone loses the productive decoder's coverage. Conversely, the one overgeneralized mistake motivates a separately tested conventional-spelling or contextual constraint, not wholesale replacement with this incomplete lookup.

## Observed collisions and answer-informed bounds

Across all59,158eligible historical occurrences there are14,513raw word types. Thirty-eight raw types have more than one annotated canonical expansion and account for4,805occurrences. Every collided spelling, alternative count and source index is retained.

A single fixed deterministic function of the raw word alone can match at most58,891/59,158of these labels: at least267errors remain even when an oracle chooses each spelling's most common answer using the complete labels. This is an **answer-informed diagnostic bound, not a decoder or held-out recovery result**. It concerns editorial expansion labels, not independently verified semantics. A five-fold decoder can depend on fold, so the global single-map bound does not automatically bound its accuracy.

The separate500case oracle conditions on(fold,raw), matching the supplied fold information. One such key has two different answers across two occurrences, giving a499/500bound and at least one word-only conflict. The492/500decoder leaves additional errors beyond that sample bound. No index, answer, contextual feature or oracle assignment enters a new predictor here.

## Correctness and operations

All111fixtures pass, including18new pairing/diagnosis/oracle tests. Independent sorted grouping reconstructs all59,158original occurrences,62,165training pair-count rows,38collision groups with all original references,500lookup/diagnostic records and2,000model diagnoses. It checks1,992exact channel/prior/joint ratios and both oracle bounds, annotation inventories, category reasons and predictions. Prior seals pass.

Primary 6.59s / audit 43.63s. No physical disk events, new source, native/protected text, GPU, Azure, reset, publication or contact. Historical annotations and repeated words were previously exposed; no independent historical adjudication is claimed.

## Decision and next experiment

Keep all errors and the lookup's86abstentions. Genuine observed spelling collisions show why a word-local reading may need linguistic context, even with a supplied known writing system. The next registered test should use an observed neighboring **raw** word, integrate its uncertain expansion rather than supply its canonical answer, and fit only on source-contiguous training pairs. Compare complete normalized conditional prediction with both existing global and matched RAW contextual controls. Preserve barriers, excluded words, absent contexts and all fallback decisions. No target canonical context oracle, word correction or arbitrary feature grid.

This known-system work supplies a testable decoding architecture; actual Voynich progress still needs independently justified signs, historical source language and semantic anchors. LR020's actual juniper entry remains unread. Computational improvement cannot replace those gates.

## Plain-language explanation

**Question.** Why does the historical decoder still make mistakes?

**Approach.** We compared its guesses with spellings actually seen in training, then checked how often the same written word has different expanded answers.

**Findings.** One mistake invents a spelling combination that beats a familiar pairing. Some written words also genuinely have several annotated expansions. Simple memorization gets409/500right and refuses86cases; the productive model gets492right.

**Limitations.** These are known historical annotations, not Voynich translations. The answer-informed bound measures what a word-only rule could do; it is not a successful decoder.

**Next step.** Test whether neighboring written words help resolve ambiguity, without feeding the model their correct expanded answers.
