_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2036 — Exact expanded identity of replacement relatives in known writing

## Fixed source and compared observations

Karl Gunnar Johansson, Menota, CC BY-SA 4.0. Exact archive
`data/processed/E013/v1/aligned_records.jsonl.gz` at SHA256
3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d.
One producer and one auditor read. Exact SHA history and authored
records preserve repeated use, exclusions, identity and previous
closed passes. No actual Voynich input, raw historical edition,
protected scope, older result body, image or network access.

Use the existing E1792 nonfirst E1774 paired selection. Both exact
literal codepoint widths must lie between five and twelve. Rebuild
published E1792 anchors of 20,050 positions in 123 page events,
1,606,493 cross-line pairs, and 3,833/3,402 ordinary one-edit pairs
in abbreviated/expanded words. Preserve each page-event and
line-event occurrence. Verify the whole E013 parser census and both
readings reconstructed from their annotated spans and common chunks.
Use unordered pairs of positions on distinct line events of each
page. Apply no familiar stock or later matching cap.

## Competing outcomes

Count each one-substitution, one-unit insertion/deletion and
replacement-only pair in the abbreviated form, with literal
codepoint widths. A replacement-only relation permits a single
contiguous one-for-two replacement with preserved outer strings,
and has no single-unit insertion/deletion route. Require the
shorter type to have at least two units. Preserve events even if
multiple sites fit. Each occurrence pair is counted once.

Store total hits, hits where either selected occurrence has a
documented expansion change, and the subset whose two expanded
spellings are exactly identical. The primary denominator includes
the abbreviated replacement-only hits where either occurrence
changed. If both expansions are literally equal, the written
forms could be variants of a common recorded spelling. If their
expansions differ, the relation connects distinct recorded forms.
This comparison includes any change-touching abbreviated hit and
does not select on what edit remains after expansion. Equal
expanded spelling itself neither resolves homographs nor
establishes intended meaning.

For comparison with INSERT, group on the same page event and
the same pair of written widths (shorter, longer). Use the
difference of the exact expanded-match proportions in each
shared positive-support cell, weighting by the smaller event
count there, then weight supported pages equally. Do not use
expanded identity or expanded lengths to construct the match.

## Decisions and audit

Require 100 change-touching replacement-only pairs across at least
20 page events for a primary decision. Give eligible page events
equal weight. A majority needs the mean, every one-page deletion
and the full range of 2,000 fixed-fit page resamples on one side
of .5. Otherwise use OPEN. The matched comparison needs 75
matched pairs across at least 15 page events. Use the same
resample method and all deletions with margin .05. Direction
requires mean and all deletions beyond the margin, and the
range on the same side of zero. Equivalence requires all these
quantities within the margin. Use seeds 2036000 and 2036001.
Missing support is UNASSESSABLE. The matched result cannot
rescue the primary decision.

Test a known same-expanded case and a known distinct-expanded
decoy, insertion versus replacement, unmatched and sparse cases,
both full invented source and finalization paths, and the real
producer completion receipt. Producer computes complete cross-line
counts from grouped vocabulary graphs. Auditor independently
classifies actual paired occurrences and literal relation sites.
Run relevant scientific regressions. Expected under 30 s per
local CPU phase, with 100 s and 768 MiB hard caps, 4 MiB decoded
result and 1 MiB progress per phase. Checkpoint each page. Preserve
any original partial and close exact passes after verification.
No native retry, scope growth or smaller support rescue.
