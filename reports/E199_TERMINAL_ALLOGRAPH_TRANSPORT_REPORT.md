_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E199 — Terminal symbol splits disrupt known-source pattern ranking unless representations match

2026-10-04. Reused reference-only controlled encoding experiment. No native language prediction.

## Question and fixed evidence

The user's terminal-letter clue and the recovered Hauer/SeedLing source motivate a detector-assumption test. Can special word-ending forms change alphabet-independent multiplicity/frequency scores enough to impair source recognition? E075 previously tested five-symbol set identifiability in four known controls; E199 instead measures ranking transport across all388recovered documents. The elementary invariance/splitting argument is not a claim of mathematical novelty.

Only previously exposed E193 first-four-line plus REFERENCE_TRAIN strings are used. The firstfourlines include translation, so pooling them is explicit. Each fixed LETTER_RUN_NFC_LOWER token list is divided firstfloor75%reference/remaining25%engineeringquery. This is a reused adaptive subdivision; original CAL/FINALroles do not change and their text is never used. All388documents/360literalbaseIDs/variants, including short/empty material, remain in the denominator. Documentary grouping labels do not certify360independent languages or an exact reconstruction of the original2016cohort. These results cannot be compared as a same-split accuracy change to E194's frozen CALevaluation.

A fixed opaque bijection IDs(ord+1) preserves word equality classes. Selected last IDs are replaced with negative variants; abs(ID) exactly returns each original token. TOP5 selects five most frequent reference-prefix codepoints, tiesascendingID; ALL splits all word endings. No query frequency or language label chooses the inventory. Every negative symbol is terminal and at mostone occurs per word by construction. Marks/existingfinallettercodepoints stay separate; these are codepoint-level artificial operators, not reconstructed Hebrew or Voynich glyph policies.

MONO keeps the bijection only. QUERY_ONLY changes queries and leaves all references ordinary. BOTH changes references and queries under the same named operator, with each document's own prefix-derivedTOP5selection. Allfive scenarios and three unchanged score definitions are retained. No threshold/key/native-language search occurred.

## All fifteen ranking outcomes

Every configuration retains388nominal queries;387have finite scores. Accuracy uses unique literalbaseID decisions with all documentties retained within1e-12. Length is normalized over the same <=50-token population as pattern scores. Integerlengthcounts divided once preserve the exact mathematical metric; their largest difference from the original sum-of-normalized-pattern-masses equation is5.55e-17.

| Scenario | Metric | Correct / 388 | Nominal accuracy % | Equal base-ID mean % |
|---|---|---:|---:|---:|
| MONO | ORIGINAL_PATTERN | 321 | 82.731959 | 83.240741 |
| MONO | ORIGINAL_FREQUENCY | 242 | 62.371134 | 62.268519 |
| MONO | LENGTH_ONLY | 241 | 62.113402 | 61.990741 |
| TOP5_QUERY_ONLY | ORIGINAL_PATTERN | 125 | 32.216495 | 32.361111 |
| TOP5_QUERY_ONLY | ORIGINAL_FREQUENCY | 12 | 3.092784 | 3.333333 |
| TOP5_QUERY_ONLY | LENGTH_ONLY | 241 | 62.113402 | 61.990741 |
| ALL_QUERY_ONLY | ORIGINAL_PATTERN | 76 | 19.587629 | 19.722222 |
| ALL_QUERY_ONLY | ORIGINAL_FREQUENCY | 4 | 1.030928 | 1.111111 |
| ALL_QUERY_ONLY | LENGTH_ONLY | 241 | 62.113402 | 61.990741 |
| TOP5_BOTH | ORIGINAL_PATTERN | 311 | 80.154639 | 81.018519 |
| TOP5_BOTH | ORIGINAL_FREQUENCY | 189 | 48.711340 | 48.611111 |
| TOP5_BOTH | LENGTH_ONLY | 241 | 62.113402 | 61.990741 |
| ALL_BOTH | ORIGINAL_PATTERN | 297 | 76.546392 | 76.805556 |
| ALL_BOTH | ORIGINAL_FREQUENCY | 164 | 42.268041 | 42.083333 |
| ALL_BOTH | LENGTH_ONLY | 241 | 62.113402 | 61.990741 |

All three preregistered predictions pass. ALLquery-only pattern recognition declines321→76; TOP5query-only declines321→125; ALLboth restores76→297, without recovering the entire baseline. TOP5both reaches311. Sortedfrequency recognition is also sensitive, while every length matrix and decision remains bit-exact and yields241correct cases. No new unknown-source acceptance conclusion follows; E194's six failed acceptance gates remain failed, without a selected distance threshold.

The impact is an observation about this finite corpus/operator/split. It is not a statement that the actual manuscript uses this encoding or that every positional alphabet defeats every recognizer. Representation mismatch includes sampled prefix/suffix distributions and the declared artificial terminal policy. BOTH restoration is partial; it does not infer an unknown inverse mapping.

## Exact operator coverage

Counts pool source variants and are dependent text measurements, not independent manuscript observations. A word's pattern changes iff the selected ending symbol also occurred earlier within that word. Each changed retained word gains one distinct symbol, so aggregate pattern counts cannot be unchanged if any retained word changes. Every wordlength and >50exclusion decision stays fixed. Terminal-only types can undergo a mere global renaming; frequency distortion requires a split of some type across terminal/nonterminal uses.

| Scenario | Role | Words | Marked endings | Pattern-changed words | Pattern-changed retained words |
|---|---|---:|---:|---:|---:|
| MONO | reference | 315696 | 0 | 0 | 0 |
| MONO | query | 105430 | 0 | 0 | 0 |
| TOP5_QUERY_ONLY | reference | 315696 | 0 | 0 | 0 |
| TOP5_QUERY_ONLY | query | 105430 | 69089 | 19578 | 19576 |
| ALL_QUERY_ONLY | reference | 315696 | 0 | 0 | 0 |
| ALL_QUERY_ONLY | query | 105430 | 105430 | 23952 | 23944 |
| TOP5_BOTH | reference | 315696 | 207298 | 59780 | 59754 |
| TOP5_BOTH | query | 105430 | 69089 | 19578 | 19576 |
| ALL_BOTH | reference | 315696 | 315696 | 72842 | 72787 |
| ALL_BOTH | query | 105430 | 105430 | 23952 | 23944 |

All encoded words, inventories, exact integerfeatures, tokenrange ledgers, matrices, tied decisions and twelve pairedcorrectness comparisons remain available. The five-member rule is an artificial control, not an inferred count of native final signs. Negative-ID placement is retained for auditing, not a feature available to the ranker or an actual decipherment key.

## Independent verification and preserved failure


A preregistration helper initially passed inherited Perl code to Python's ASTscanner and failed before creating registration or source outputs. Its original code and failure record remain preserved; the correction restricts the syntax scan to Python files while still hashing all sources. No scientific feature, tolerance, prediction or scored outcome changed.

## Interpretation and plain-language explanation

**Question.** Could special ending shapes make a correct-language text look like a different source to the statistical detector?

**Approach.** We used texts whose source labels are known. We replaced selected ending symbols with special versions, preserving every word and its length, then tested the same detector. We also applied the same rule to its reference examples to check whether matching the representation helps.

**Findings.** Yes, for these fixed artificial rules. The pattern detector recognized321of388original cases, but only76when every query word had a special ending shape and references did not. Giving references the same treatment recovered297cases. Word-length results did not change at all.

**Limits.** This demonstrates a vulnerability, not a Voynich translation. We can create ending-only symbols in any language by this rule. Therefore their mere presence does not identify Hebrew. The real manuscript's letters, variants, word boundaries and encoding remain uncertain, and the detector still lacks validated unknown-language acceptance.

**Next step.** Require an explicit, independently justified representation/encoding model before interpreting a manuscript language score. Preserve the user's Hebrew/juniper leads as hypotheses, continue physical/historical evidence and falsifiable mechanism tests, and avoid choosing a convenient normalization or threshold after seeing the answer. Historical reader experiments remain a separate engineering lane.

[Protocol](../experiments/E199_terminal_allograph_transport_protocol_v1.md), [complete outcomes](../results/E199/v1/summary.json), [independent validation](../results/E199/v1/validation.json), [source qualification](E193_SEEDLING_REFERENCE_QUALIFICATION_REPORT.md), [recovered-source ranking](E194_SEEDLING_KNOWN_SOURCE_REPORT.md), [earlier five-set test](E075_FINAL_SET_REPORT.md).
