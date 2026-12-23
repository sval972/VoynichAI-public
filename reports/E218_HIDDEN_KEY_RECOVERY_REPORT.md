# E218 — Hidden letter assignments remain unrecovered

2026-10-04. Independently audited bounded source benchmark. The registered joint recovery gate **fails**. The known-key mechanism result from E216 remains intact.

## What the solver receives

Sixteen opaque requests contain integer symbol streams, supplied source language and opaque IDs. They represent the first four natural frozen E212 messages per Latin/English source and their matched shuffled controls. Preparation uses supplied original v2 ordinary structure at zero separator loss, then hides the 23 letter assignments with independent seeded bijections. The assumed family, alphabet, ordinary one/two-letter structure and language are substantial side information. This is not an arbitrary Voynich-key challenge.

The request-only solver never reads target strings, source-unit labels or hidden assignments. Truth/provenance are retained in a separate audit ledger. That interface is a reproducible algorithm boundary, not an operating-system sandbox or fresh human-blind source sampling. These passages were previously exposed FIT material; natural examples and their controls are dependent, and the small source selections are not independent documents.

Both matching and other-language character-bigram models use identical four starts: one frequency-ranked key based on the supplied true-language FIT frequencies and observed cipher counts, plus three seeded permutations. Initial language assistance also reaches the other-language arm and is explicit. Exact steepest ascent evaluates all 253 swaps, accepts only improvement, has a 100-step cap and fixed lexical tie rules. All 128 restart paths and 32 arm results remain; no extra starts, retuning or word repairs follow the outcomes.

## Registered outcomes

Matching natural agreement >=90% in EACH source: **FAIL**. Matching natural agreement above other-language in EACH: **PASS**. At least one exact natural message in EACH: **FAIL**. All restarts converge and have no improving one-swap endpoint: **PASS**. Joint: **FAIL**.

| Source/message kind | Messages | Matching agreement% | Other-language agreement% | Matching exact messages |
|---|---:|---:|---:|---:|
| LA/natural | 4 | 29.791667 | 20.625000 | 0 |
| LA/shuffled | 4 | 12.916667 | 1.875000 | 0 |
| EN/natural | 4 | 53.333333 | 11.041667 | 0 |
| EN/shuffled | 4 | 13.333333 | 7.708333 | 0 |

Agreement counts correct glyph-label assignments at the 120 aligned plaintext positions. Each substitution guess preserves length. This is not the variable-length edit-error measure used by the image reader or E216's merged-token parser, and none of these percentages represents fraction of Voynich deciphered.

No complete message is correct in any of the 32 results. The matching model helps relative to unrelated context, but is inadequate for reading. The shuffled messages remain valid artificial plaintexts, not certified meaningless semantic-rejection cases.

## Exact search-versus-score certificates

On eight natural matching-model cases, five original truth keys score strictly above the selected local optimum. Those guesses cannot be global score maximizers; bounded search missed a better key. In the other three, the wrong selected key scores above truth, so a perfect optimizer of this SAME score cannot recover truth there. Both limitations matter.

Across all 32 arms, the counts are five truth-above-selected and 27 wrong-selected-above-truth. This pooled count includes unrelated-language and shuffled controls; it must not replace the natural matching comparison. Local convergence is therefore not truth. There are no score-equality or observed-correct cases in this sample.

Unused symbols produce unidentifiable assignments: fixing every observed symbol still permits (unused count)! bijective completions with identical score and plaintext. The complete ledger preserves the count per request. We do not require or claim recovery of those unseen letters. Even exact recovery of an artificial key would not establish a native historical key or language.

## Verification and preserved results

All 28 scientific fixtures pass. Independent reconstruction verifies source selection, ordinary emissions, opaque assignments, all starts and frozen model weights. The audit replays every complete search with the qualified E217 kernel; its 534,842 proposal evaluations share that arithmetic explicitly. It additionally checks 2,114 saved trajectory scores/ratios through per-position literal multiplication and all 32,384 final swap neighbors independently. Selection ties, every recovered-character metric, objective certificate, unused-letter count and gate are reconstructed.

Independent full-score verification covers accepted paths and final neighborhoods; intermediate best-proposal choice relies on E217's qualified method plus shared complete replay, not a claimed second independently optimized whole search. All three storage guards finish with zero events. No native/CAL/FINAL/SeedLing/source-role changes, GPU, Azure/reset/publication/contact.

## Next research decision

Do not respond only with more starts: three matching natural cases have an objective defect. Register a source-free exact higher-order key-score kernel, then compare fixed true keys and all retained E218 candidate endpoints under a frozen character-trigram model trained on the SAME permitted context prefixes. Such an objective-only diagnostic must not treat an inserted oracle key as solver recovery. Preserve all old failures, and qualify any later search intervention separately. No native application yet.

## Plain-language explanation

**Question.** Can the decoder find the letter assignments when we hide the key but still provide the cipher structure and source language?

**Approach.** We hid random keys in known messages, ran four fixed searches with matching and unrelated context, and checked every result independently.

**Findings.** The searches do not recover an exact message. Matching context helps, but the average correct-character count is about 30% for Latin and 53% for English. Some guesses are stuck below the true key's score; other wrong guesses actually outscore the true key.

**Limits.** These are small artificial controls with strong clues supplied. The known-key success is useful, but unknown-key recovery is a separate unresolved problem. No Voynich reading follows from these tests.

**Next step.** Test a richer context score on fixed candidate keys before deciding whether to change the search.

[Protocol](../experiments/E218_hidden_key_benchmark_protocol_v1.md), all source/control strata, full recovery ledger, [audit](../results/E218/v1/validation.json).
