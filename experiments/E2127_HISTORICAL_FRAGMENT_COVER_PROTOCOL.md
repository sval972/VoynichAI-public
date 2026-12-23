_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2127 — Minimum fragment compatibility in a documented same-width expansion

## Source and intervention

records, Karl Gunnar Johansson, Menota v0.9.9,
CC BY-SA 4.0. Reuse E2099's admitted line-event
roster. Each line has all records accepted and at
least four original words. Keep original recorded
word events in source order and drop the first
word. Keep each accepted codepoint intact. The
divisions come from the edition's word records.
They are distinct from an image-based finding of
physical spaces. No E013 separate run archive or
raw TEI is read.

The written form uses the exact facs string. The
after form uses the documented dipl string only
when the complete word's codepoint width is
unchanged. Leave width-changing forms written.
Keep all admitted noninitial roles, including
SECOND and LAST. The resulting paired tails
have the same actual cut mask, total width and
width at every word slot. Assert original roster
and untreated controls.

## Fitted fragments and complete compatibility

Use five original page-event rotations by stable
page hash as in E2118. On each fitting set use
only marked changed INTERIOR words from the
admitted complete line events. Recover exact
facs and dipl span texts after the original
E2056 two-path reconstruction checks. For each
span that changes retain its exact written and
expanded strings of at least two codepoints as
allowed fragments. Use all changed span widths
for the palette, including from words whose
length-changing transformations are not applied
to the held intervention. No held span enters
the palette. Add a universal one-literal-codepoint
fallback, including a sign absent from fit.
No normalization, source retokenization, alphabet
merging or fitted fragment weights.

For each version concatenate the historical tail
and calculate its minimum number of fragments G.
Force each recorded cut by minimizing separately
in each actual word and adding the counts. Any
excess over G means the complete recorded mask
cannot occur in a minimum cover. Both versions
use exactly the same off-fold palette. Compare
the incompatibility indicators of the before and
after forms and retain exact absolute counts.
Also report summed excess fragments and total
codepoints saved by shortest covers, to show
whether non-singleton fragments actually apply.

## Frozen decision

Primary EDITED_TAILS contains all paired tails
with at least one applied same-width edit.
UNCHANGED_TAILS is the paired zero-impact
control. Each needs at least 200 tails in 25
page events. An empty multi-sign palette in any
fit is insufficient fragment support. Use equal
page-event means of after incompatibility minus
before incompatibility per tail, .02 margin at
the point and every deletion, 2,000 paired group
ranges and the established numerical guard.
Seeds 2127000 and 2127100. Report positive,
negative, equivalent, open or unassessable.
The absolute incompatibility rate on either
version is a separate specific historical
calibration. No interpretation of language in
Voynich follows from a matched-rate result.

## Verification and close

One new producer read and one independent
auditor read of the same exact E013 aligned
archive. History check and authored closures
reconciled before registration. Preserve original
source identities and paired edit spans unchanged.
Check exact line matching, length copies, full
word mask accounting and independent minimum
covers with forward and backward recurrences.
Both complete invented paths include a real
edit that changes admissibility at an unchanged
word cut, plus inactive controls and excluded
line events. Run the 84 targeted regressions.

Cap 240 seconds and 768 MiB per phase, 1 MiB
checkpoint and 4 MiB encoded result. Checkpoint
after each physical page event. On failure
retain any incomplete artifacts and close or
TEI, protected, image or new outside access.
