# E1382 — Do previously unpaired relatives cluster on a line?

Cycle 62 block 2. Freeze before TRAIN frame passes.

## Decision

E1368 found excess availability of one-edit relatives within Voynich lines. Test whether this can be accounted for by literal pairs already seen together in fitting groups. A recurrence-only explanation at this scope predicts little concentration for pairs that never co-occurred off-fold. A productive or shared-context explanation can concentrate new combinations. E1291 uses earlier-page variant gains, E1369 studies three-word support and E1376 tests unfamiliar literal words. None stratifies a group-pool concentration reference by previous co-occurrence of the exact pair. Park E1381's failed historical audit and keep its scopes closed.

## Frozen population and reference

Use exact E1165 strict TRAIN EVA frames, drop the first word, keep all tail occurrences and original group folds. Consider every unordered equal-length pair of tail slots on a line. The relation is exactly one literal substitution. For each fold classify related word-type pairs as SEEN if both appeared together on any fitting tail, RECOMBINED if each type appeared off-fold but never together on one fitting tail, and UNFAMILIAR if at least one type was absent. These categories exhaust related pairs. Pair co-occurrence is unordered and is not required to be adjacent. Preserve frequency and type identity within each view.

Within each evaluation group, calculate the exact chance of a qualifying pair in each category by drawing two distinct labeled occurrences from that group's tail word pool at the same length, including the target line. Multiply by the actual number of same-length slots paired within each line. This conditional reference controls length opportunities and the group's available types. It does not give a generative prediction, exclude same-group copying or equate novel pairs with novel words.

Report observed minus expected in events per 1,000 original same-length tail pairs, equal group weight among groups with pair opportunities, retaining zero residuals. Require at least 1,000 same-length opportunities, at least 20 expected RECOMBINED events and at least 20 physical groups with positive RECOMBINED expectations in both views. On failure report support only. Primary is RECOMBINED. Use 2,000 paired group draws, seeds 1382000/1. RECOMBINED_CONCENTRATION requires both means >5 per 1,000 and both lower limits >0. Mirror for RECOMBINED_AVOIDANCE. SMALL_RECOMBINED_RESIDUAL requires both ranges within ±5. Otherwise UNRESOLVED. Report the other classes and total with exact accounting, including zero-opportunity identities. No post hoc adjacency, spelling or novelty redefinition.

## Access and verification

One pass on each exact E1165 TRAIN frame per phase, four total. Producer uses masked substitution indices and type multiplicities. Auditor verifies observed pairs by direct slot comparison, rebuilds related group alternatives independently, and subtracts fold presence from global pair indices. Verify on invented repeated, reversed and previously unpaired cases and check exact contributions. Keep numeric ledgers and no spelling outputs. Cap phases at 90 seconds and combined output at 8 MiB. Preserve original partials and retire unused passes after failure. No historical, raw, protected, image, retrieval, page-reading or old verifier replay.
