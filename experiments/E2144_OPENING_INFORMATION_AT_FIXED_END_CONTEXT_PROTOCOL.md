# E2144. Can the opening help choose the ending at the same nearby context?

## Scientific decision

A local law for choosing a word's last sign can depend on
three signs immediately before it and its fixed width and
line role. A word-level law can also use its opening, even
when this is beyond the recent three signs. Test both on
the placement of two recorded final signs. Both choices
retain the same last-sign inventory, the same fixed
partial words and the same original layout. A model
using the first sign must improve forecast beyond the
three-sign model and equal odds in both transcriptions.
If the improvement is equivalent or negative and three
signs beat equal odds in both views, prefer the shorter
law for this comparison. Keep mixed and unsupported
outcomes distinct.

## Inputs

One producer and one auditor pass on strict original
derived E008 TRAIN `results/E008/v1/converted_loci.jsonl.gz`,
SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Reuse E2142's complete original line and join exclusions,
5,000/12,676 noninitial slots and five whole physical-group
folds in ZL and IT separately. No source normalization or
alternate witness merge. Use typed codepoints without
changing converted documented grouping. A candidate ending
is a typed string. No claim of a physical glyph operation
or canonical resegmentation follows.

Literal E008 lookup.
Manual reconciliation includes E1378, E2062, E2105,
E2119, E2139 and E2142. Their earlier exact passes remain
closed. The lookup miss establishes no independence or
freshness. No E013, raw, image, network or protected file
is opened. The established strict parser mechanically
checks the same E008 archive. It supplies only admitted
TRAIN material to the models and assessment.

## Binary assignment and comparators

Group observed words of width at least five on the same
literal page with identical original noninitial role, width
and penultimate two signs. That context is the two signs
immediately before the final typed sign. For every
unordered original occurrence pair in the cell, require
both initials and both final signs to be distinct. Score
each roster pair exactly once. The two options are their
actual endings or their final signs exchanged. No regular
or irregular word is excluded for how a model scores it.
The original final signs and their common inventory are
kept. Other signs, the observed widths, roles and layout
stay fixed. Since the width is at least five, the first
sign is outside even the three-sign end context.

Fit last-sign probabilities only from other physical folds
of the same view, on actual noninitial words of width at
least five. Use a one-pseudo-observation uniform alphabet
background spanning the typed support. Pool all fitting
last signs. Back off a `role × width` row to this pool,
and the exact `role × width × last-two` row to that row.
Use 20 prior counts for each context row. THREE employs
the additional preceding sign and OPENING instead employs
the first sign, each with TWO as its prior. The matched
branches use the same possible sizes and smoothing. The
last law, THREE_PLUS_OPENING, uses both exact keys and
backs off to the equal mixture of the THREE and OPENING
rows, again with 20 prior counts. All rows are normalized
conditional probabilities for the sign ending a word
at that known width and role. The candidate-specific
fitting-known flag is not used in these fits.

For each law multiply the two candidate words' final-sign
probabilities, given their fixed first parts. Normalize
those products over the actual and crossed assignment.
FAIR gives each assignment one half. TWO is exactly tied
because the two words have identical features for it.
THREE also ties exactly when the third sign matches.
Qualify both identities and independent enumeration.
The producer forms count rows in one sweep and scores
rational products. The auditor rebuilds counts by sorted
grouping and normalizes with separate log-domain arithmetic,
checked against the exact product ratio.

## Gates and interpretation

FULL requires 120 assignments in 18 physical groups.
SAME_THREE is the exact tie companion and needs 80/15.
STOCK_MATCHED holds the count of known candidate whole
words identical between the two assignments, 100/15.
MARKER_MATCHED holds both literal initial-q and final-y
states identical across the actual words, 100/15. With
distinct starts and ends, both tested words then lack
these designated markers. ALL_UNFAMILIAR requires all four
proposed full words absent in fitting stock, 60/12.
Companions cannot rescue the joint primary.

Use equal physical group means, existing 2,000 paired
draws, every group deletion and the .02-bit rule. Seeds
2144000 plus 1,000 per view, 100 per panel and the contrast
index. Contrasts in order are THREE_PLUS_OPENING over
THREE and over FAIR, THREE over FAIR, OPENING over THREE
and over FAIR, and THREE_PLUS_OPENING over OPENING.
The first three define the primary verdict in FULL.
Complete score levels and each roster's support remain
available. Overlapping pairs and repeats stay in their
same group. The fixed score ranges do not include
model or case-selection uncertainty. The two related
readings do not provide independent confirmation.
The result bears on information for a conditional task,
not the historical origin of either sign.

Qualify normalized table rows, exact binary complements,
pair orientation, local ties, a full-size positive control,
an empty support control and both complete owned paths.
Run 84 targeted regressions. Use local CPU, up to 240
seconds and 768 MiB per phase, up to 1 MiB progress and
8 MiB encoded result. Checkpoint per fit and physical
group. Both exact source passes close after the run.
If a source phase starts and fails, preserve the original
partial and retire any unopened pass. No rerun or backfill.
