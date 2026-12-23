# E2053 — Follower endings around native spelling relatives

## Material and observations

Use one new producer and one auditor pass of the original strict E008
derived TRAIN archive, SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
Literal history checked before registration. UNKNOWN_IN_INDEX_COVERAGE
supplies no novelty claim. Reconcile E008, E1578, E1826, E2034–35,
E2048 and E2050–52. Preserve all exact earlier closed scopes. Use no
raw transcription, source-result body, image, protected or outside
material. Keep ZL and IT records and their typed and canonical unit
maps separate.

Retain all expected original strict counts before selection.
Partition the unfiltered slots of each original strict line into
disjoint adjacent ordered couples (0,1), (2,3), etc. Omit an unpaired
last slot. The first slot supplies the focal occurrence if its complete
word is familiar outside its physical-group fold. The second supplies
the following recorded word, with no familiarity restriction. Keep
all original indices. No focal occurrence is used as a follower.
Do not bridge a line, excluded word or gap.

Compare all such focal occurrences on different original lines of
the same literal page, including pairs of identical roles. Bundle cell
keys include both recorded focal lengths, both recorded follower lengths
and the two original line roles. Match unordered pairs of bundle
cells separately by page. In each map, divide geometric opportunities
into followers whose final units agree and followers whose final units
differ. Retain coverage for all possible widths. For the two edit
outcomes only consider focal widths differing by one in the current map.
A simple insertion can be undone by one deletion of the longer form.
An exclusive replacement changes one shorter unit to two and preserves
both flanks, without a single deletion that recovers the shorter word.
The exact recurrence reference uses the identical full focal spelling
on equal-width slots.

## Conditional comparison

The control keeps the literal page, fixed follower identities and
roles, all bundle geometry and actual focal spelling occurrences in
every bundle cell. Within each cell the control assigns those focal
occurrences exchangeably to its original focal slots. For two different
cells the expected chance of a focal relation uses their product of
stock frequencies. For a pair of slots in the same cell it uses distinct
occurrences without replacement. For either case, the two context modes
have the same expected rate within each particular pair of cells.
Whole original line arrangement beyond the supplied roles and widths
remains a possible source of effects. This is a conditional benchmark.

Cells enter for a given outcome geometry only if they have at least
one agreement and one disagreement opportunity. Weight each by the
smaller opportunity count and weight both directions identically.
Compute rate of focal relationship when follower ends agree minus
the rate when they differ. Pool weighted counts and weights within
physical group, then weight groups equally. Assess REPLACE, INSERT,
REPLACE minus INSERT on the same length-difference cohort, and exact
recurrence separately on the equal-length cohort. Positive replacement
alone leaves selectivity open when its difference with insertion
remains open. Phrase reuse and morpheme or topic co-occurrence can
produce context effects without identifying a reading.

## Decisions and technical guard

Require at least 1,000 common opportunities across 20 physical groups
and 50 observed events across at least 10 groups in each context mode
for each individually assessed class. The focal contrast between edits
requires both edit gates. Keep the exact-recurrence reference gate
independent. Compute 2,000 fixed group resamples, seed 2053000 plus
100 for IT, 10 for canonical and contrast offsets 0 through 3.
Use the symmetric one-per-thousand margin, all one-group deletion
bounds and strictly signed 95% range. A joint directional decision
requires both REPLACE and its difference with INSERT to have the same
signed conclusion in all four panels. Joint equivalence requires
both on all panels. Unsupported or open outcomes stay distinct.

Calculate per-cell rational terms from exact integer counts. Apply the
mean of rates using outward fixed-point bounds separated by at most
one unit at scale 10^12 per group per thousand. Exact grid values get
zero width. Use the established inference function with its packing
guard and preserve per-cell integer counts to reproduce arbitrary
precision outside the launcher. Check the enclosure with integers
larger than Python's decimal conversion threshold. Producer counts
weighted joint word/context line bags. Auditor enumerates original
occurrence pairs and independently checks literal relation geometry.
Qualify signed, equivalent and incomplete-support cases and both
complete invented phases. Expected under one minute per local phase.
Cap 240 seconds, 768 MiB and 8 MiB decoded result with a 1 MiB
progress ledger. Checkpoint physical groups and preserve originals on
failure. Retire unused passes. No actual rerun or threshold adjustment.
Use new output-only verification.
