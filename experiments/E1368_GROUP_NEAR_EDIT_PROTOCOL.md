# E1368 — Group vocabulary and line concentration of one-edit opportunities

Cycle 59 block 3. Freeze before the archive passes.

## Decision

E1367 found fewer one-edit opportunities in the line inventories of conditional samples. Test whether their physical-group word pools already have fewer such opportunities, or whether related words fail to concentrate on a line. A group-pool deficit directs production models toward generating related forms at all. A line-only deficit directs them toward putting available relatives together. E1347 made an analogous decomposition for exact equality in unconditional generators, a different relationship and model. Park another adjacency score, a spelling threshold sweep and replay of E1355.

## Frozen comparison

Use E1367's exact originals, 39 archived cohorts, tail words, length-pair slots and one-edit predicate. Within each physical group and corpus, uniformly reassign the group's labeled tail-word occurrences to every tail slot, separately for each word length. Sum the one-edit expectation over actual adjacent tail slots. For equal lengths sample two distinct occurrences without replacement. For differing lengths sample across the disjoint bins. Keep all adjacency denominators. Call this the group-pool expectation. Line concentration is E1367's line-inventory expectation minus the group-pool expectation. Exact adjacent allocation beyond the line pool is outside the decision.

Require at least ten groups and 1,000 tail edges in groups with cohort variation for each of group pool and line concentration, in both views. For each metric compute equal-group events per 1,000 edges and its finite central 95% cohort envelope. A deficit requires both manuscript estimates above their upper reference bounds and gaps greater than one per 1,000 from their medians. Label the contribution as within the registered reference if both are inside and both gaps are at most one. Retain under, over and unresolved outcomes for each separately. Report a diagnostic exact decomposition of every group-pool gap into word-form probabilities, length-slot weights and cells lacking comparable donors. Use the average of actual and sampled weights in the probability component, and the average of their probabilities in the weight component. This diagnostic distinguishes geometry and vocabulary in any group-pool result. No claim of equivalence or causal mechanism.

## Exposure and verification

Use a new endpoint on the same 392 derived TRAIN frame and saved cohort files as E1367, plus its phase-matched numeric output for conservation. One pass per file per phase. Verify group and fold identity, original line and cohort totals, local composition and exact E1367 line-inventory counts before the new comparison. Producer uses masked substitutions and deduplicated deletions. Auditor enumerates substitutions from the observed bin alphabet and checks distinct deletions with a separate method. Source-free controls verify against exhaustive labeled pair draws. Retain exact group summaries and no spelling output. Hard cap 300 seconds per phase and 32 MiB combined output. Preserve partials and retire unused passes after failure. No generation, fit, old verifier replay, raw/protected text, image, retrieval or page reading.
