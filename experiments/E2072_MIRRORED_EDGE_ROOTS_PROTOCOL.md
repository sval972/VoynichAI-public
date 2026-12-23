# E2072 — Mirror copy edits at word beginnings and endings

## Source and graph

Use the exact E008 strict TRAIN archive named in the registration.
Preserve ZL and IT and the typed and canonical units independently.
Keep original complete word positions and literal pages. Original
recorded line offsets and slot indices define each type's first
appearance in a page. The copier has the complete observed page
inventory for consideration as an oracle, but donors can only be used
once they occur under the tested order. Both models start each page
without a donor stock. No hidden intermediates.

ENDING can remove any zero to two units at the end of a donor and
write any zero to two units at that end. Between distinct types a and b,
the two retained prefixes must be literally identical. Equivalently,
their common prefix must contain at least max(length(a)−2,length(b)−2,0)
units. If the required length exceeds either word's width, reject.
BEGINNING applies the same edit to reversed units, preserving the
corresponding suffix. Exact reuse is free and distinct-form graph
edges exclude equality. Allow empty shared material on very short
forms as part of this generous rule.

MATCHED_SHAPE evaluates only edges for which typed width, canonical
width, a literal initial q indicator, and a literal final y indicator
are identical. The observed type and line rosters stay the same for
both rivals. RELAXED drops all four restrictions and preserves the
same zero-to-two-unit rule. These abstractions are symmetric and do
not assume the author's unobserved mutation code, section pool or
reset behavior. A local page minimum does not test the full generator.

## Decision

Reuse the exact minimum root calculation from E2067. Fixed word
order requires one independent start for each type with no admissible
earlier donor. Arbitrary page order requires one per connected
component. Retain fixed first-appearance-line minima as a description.
Count exact root disagreement, roots required even when either edit
is allowed, and both individual sets of minima. The primary contrast
is ENDING minus BEGINNING fixed-order roots per type in MATCHED_SHAPE.
A positive result favors beginning changes in this exact comparison.
The arbitrary-order contrast and the difference between the two
order costs show whether a static graph advantage explains the
direction. Use the same contrasts in RELAXED as diagnostics.

Require 500 observed page types in 20 physical groups, plus 100
different fixed root dispositions in at least 12 groups. Pool
within groups and give groups equal weight. Apply the frozen
2,000 group-resampling range, every group deletion, and a practical
margin of .03. All four witness/map primary panels must agree on
a directional or equivalent decision. Preserve individual outcomes,
the all-types counts, and any sparse support. Adaptively reused
TRAIN and correlated readings cannot independently confirm meaning.

## Verification and resources

Audit indexed shared prefixes of the original and reversed words
with direct all-pair retained-material checks. Replay roots with
the independent graph traversal. Verify the exact subset relationship,
short forms, width-limited and mirrored examples, and complete
owned producer and auditor launches. Store per-page type counts,
root and edge proofs, and original source identities. One new
producer and auditor pass, each with 240 s and 768 MiB caps,
one MiB progress and four MiB encoded output. At any failure,
preserve the original and retire unused passes. No raw, image,
outside, protected or separately closed source access.
