_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1964 - Matched target repeats and witness donor coverage

## Question and competing predictions

E1963 finds that donor-absent exact repeats are above the capacity
of the independent mixture family in ZL and unresolved in IT.
The strict views offer different donor scopes. Additional admitted
IT donor loci could account for part of the discrepancy. Other
possibilities include alternate readings at shared donor loci,
different target composition, and different prediction baselines.
This test holds the literal target spelling and location fixed and
compares donor visibility. The coverage prediction is that IT
makes more of those exact repeats donor-visible, with a larger
net contribution from exclusively admitted donor loci than
from donor loci present in both witness scopes.

## Frozen source

One producer and one auditor pass of the established E008 strict
typed TRAIN archive, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Literal history UNKNOWN_IN_INDEX_COVERAGE, reconciled with E008,
E1764 and E1955/E1962/E1963. Old exact access remains closed.
Both witnesses use their own typed words and page dispositions.
No raw source, compiled grammar, outside material, images,
alternate witnesses or protected read.

## Matched target and separate donor scopes

Reconstruct each witness's full E1963 original literal page and
parity frame. Absent or parity-ineligible pages retain each witness's
original status and do not enter the primary analysis. For both
witnesses each scored parity must initially have at least two lines
and donor lines come exclusively from the opposite parity. The
target line must have the same literal locus and the identical entire
token sequence in both sources, avoiding position correspondence
based merely on token count. Restrict its target words to identities
familiar in both other-fold vocabularies, built separately. Preserve
original index and both target receipts. Require distinct target
lines for a pair, and include all widths in its denominator.

For each repeat identity in this exact matched target cohort, ask
independently whether it occurs in ZL donor lines and IT donor lines.
Neither witness receives donors from the other. The jointly familiar
target restriction makes donor membership of any observed repeated
identity comparable. Classify no donor, both donors, or a donor only
in one witness. The witness-only groups split into coverage of an
exclusively admitted typed donor locus, and occurrence at any shared
literal donor locus. The shared class has precedence if both
exclusive and shared loci contain it. A shared locus can have
different segmentation or spelling. The classes refer to typing
and exact strings, without resolving physical or editorial cause.

## Decision

Require at least 200 matched distinct-line same-width target pairs
in at least 25 physical groups where a jointly familiar form of that
width differs in donor visibility. Count these opportunities before
using their actual repeat identity. Use all matched target pairs in
rates and keep all groups with nonzero denominator. Equal-weight
groups, 2,000 individual resamples with fixed seeds 1964000–1964003.

The main rate is IT-visible-only repeats minus ZL-visible-only
repeats per thousand matched pairs. Practical threshold ±1 at the
point and every deletion, positive lower or negative upper 95%
endpoint in the corresponding direction. Equivalence requires
the full point, deletion and range inside ±1. Decompose the rate
into exclusive-locus and shared-locus terms. Compare exclusive
minus shared with threshold ±.5 and the same deletion and range
rule. A positive total and positive difference classify IT_COVERAGE.
Opposite signs classify IT_SHARED_LOCUS. Apply the corresponding
symmetric rule in the other direction. If the total passes without
a dominant component, report the direction as UNATTRIBUTED.
If it cannot be resolved report EQUIVALENT, OPEN or UNASSESSABLE
according to the registered tests. The matched cohort may differ
from the full witness panels, and this comparison does not rerun
their probability bounds or decide what caused all of their gap.

## Verification and execution

Two complete invented phases must recover planted exclusive-locus
coverage and agree on exact cross-line counts. Require explicit
shared-locus, both-visible and neither-visible classification checks.
Audit the separate original literal page/parity records against
240 seconds, 512 MiB, 4 MiB result and 1 MiB progress. Checkpoint
every physical group. Preserve the source journals and original
partials. Retire unused passes after failure, without retry or backfill.
