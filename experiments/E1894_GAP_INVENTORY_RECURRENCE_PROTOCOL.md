# E1894 - Familiar spellings across gaps under fixed page and line inventories

## Decision

The E1893 adjacent chain stops at unfamiliar words. It cannot
transmit a spelling preference between familiar words on opposite
sides of such a gap. Its shared-line alternative forecasts better
and partly improves distant rates, but both models leave the actual
page vocabulary unexplained. E1894 tests whether related familiar
words across gaps still occur together more often than expected if
the available page inventory is allocated independently of lines.
A second reference also fixes the words on each line. If that
reference accounts for the excess, the composition of line
inventories can explain the conditional pattern. A remaining
residual implicates allocation within a line or other omitted
structure, with no specific historical interpretation.

E1786 tested within- versus cross-line distribution at fixed page
inventory using another aligned cohort, and E1787 held the line
stock for adjacent slots. E1458 treated selected nonadjacent
length variants. E1287-88 looked at two short distances. Here
the focal pairs span an actual unfamiliar slot, retain their
full strict indices, and use exact role and width on the same
familiar cohort as E1893. Use its other distant pairs and the
adjacent pairs for descriptive checks.

## Roles and evidence

One new producer and one new auditor pass of the E008 derived
TRAIN archive, SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
The bounded hash lookup yields UNKNOWN. Reconcile with exact
E008 source history, E1458, E1786-87 and E1889–93. The prior
passes remain closed. No raw, protected, historical, image or
external source access. No retry. Verify held geometry and
adjacent/distant pair totals against E1893 at closure.

Use the strict noninitial EVA records and exact outside-fold
literal familiarity, separately in the two transcriptions.
Every unordered pair of familiar slots on the same line enters
one of three disjoint panels. GAP means at least one intervening
unfamiliar word. UNINTERRUPTED means nonconsecutive slots with
familiar words throughout. ADJACENT means consecutive original
slot indices. Indices and manuscript groups stay fixed.

## Comparison and decision

PAGE permutes the familiar word occurrences of each page among
slots of that page with the same original width and line role.
LINE applies the same rule within each line. These references
receive actual inventories. They keep every unfamiliar slot and
each familiar slot's location, width and role. At each pair,
calculate exact probability under the two references, using
sampling without replacement for distinct slots in a common
cell and independent choices in different cells. Count one edit
as one insertion, deletion or substitution and exclude equality.

Give physical groups equal weight and retain degenerate cells.
Demand 200 pairs and 20 physical groups in each reading's GAP
panel. Reconstruct expectations using labeled occurrences in
the audit. Compute the upper-tail rank from 499 independent
PAGE permutations at the fixed gaps. Use 2,000 group resamples
and all one-group deletions. Fix permutation seeds 1894000 and
1894100, and group seeds 1894100 and 1894200 plus metric offsets.

Assess each of two named events separately. A PAGE rejection
requires observed minus expected greater than .005 at the point
and all deletions, positive group interval, and upper-tail
rank at most .01 in both related transcriptions. Describe
LINE as covering that event only if the residual point,
all deletions and the whole group interval lie within .005
in both readings. A negative or open result leaves the
corresponding alternative unresolved. Exact inventory effects
give conditional evidence and cannot forecast unknown page
or line vocabularies. Report the two other panels without a
second opportunity to pass the primary test.

Verify original gaps, duplicated occurrences, same-cell and
independent-cell probabilities, and both full-size invented
paths. Expect under 120 seconds per phase, hard 300 seconds,
512 MiB and 16 MiB output. Checkpoint each view's expectations
and draws, with budget checks during the repetitions.
