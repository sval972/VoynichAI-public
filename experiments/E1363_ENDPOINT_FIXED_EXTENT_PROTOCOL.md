# E1363 — Fix run endpoints before comparing local extent

Cycle 58 block 3. Register before the numeric archive passes.

## Decision

Select endpoint-conditioned order versus exchangeable interiors on the full separate E1361 populations. Fixed endpoints can account for the apparent smoothness if length is mainly tied to terminal roles. A remaining gain supports order structure beyond the mere placement of the two observed endpoints. E1115 used word counts and fixed annotated slots inside blocks, E1361 used all line positions, and E1362 matched witness coverage. No earlier conclusion changes. Park further witness subsets and physical-wrap acquisition for this block.

## Comparison

Keep the first and last lines of each conservative run in their original positions and uniformly permute the labeled interior lines. No glyphs, lengths, run identities or spacing policies change. Compute the expected sum of adjacent absolute length differences including the two endpoint links. For m interior lines, the expected endpoint contribution is the average distance from the first to an interior line plus the corresponding average from the last. The expected interior contribution is twice the sum of unordered interior pair distances divided by m. Runs with at most two lines retain their original sum. This is a numerical endpoint comparison, since verified runs can be truncated by gaps or eligibility and need not be paragraphs.

In the same run ledger decompose the original E1361 contrast into the difference between fully shuffled and endpoint-fixed references and the difference between endpoint-fixed and observed order. Also report the endpoint-fixed interior-only sum contribution, using the same all-links denominator, to distinguish order of interior neighbors from their attachments to endpoints. This is descriptive, without a separate decision threshold.

Require at least 40 links in at least 10 groups from runs with two or more distinct interior lengths and at least two interior positions, in both views. Otherwise report support only. Retain all original runs and groups, including zeros, with the same linked-group denominator as E1361. Average group-level glyphs per link equally and use 2,000 paired group bootstrap draws per view, seeds 1363000 and 1363001. RESIDUAL_LOCAL_SIMILARITY requires both residual means >.5 glyph per link and both lower endpoints above zero. Mirror for RESIDUAL_LOCAL_ALTERNATION. RESIDUAL_SMALL requires both ranges contained in [−.5,.5]. Otherwise UNRESOLVED. Keep the original E1361 comparison closed regardless of this outcome.

## Exposure and audit

One pass on the corresponding E1361 numeric result per phase, bound to its receipt digest. Verify original exact run contributions and group summary. Producer uses direct pairs and auditor sorted prefix sums, both checked with exhaustive labeled interior permutations on invented examples. Audit verifies exact decomposition, short runs and bootstrap. Cap each phase at 60 seconds and 4 MiB per decoded input or output. Preserve failures and retire unused slots on error. No raw or protected text, new fits, generated manuscript lines, retrieval, page reading, images or old verifier runs.
