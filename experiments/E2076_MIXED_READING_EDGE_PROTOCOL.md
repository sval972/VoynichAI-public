# E2076 — A mirrored edge bound over independently chosen spellings

## Roster

Use one exact strict E008 derived TRAIN pass per
phase. Reproduce E2070's entire paired-line roster:
original shared locus, page and physical group,
identical slot counts and both original width vectors,
at least three eligible lines on a page, and original
source-order agreement. Use every original position
whose literal q-leading and y-trailing flags agree
in the two spellings. Record marker exclusions and the
original roster separately. Keep width and role fixed.
Both witnesses remain unmodified. Literal position
choices below form a robustness set, not a new witness.

## Finite optimization

Give each position either of its original spellings
independently. Use one unit map for the entire
retained page. A repeated position type can therefore
make different choices on different occurrences.
For each direction, form the same fixed-width
and fixed-marker family key as E2072. Count each
occupied family once. Minimize and maximize ENDING
minus BEGINNING root counts on this domain. Report
both whole-witness results on this identical support,
the mixed interval, and its relationship to the
whole-witness interval. A short spelling with at most
two units in a map has empty retained material for
both directions. Its matched shape contribution
cancels.

A family supplied under both alternatives of any one
position is fixed across all assignments. Remove those
keys from the uncertain objective. Build components of
positions sharing a remaining possible family in the
same direction. Distinct components have disjoint
remaining keys, so their minima and maxima add.
Enumerate exact local assignments for at most 18
binary positions per component. For a larger component
enclose its contribution conservatively by counting the
possible keys on each side, preserving the exception
and distinguishing loose bounds from exact values.
The producer uses group membership by possible key,
with distinct reachable family sets. The auditor forms
the interaction graph independently and enumerates
ordinary binary choice vectors on each small component.
Cross-check against exhaustive literal assignments on
small cases. No second graph or threshold chosen from
native results.

## Decisions

The four pure endpoints use a whole page in each
witness and map. For independent endpoints take the
smallest lower and largest upper bound from the two
unit maps per literal page. Pool proportions within
physical groups, then weight groups equally. Units
are per original retained position, which stays fixed
under all choices. Require 1,000 positions in 15
groups. For the separate differing-page analysis
require 600 positions, 12 pages in eight groups,
and 40 differing eligible positions. Retain both
endpoints and all group intervals and deletions.
Use a practical margin of .02. A BEGINNING_FLOOR
requires a positive mixed lower bound under the
registered group rule. ENDING_CEILING requires the
mixed upper bound to be negative by the symmetric
rule. Absolute equivalence requires both endpoint
tests equivalent. Keep other cases open. An exact
mixed minimum below zero and a positive pure minimum
on the same page is a mathematical example of
sensitivity in that scope. A loose negative bound
says nothing about existence of such a selection.

Qualify both successful full invented paths, direct
literal choice enumeration, shape invariance, proof
of the oversized-component bound, pure options inside
the mixed interval and a lowest case requiring mixed
spellings. Output-only actual verification. Two new
passes close. Hard limits 240 s and 768 MiB per phase,
one MiB progress and four MiB encoded result. Preserve
failure and partials, retire the unused phase, no
retry or scope change. No raw, external, image or
protected data. Correlated witnesses, selected TRAIN
and unobserved excluded readings limit interpretation.
