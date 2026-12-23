# E1409 — Do c-bearing words cluster at fixed line inventory?

Cycle 67 block 4. Select local placement of the c signal isolated by
E1405–E1408. Independent placement within matched slots predicts
exchangeability after conditioning. A local grouping or reuse process
can produce extra neighboring c-bearing words, and an alternation
process can produce a deficit. E1335 tested exact word repeats.
E1394 tested fragment overlap and E1397 tested length order. Here the
outcome is adjacency of a specific binary spelling feature. Park the
closed shortening forecasts and acquisition without an independent
constraint.

Use phase-specific E1407 numeric words and E1403 full line lengths.
Preserve all identities, exclusions and exact word positions. Keep the
strict interior after removing the first two and last word. Divide this
interior into early and late halves with the early half the smaller
when odd. Treat one-character words as c-free, as they cannot contain
an eligible standalone c. The statistic counts adjacent pairs where
both words contain c, including the edge joining the halves.

Condition within each line on the number of c-bearing words at each
exact length in each half. Permute their binary flags uniformly among
the corresponding slots, independently across cells. Use exact joint
probabilities for up to four distinct slots to obtain expected pairs
and line variance. Keep all original edges in the denominator. Require
at least 40 lines with nonzero exact variance and at least 12 groups
with such lines per witness, before any aggregate residual. No weaker
conditioning fallback.

Use the observed minus expected pair count per 1,000 edges, equal
physical-group means, and 2,000 group resamples with seeds 1409000/1.
CLUSTER or SEPARATION requires both means beyond 20 in the same
direction and both ranges excluding zero. SMALL_RESIDUAL requires
both ranges within [−20,20]. Otherwise unresolved. This tests binary
slot exchangeability under the controls. It allows unmodeled local
word roles and vocabulary or spelling associations.

Four sealed derived TRAIN passes total. No text, original frames,
annotation, image, protected or external access. Producer uses
falling factorials and unordered edge pairs. Auditor uses combination
ratios and ordered edge pairs. Test exact moments against enumerated
owned lines, including shared endpoints and invariant counts. Cap at
90 seconds and 4 MiB per archive. Preserve original failure and
retire unused passes.
