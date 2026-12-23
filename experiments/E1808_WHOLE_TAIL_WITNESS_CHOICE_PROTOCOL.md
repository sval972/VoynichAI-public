# E1808 — Can recorded whole-line choices erase the edit surplus?

## Decision and source

Use the [six-block decision](../reports/RESEARCH_REVIEW_20261108_WITNESS_EDIT_CONSTRAINTS.md).
E1794 selects entirely agreed tails. E1807 admits
disagreements at fixed matched slots. Here each common
strict locus may use either complete recorded tail, with
its own word count, boundaries, roles and spelling
classes. Unmatched positions inside a selected tail
can now contribute. Unpaired loci, readings absent from
both witnesses and mixtures within a tail remain outside
scope. The question is whether the edit excess can be
explained by choosing between recorded line tails.

Use one exact E008 derived TRAIN pass per phase. The exact
history lookup is UNKNOWN within coverage, reconciled with
E008, E1588, E1700, E1775, E1794 and E1807. No raw, image,
protected, outside source, other experiment payloads or
native retry. Use the common other-fold familiar stock and
both separately fitted E1775 marginal laws in literal EVA.
Do not adjust the marginals to the held readings.

## Cross-line ratio

Take every same-page pair of common strict lines. For each
of its four witness assignments, count cross-line pairs in
each shared role/class within the familiar stock. Calculate
the E1807 score with alpha equal to the independent edit
probability divided by one minus the independent exact
probability. The total contribution for that line pair is
one-edit count plus alpha times exact count minus alpha
times opportunity count, summed across cells. Every pure
exact-copy exposure gives zero expected score under the
specified fixed laws.

Within each physical group, the count of eligible pairs
can change with the choices. For each line pair record its
score and opportunity count under each of the four
assignments. To bound the group's total score per pair,
relax the choices to be independent across line pairs.
This includes every coherent whole-tail assignment.
For the lower bound solve for the ratio at which the sum
of the line-pair minima of score minus ratio times count
is zero. The upper bound uses the corresponding maxima.
Use exact fractions and verify the signed residual
certificates. Cap the finite ratio iteration at 64 steps.
Report both all-one-witness assignments as witnessed
examples. An open relaxation does not establish that a
coherent assignment can reach zero.

Retain a group in the primary summary only if summing the
per-line-pair minimum opportunity counts guarantees a
positive denominator. Record removed groups. A degenerate
independent cell with exact probability one and positive
opportunities makes the result unassessable. Require 20
retained groups, 10,000 guaranteed opportunities, 20
discordant common tails, and 1,000 guaranteed opportunities
from line pairs touching a discordant tail. Equal-weight
physical groups. Excess requires the lower bound above
.005 in full and every single-group deletion and a positive
lower endpoint of 2,000 group draws in both laws. Apply
the mirror rule for deficit. Use seeds 1808000 and 1808001.
Otherwise unresolved or unassessable. The group ranges
condition on the supplied folds and fixed fits.

## Qualification and limits

Verify exact minimum and maximum against exhaustive
assignment on small examples with changing counts. Check
zero-denominator refusal, independent line-pair arithmetic,
both observed witness assignments and both full invented
phases. Budget 180 seconds and 512 MiB per phase, under
16 MiB of output with fold checkpoints. This test uses
recorded word breaks and bounds one fixed family. It does
not establish physical signs, a language or meaning.
