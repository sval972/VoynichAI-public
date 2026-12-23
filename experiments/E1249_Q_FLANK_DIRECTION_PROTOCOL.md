# E1249 — Joint preceding and following q predictors at fixed margins

4 November 2026. Cycle 35 block 5. Use the E1248 ZL EVA and IT EVA
producer ledgers once in the producer phase and the corresponding auditor
ledgers once in the auditor phase. E1248 closure binds all four identities
and records their earlier adaptive TRAIN exposures. The two history
lookups miss the bounded index. No E1165 reread, no old analysis scope
replay, and no raw, image, other view, protected or external source.

Keep E1248's exact line and page/base/role margins and its 50,000
assignment-bound rule. Project line identities, slot order, q flags,
preceding-y flags and stripped spelling cells. Every nonterminal
target gets a following-y flag from the immediately next word's
last unit. Verify consecutive order, within-line identity and the
next row's preceding-y flag against the current word's last unit.
An empty stripped base remains outside the graph, while its observed
word q can serve as a donor. Terminals remain in the allocation to
preserve margins, with zero flank contributions on both sides.
Keep all four nonterminal flank combinations without filtering.

For each feasible assignment let P count marked slots after y and F
count marked slots before a y-ending word. Compute the joint integer
counts by enumerating feasible choices from opposite sides of the
bipartite graph in the two phases. The normalized model weights per
assignment are FLAT = 1, PRECEDING = 2^P, FOLLOWING = 2^F and SHARED
= 2^(P+F). SHARED gives both flanks equal log-odds increments. It is
one fixed rival, with no claim to represent all symmetric mechanisms.
Use the inclusive tails of D = P−F under SHARED and Holm-adjust the
four witness-by-tail probabilities. To favor one direction, its
likelihood must strictly beat all three rivals and the corresponding
adjusted tail must be at most .05 in both transcriptions. Otherwise
UNRESOLVED. The two directions and all fixed likelihoods are retained.

Require at least 12 components with variable D and six physical groups
per transcription. Before aggregate scoring, retain all component
support, cap dispositions and observed scores. If either gate fails,
UNASSESSABLE_DIRECTION_SUPPORT with no aggregate scores. No rescue
by altering odds, eligibility, cap, cutoff, reference, or witness.
Constant-score terms cancel in normalized likelihood comparisons.
This is an adaptive TRAIN comparison of conditional predictors, with
no claim about physical writing direction or semantic function.

Freeze six source-free checks including direct enumeration, a positive
control, a negative control and JSON round trip at the actual script
entry. Reuse E1248's forced-edge and margin primitives. Forecast under
45 seconds and 16 MiB per phase, with caps of 300 seconds and 16 MiB
per output. Preserve original partials and retire unused passes on
failure. Start the auditor only after producer completion.
