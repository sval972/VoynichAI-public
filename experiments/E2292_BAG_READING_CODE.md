_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2292 | Learning a productive transcription key with the word order hidden

Cycle 37 blocks 3–4. E2288 supplies a positive conversion when line identity and word rank are given. E2291 found a physical leaf pairing association using converted inventories, with little specific evidence from the novel-word subset. Reverse that information flow. Can knowing which bags of words came from the same line or page teach a conversion that generalizes to words absent in either fitting vocabulary? Correct guesses could instead come from corpus-wide frequency signatures or arbitrary pairings within pages.

## Source and information boundary

One new producer and auditor admission per file for the same four TRAIN-only inputs and pinned identities as E2288. E2292_history_0..3 returned UNKNOWN. Manual E005/E2235/E2261–62/E2266–67/E2288–91 establishes prior use and exact closures. Reuse the strict projection and f111r.14 mask. Retain ZL and IT separately. Never rerun an earlier entrypoint or open images, raw, protected or external sources.


## Frozen matching and negative controls

Candidate words for all bag arms must occur in at least two different fitting physical groups on their side. For each FSG and EVA word pair, compute twice the sum over bags of the smaller of their two counts divided by the sum of the two word totals. Accept a correspondence only when the pair is uniquely best at both ends and this score reaches .5. Verify both maxima and uniqueness by integer arithmetic. Use each accepted pair as one provisional spelling equation. Apply E2288's residual sign learner unchanged, composing the complete word and emitting a question mark for each unresolved sign.

WRONG_LINE rotates target line bags by one within each donor page; single-line pages remain fixed. WRONG_PAGE rotates target page bags, selecting the rotation nearest half the roster among those pairing distinct physical groups everywhere. Both use the same fitting vocabulary and token totals. TOTAL collapses all data into one bag, retaining only total word frequencies. These are specified negative comparisons, not all possible inferred lexicons. A negative control may itself produce valid equations. Save learned lexicons, sign tables, rotation and singleton counts, all predictions and original identities.

Test exclusively on equal-count held ranks where both source and actual target words are absent from the entire corresponding strict fitting stocks, including unaligned records. Assessment uses the target to determine novelty and score only. Average word accuracy within group and then equally across groups. Require ≥8 groups, ≥80 occurrences, ≥40 FSG types. For productive recovery demand accuracy >.20 in the full mean, each group omission and each global source-type omission, with lower 95% endpoint >.10 (2,000 fixed-score group draws). To attribute a LINE or PAGE gain to its supplied correspondence also require an advantage >.10 in all these omissions over both its wrong-pairing control and TOTAL, with both lower paired endpoints positive. Otherwise report productive-only, unresolved or insufficient. Require both EVA comparisons for common results. Out-of-fold evaluation uses correlated development sources, without independent semantic evidence.

Three focused tests and two full invented ordered-source/opaque-output rehearsals qualified both arms. The auditor independently obtains joint counts from shared count thresholds instead of taking elementwise minima, checking the entire winning lexicon and held results. Estimated one to three CPU minutes per phase, up to 10 minutes per phase at a fold checkpoint and under 20 MiB outputs. Preserve all original spent passes and partials.
