# E212 — Known-key context recovery and failure boundaries

2026-10-04. Editorial edition v2: clarifies control-message count and rounds the preserved-space error range correctly; original report and all results remain unchanged. Complete independently checked experiment. The joint reliability gate **fails**; a relative context gain is retained.

## Scope and construction

Two already-permitted E087 FIT sources, Pliny Latin and Culpeper English, supply exploratory group-disjoint context/probe subroles. Their earlier exposure remains explicit; these are not fresh validation results. Original CAL/evaluation/native/SeedLing roles remain unchanged. Latin book16 was excluded by rule because it appears in published examples.

Each context model uses a fixed100,000-character source-order budget. Recovery targets are eligible ASCII word spans folded to the original23-letter cipher alphabet, with original word spacing, case, punctuation and ineligible spans absent. Forty-seven120-letter natural messages (18Latin/29English) and47 matched character-shuffled controls (94 messages total) were selected before encryption. Seven English message slots were short under the frozen length/paragraph rule; none was substituted.

The unchanged original v1/v2 encoders supply188 runs, with actual defaults52/78cards, fixed seeds and all random/retry traces. Same encrypted tokens receive rate0 or3% separator removal. Four fixed score arms produce1,504 outputs in64 strata: uniform, matching character frequency, matching character bigram and other-language bigram.

These odds score unrestricted parsing paths; they are not the original finite-deck encryption likelihood or calibrated confidence in meaning. In particular, remaining spaces block cross-token matches, but the graph still permits several ordinary components within a token and lacks the actual component/space-loss prior.

## Registered outcomes

Matching bigram beats matching unigram in EACH natural .03 source/version: **PASS**. Matching bigram beats the other-language model in EACH: **FAIL** (other-language English beats matching Latin in both Latin versions). Matching bigram CER<=10% in EACH: **FAIL**. Every original truth has positive weight in its graph: **PASS**. Joint: **FAIL**.

Natural-message .03 endpoint, each original target120letters:

| Source/version | Messages | Uniform CER% | Matching unigram CER% | Matching bigram CER% | Other-language bigram CER% | Matching bigram mean letters |
|---|---:|---:|---:|---:|---:|---:|
| Latin/v1 | 18 | 73.564815 | 107.546296 | 50.138889 | 40.046296 | 162.388889 |
| Latin/v2 | 18 | 70.138889 | 102.731481 | 49.861111 | 39.259259 | 162.888889 |
| English/v1 | 29 | 67.787356 | 89.655172 | 32.385057 | 65.775862 | 145.344828 |
| English/v2 | 29 | 72.844828 | 88.764368 | 34.166667 | 66.925287 | 147.206897 |

CER counts edits relative to original length, so extra letters can push it above100%. No configuration recovers a complete message exactly, including the preserved-space controls; all1,504 guesses retain alternative paths rather than producing structural unknowns. The absence of unknowns on generated, known-key messages is not a semantic rejection result.

Matching-context errors remain approximately32–49% with all spaces preserved. This shows that separator removal is not the sole cause of this candidate model's poor recovery. Mean predicted lengths exceed120 in every displayed matching arm. Rewarding common letter sequences while allowing unrestricted internal splitting can favor incorrect longer readings.

All shuffled-message and preserved-space strata remain in the complete archive. Context comparisons with shuffled messages are descriptive; encryption seeds differ by message kind, no pvalues or confidence intervals are fitted, and shuffled strings are valid artificial plaintexts rather than certified meaningless rejection examples.

## Verification and preserved failure

All44 fixtures pass. Independent ID-role/source-prefix/normalization/count/weight reconstruction,188 unchanged-source replays,29,817 exact RNG entries, all1,504 output fields and64 strata/gates agree. The audit reuses E211's independently qualified rational graph and the qualified AST extraction primitive; independence is supplied by fresh scalar source/count/weight/RNG/edit reconstruction and E211's exhaustive path oracle, rather than a claimed second large decoder algorithm.

The original v1 setup stopped before its first encoder body because our wrapper incorrectly required v2's named retry cap in v1. Preserve that failed run and its frozen setup. Registered v2 corrects version checks only: originalv1 while-true rejection stays unchanged; v2 retains10000. All eight setup artifacts reproduce v1 bytes before new encryption. No outcome-driven coefficient, source, seed, target or gate change occurred.

This is a failure of the tested unrestricted scoring model, not a refutation of the original cipher or its manual decoder. Ordinary v2 recovery from E201 remains qualified. No native key, language or translation is established.

## Next question

Before enlarging a language model, separately register an exact diagnostic comparing combined mass of the known truth with the selected text. That can distinguish a deficient score from a maximum-path shortcut. Then qualify any explicit component/space-loss constraints before a new source test; preserve these failed outcomes and label the revision exploratory.

No new storage fault, Azure, reset, publication or researcher contact. The separate E209 image-reader audit remains ongoing.

## Plain-language explanation

**Question.** Can letter context reliably recover a known message encrypted with the proposed cipher when we already supply its key?

**Approach.** We encrypted real source passages, kept or occasionally removed cipher spaces, and compared matching context with simpler and unrelated models. Every result was checked independently.

**Findings.** Context helps compared with letter frequencies, but the decoder still makes many errors and adds extra letters. An English model even beats the Latin model on the Latin messages, so choosing the best language score would misidentify the known source here.

**Limits.** Our current model allows too much splitting and omits the cipher's spacing rules. Its failure does not show that the original cipher cannot be read. Nothing here translates Voynich.

**Next step.** Identify whether the wrong text wins because of the score or the search method, then test a decoder that respects the known token-formation rules.

[Protocol](../experiments/E212_known_key_context_protocol_v1.md), [registered version correction](../experiments/E212_retry_configuration_amendment_v2.md), [independent audit](../results/E212/v2/validation.json). Original encoder attribution: Michael A. Greshko2025, [Naibbe](https://www.tandfonline.com/doi/full/10.1080/01611194.2025.2566408); raw code/licenses preserved under LR007.
