# E1641 — Raw count agreement within a line at fixed page palette

## Exact input and assignments

Use the pinned E008 strict derived TRAIN conversion once
per phase. The checksum lookup is UNKNOWN. E008, E1621
and E1633 document the exact lineage and previous use.
Original scopes remain closed. Keep both EVA witnesses
separate. No protected, raw, image, outside access or
earlier outcome payload.

Use E1633's exact maximal i/e run projection and complete
visible remainder, with each raw count kept uncapped.
Omit actual manuscript word one. For each sign a cell
consists of the exact page, visible shell and shape
(recorded word role, run place and visible size). All slots
and identities are fixed. The complete raw count multiset
from that cell stays on its exact page and is assigned
uniformly among the slots without replacement. Thus all
other spelling in the word and each page's palette are
given. The line-wide total of typed signs is allowed to
change. Recorded word roles do not determine physical line
capacity.

Count agreeing raw lengths across every pair of distinct
word positions within the same line and cell. Include a
pair if its exact conditional agreement probability lies
strictly between zero and one. The probability is
sum_k n_k*(n_k-1)/(N*(N-1)). Preserve immobile and no-pair
cells with full opportunity counts. This is a randomization
test of the declared page palette, not a forecast of
unobserved counts or physical chronology.

## Decision

Require 40 mobile pairs, 12 mobile cells and 10 physical
groups per view per sign. If either view fails, retain
that sign's exact support and pair accounting and score
neither view for it. On support, compare group-balanced
observed minus expected agreement per mobile pair.
Use 2,000 fixed whole-group draws at 1641100+10*view index
+sign index. Use 199 complete assignments with seed
1641000+10*view index+sign index, preserving assignment
digests for mobile cells and exact rational rates. The
reference keeps every cell margin and exactly the same
pairs. Cells outside the scoring support stay unchanged.

Positive retention requires a gain >.05, a lower range
endpoint >1e-10 and no reassignment at or above the
observed score in both views. Negative retention reverses
these inequalities. If both group ranges stay in (-.05,.05),
record small at this scope. Otherwise unresolved. Report i
and e separately. Line-level spelling, local lexical choice,
line length or transcription practice can create retention.
A null result leaves other grouping and contexts open.
No threshold, cell, source or one-view rescue.

Use exhaustive small palette checks, distinct producer and
auditor counting, full group means, exact tied ranks, actual
gzip JSON Lines and complete candidate retention. Expected
under 30 s per phase. Hard caps 180 s, 512 MiB, 16 MiB final
and 4 MiB progress. Two exact TRAIN passes. Preserve first
failures, retire unused passes and never retry.
