# E1370 — Edge and interior substitutions among same-line relatives

Cycle 59 block 5. Freeze before derived TRAIN frame passes.

## Decision

Test whether the within-line concentration found by E1368 favors edge substitutions after controlling the exact anchor's group vocabulary and each alternative's prevalence. E1284 instead used adjacent words, a directed donor, and a fitted stopped-word distribution over every alphabet substitution. E1298 compared earlier-page first versus last variants, and E1369's two-neighbor triads remain closed at their support failure. This is an unordered co-occurrence question, not a reduced support gate for triads. Park another directed edit model and another triad panel.

## Conditional laws

Use E1165 strict TRAIN EVA. Omit first words, and represent each line by its distinct tail word types. Every anchor type of length at least three on a line supplies a case for each distinct same-line neighbor differing by one substitution. Use both anchor orientations symmetrically, keeping all dependent cases in their physical group. Use the first and last glyph as edges and the remaining glyphs as interior. Exclude indels and equality.

For the exact anchor, give each of its available one-substitution relatives in the physical group's tail vocabulary weight equal to the number of lines on which it occurs, counting at most once per line. The BASE probability for an edge is the fraction of the weight at edges. This reference corresponds to a prevalence-weighted choice among eligible relatives and uses the original group, including the target line. EDGE doubles those odds and INNER halves them. Neither changes the conditional law within an edge category. Compare proper Bernoulli scores on the same observed events. The laws describe where on-line co-occurring variants differ. They do not assign a copying direction or infer a linguistic affix.

An anchor is informative when both categories have positive weight. Preserve all case and group counts, including deterministic cases. Require at least 60 informative directed cases in 12 groups, with at least 12 of each observed outcome across at least six groups each, in both witnesses. On gate failure report support only. Compare equal-group means with 2,000 paired group draws and seeds 1370000/1. EDGE_WINS requires EDGE versus BASE and EDGE versus INNER >.02 bits per case with positive lower bounds in both views. Mirror for INNER_WINS. Otherwise UNRESOLVED. Report observed minus expected edge rates and deterministic counts. No post hoc alphabet, prevalence rule, scope or margin changes.

## Exposure and audit

Use the two exact E1165 frames, one verified pass each per phase, previously bound in E1369. Reuse its two independent neighbor indices. Check source identities, group membership, exact event equivalence and group-level probabilities with source-free fixtures. The auditor uses a direct line scan for prevalence and computes odds through integer weight totals. Retain numeric counts and source identities, no words. Cap each phase at 60 seconds and combined output at 8 MiB. Preserve original partials and retire unused passes after failure. No raw, protected, external, images, retrieval, page reading, fitting or prior verifier replay.
