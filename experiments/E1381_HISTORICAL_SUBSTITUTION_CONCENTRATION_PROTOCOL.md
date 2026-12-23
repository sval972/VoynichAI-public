_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1381 — Does one-substitution concentration occur in known writing?

Cycle 62 block 1. Freeze before derived TRAIN or historical archive passes.

## Decision


## Frozen population and outcome

Reuse the exact four derived inputs and the E1350 native literal-locus match and historical run admissibility. These are the local historical alignment and run archives already used in E1350, with their old source histories and exposure records. The original source and old study passes remain closed. No new retrieval, pages, editions, raw witnesses, protected data or images. Preserve each reading and original group, drop the first word of each sequence, never bridge runs, and keep the original historical 65-codepoint eligibility limit in both forms.

Among all unordered same-length tail pairs, count two words as related only if exactly one literal codepoint differs. Equality and insertions/deletions contribute zero. For each group and exact length, calculate the probability of such a pair from two distinct labeled occurrences drawn without replacement from the group's tail vocabulary. Use the complete group pool of the same corpus, including the target sequence. Subtract this expectation from observed relatedness. Match across all four readings by the E1350 exact length, tail-size bins and fixed probability bins, with equal weights for common cells. Retain full opportunities. Require at least five pairs per reading per cell, five common cells, 150 matched pairs and 15 groups per reading. On failure report support only.

Use 2,000 paired group draws within each corpus, seeds 1381000/1. Require both Voynich means >.005 and lower endpoints above zero first. SHARED_WITH_KNOWN_WRITING requires both historical means to clear the same rule. HISTORICAL_WITHIN_ZERO requires both historical ranges contained in ±.005. Otherwise UNRESOLVED. Report the paired corpus difference and its resampling range as secondary. The comparison concerns one known-writing edition, preserves codepoints and related witnesses, and is not a language ranking or a complete production control.

## Verification and scope

One pass per phase per exact derived input. Verify source hashes, line/run alignment, pool denominator and common-cell opportunity counts. Producer counts substitutions with masked signatures, auditor enumerates alternate glyphs and checks invented occurrence-pair totals directly. Reuse paired inference from E1350 with independent arithmetic. No spelling outputs. Cap each phase at 90 seconds and combined output at 16 MiB. Preserve partials and retire unused passes on error.
