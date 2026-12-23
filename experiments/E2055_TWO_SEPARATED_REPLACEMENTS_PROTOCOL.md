# E2055 — Two separated one-for-two replacements

## Frozen data and geometry

Use one new producer and audit pass each on the original strict
derived E008 TRAIN file at SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
Literal known-SHA source-history lookup preceded registration.
UNKNOWN_IN_INDEX_COVERAGE is reconciled with E008, E1292–1304,
E1670–71, E2029, E2030, E2034, E2044 and E2053. Old passes remain
closed. Use no other result payload, raw transcription, images,
protected material or outside access.

Keep the full original E2034 literal-page parity frames, familiar
outside-fold words, original lines, indices and roles. Only different
original lines and roles in the same part form a pair. Reproduce
the 30,633 and 220,169 total opportunities. Keep the typed and canonical
maps and ZL/IT witnesses separate. Within each map score pairs where
the longer word has two more recorded units.

Let short word A of width n and long word B of width n+2 keep both
literal flank sequences and candidate internal strings intact.
Classify them in the following priority order.

1. A is an exact subsequence of B. Two additions suffice.
2. A minus exactly one original unit is a subsequence of B.
   At most one shorter unit need be removed, with arbitrary
   insertion positions.
3. Some single contiguous rewrite keeps identical flanks and
   consumes at most three original shorter units. Its emitted
   length is two more than its consumed length.
4. An exact two-site construction changes two individual shorter
   units to two each, with at least one unchanged unit between them.
   In each changed span the original unit appears in neither slot.
   Keep all unchanged positions and original sequence order.
5. Other geometry.

SEPARATED is class 4. Each such pair both needs at least two shorter
units removed under any ordered subsequence alignment and falls
outside every narrow contiguous alternative. Flank comparison uses
the longest identical prefix and suffix, capped to disallow overlap.
No preference for an alignment path can create a qualifying pair.
The independent auditor tests all possible constrained spans, computes
the full longest common subsequence and independently reconstructs
the words under both candidate one-for-two changes.

## Competing models and exact baseline

Condition on the actual word-occurrence stock for each role and exact
joint typed/canonical width, its slot layout and original lines within
the page part. Under independent uniform assignment inside each of
the two distinct role/width cells, a pair has the product word law
of those two stocks. The expected class count is the exact product-
stock count divided by all possible assignments, times the observed
number of different-line slot pairs. The same-line component of the
all-stock counts is subtracted when measuring cross-line observations.
Keep all five disjoint classes, whose observed and expected totals
must each equal the actual width+2 opportunities.

A restricted affected-pair law is a mixture of independent product
and an arbitrary coupling with those same two word marginals. The
affected coupling's entire support must be in classes 1–3. It gives
zero mass to class 4, so the mixture's class-4 mass cannot exceed
the independent product. This remains true under arbitrary activity
strength by pair/part, and serves as a necessary constraint on those
restricted single-change or low-removal models. A model supporting
two separated changed units can add class-4 probability. Other
context-sensitive or dependent processes can also do so. Pairwise
word laws are conditional and not a complete manuscript generator.

## Decision and execution

For each panel require 5,000 width+2 opportunities in at least 20
groups, and 50 observed SEPARATED events in at least 15 groups.
Compute the equal physical-group observed minus reference rate per
1,000 original width+2 opportunities, with part counts pooled inside
each group. Use ±1 per thousand, all group deletions and 2,000
fixed resamples, seed 2055000 with +100/+10 view/map offsets.
Positive and negative signs require mean and every deletion beyond
the signed margin and interval beyond zero. Equivalence stays
inside the margin. Require four matching outcomes for a joint
sign or equivalence. Other assessed combinations stay open, with
unassessable support separately recorded. All other class rates
are descriptive and cannot rescue a frozen gate failure.

Apply verified outward packing at width at most 10⁻¹² to per-group
statistics, preserving source-specific integer counts. Test
literal disjoint witness and all noneligible classes, exhaustive small
strings, and known positive, negative and equivalent outcomes. Use
both complete invented phases and 48 existing regressions. Expect
under a minute per local phase, 240 s and 768 MiB caps, 8 MiB
decoded results and a 1 MiB progress ledger. Checkpoint physical
groups. Preserve original failures, retire unused phases and perform
only output verification after completion. Original exposures and
closed scopes remain separate. No retry or threshold adjustment.
