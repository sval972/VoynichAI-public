_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2027 — Can a single surface insertion locate a documented abbreviation edit?

## Source and scope

Use only the paired E013 derived archive at
`data/processed/E013/v1/aligned_records.jsonl.gz`,
SHA256 `3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d`.
edition 0.9.9, Karl Gunnar Johansson, Menota, CC BY-SA
4.0. Literal history lookup is UNKNOWN_IN_INDEX_COVERAGE.
Reconcile the identity and scopes of E013, E1200, E1218,
E1973 and E2024. No original OCR, images, transcription,
other source or protected role. Existing exact phases stay
closed. Use all records and verify dispositions against
59,158 accepted, 4,068 excluded, 21,275 marked changed
and 37,883 unchanged. No line-completeness or raw word
oracle beyond the accepted E013 aligned alternatives.
Keep each original page event and record order and identity.
Reconstruct both readings from their outside chunks and
paired markers before assessing any accepted change.

## Exact recorded sites

The short reading is the accepted facsimile string. The
long reading is the accepted expanded reading only when
its codepoint count is one greater. Define surface sites
as every position that can be deleted in the long reading
to yield the short reading. Preserve all resulting positions
when repeats make the edit ambiguous. Use exact Unicode
codepoints, including literal combining and private-use
signs. If the count discrepancy differs from one or all
positions fail, retain a separate disposition.

A pure marked insertion requires exactly one changed
marker span. Rebuild the full expanded offsets from the
outside chunks and spans. Within the changed span retain
every position whose deletion gives precisely the archived
abbreviated string of that span. Project the position back
into the complete long reading. These are the marked sites.
Require this set to be a subset of the surface sites.
If the whole spelling admits deletion but no such marked
positions exist, keep it as surface-only. This strict rule
tests one insertion amid identical remaining text. Cases
with several changed markers, more than one unit added,
or replaced symbols remain represented without guessed
locations. The editorial spans constrain compatible operations
without certifying their exact pen stroke or grapheme role.

An edge is the first or last stored long-reading codepoint.
Jointly preserve first eligible, last eligible, both and
neither. For pure marked insertions whose full spellings
also admit a surface edge, count whether the mark permits
at least one edge, which candidate sides are unsupported,
and whether every edge allowed by the full spelling is
outside the admissible marked sites. The last endpoint
is the primary localization error, so a surface edge with
an actual marker elsewhere cannot be mistaken for a secure
edge operation. Also report how often several possible
positions yield the same direct pair, and coverage on the
whole marked-change denominator.

## Evidence rules

Give original page events equal weight. Primary coverage
is the mean across pages with marked changes of the share
described by one marked insertion anywhere. Distinguish
a majority from a minority using .50 as the practical
decision point. Require at least 100 changed records on
25 page events and all 2,000 resampling and deletion
criteria. A minority is declared if point, all deletions
and upper interval are below .50, majority if the reverse
for .50, otherwise OPEN. Weighted and pooled denominators
are reported separately. For primary site uncertainty
require 100 pure marked insertions with a surface edge
on 25 page events. Give its edge error share equal page
weight. Require mean and deletions above .01 and lower
interval above zero to establish material edge error.
Require all point, range and deletions strictly below .01
for practical low error. Other results OPEN. If support is
insufficient do not use the error score to select a cause.
Retain descriptive counts for all strata. Use resampling
seeds 2027000 and 2027001 and 2,000 whole original page
draws each, with all deletions. No general language result.

## Qualification and resources

Reuse validated E1981/E2024 marker reconstruction.
Produce the list of whole-word and local-span deletions
by intersecting the reachable prefix and suffix bounds.
The auditor explicitly deletes each position and compares
the reconstructed word and annotated span. Qualify known
exact leading and interior edits, repeated boundary alias,
surface-only cross-span replacement, true distinct
positions, and a source-free coverage miss. Use two
complete invented paths with original identities.
Freeze exact source scope and numerical protocol before
execution. Cap local CPU at 180 seconds and 512 MiB per
phase, decoded result at 4 MiB and progress at 1 MiB.
Checkpoint source progress and each completed page.
Preserve partials and retire remaining phases if one fails.
No native retry. Final verification uses new output only.
