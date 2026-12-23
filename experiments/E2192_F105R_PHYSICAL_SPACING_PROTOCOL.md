# E2192. Optional spaces and same-line physical gap controls on f105r

## Source admission and target selection

Use one new producer and one new auditor read of exact
derived E008 TRAIN
`results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Project only ZL f105r strict, uncertain-split and
uncertain-join records. Record other source rows without
token assessment. Pair by exact locus, source line span,
page, group, fold and identical unspaced typed string.
Require the original nested split/join offset masks.
No fit, scoring or reopening of an earlier exact pass.

List optional split-only offsets by original source
line index and offset, then retain exactly the first
eight. Include a seam even if controls are unavailable.
A consensus space control is a shared split/join cut
on that same line. A within-recorded-word control is
an internal typed offset admitted by neither cut mask.
Pick nearest to the optional seam, with lower offset
as the tie break, excluding any previously used control.
Each class has its own used set. Preserve missing controls.
All coordinates are initially codepoint bookkeeping and
need physical alignment before measurement.

Image source is only f105r Yale image 1006258 at
https://collections.library.yale.edu/iiif/2/1006258/full/full/0/default.jpg,
expected 2662 by 3771 pixels. [History and prior scopes](20261118_E2192_CANDIDATE_DECISION.md).
Allow two attempts at the exact URL only, each 30 seconds,
with no redirects. The second is conditional on a first
transport failure before any bytes or successful entity.
No HTTP-status retry, alternate image size, source page,
host or cached image substitution. Preserve raw bytes,
headers, errors, partials and SHA256. Source cap 8 MiB
and total package cap 32 MiB. Run received SHA history
and authored exact-hash review before pixel decode or
view. The map/folio metadata and source receipt must
agree. No source/manuscript protected data, raw
transcription, other image or external interaction.

## Physical reading and intervals

Both text-selection phases and comparison must pass
before image admission. Allow one full-page navigation
at width 1800, clearly marked as a navigation derivative.
Match each preselected source line using the recorded
full literal line context and visible order. Preserve
UNLOCATED or AMBIGUOUS row matches. At most eight
original-pixel full-row strips may be defined from
the navigation, each at most 240 source pixels high.
Choose strips only for selected target rows, never
a clearer substitute. All retained strips, source
coordinates and viewing events are journaled and
retired when the study closes. No OCR or generated
reconstruction supplies source evidence.

Measure target and controls from the same original
source row. Record conservative integer intervals
for the right edge of the left ink and the left
edge of the right ink at the body of their adjacent
visible sign components. If a glyph is connected,
obscured or cannot be assigned to the specified
typed offset, retain that status. No inferred
hidden strokes or alphabet interpretation enters
the measurement. Save the marked interval values,
source pixel strip and all uncertainty notes.
One primed observer provides these intervals.
An independent arithmetic program verifies interval
and comparison logic, with no claim of an independent
physical reading.

For each usable triple, the nonnegative horizontal
blank interval is derived from the two edge intervals
with the intervening-column convention. Compare
within the same row in original pixels, so there
is no cross-line scale estimate. Classify SPACE_LIKE
only if the target lower blank bound exceeds the
within-word control's upper bound and overlaps the
consensus-space interval. Classify WITHIN_WORD_LIKE
only if the target upper blank bound is below the
consensus-space lower bound and overlaps the
within-word interval. Other cases are OVERLAP_OR_OPEN.
Connected, missing or ambiguous alignments are
unassessable for this comparison.

All eight cases remain. At least six measured
target-control triples are required for a panel
description. A mixture of clear classes constrains
the claim that every optional seam looks like the
same reference class. Overlapping intervals leave
it unresolved. These comparisons concern ink
spacing and transcribed control labels. They do
not establish intended wordhood, an alphabet,
reading, language or a universal space threshold.

## Qualification and closure

Qualify nested masks, exact source identity, stable
first-eight ordering, unique nearest controls,
no silent missing target, and dual invented
selection paths. Check coordinate containment,
pixel-interval arithmetic, connected/unknown
refusal and opposite known comparison classes.
Qualify resource and exact-URL request guards
and source-derived crop geometry using invented
images only. Run the 84 shared checks.

Freeze this complete packet and code before either
source read or retrieval. Both exact text passes
are consumed on their first attempted admission.
Preserve failed originals and retire untouched
passes if selection fails. Do not alter controls,
readings, thresholds, observer status or budgets
after image outcomes. If this single page cannot
support the observation, close it and continue
another justified route.
