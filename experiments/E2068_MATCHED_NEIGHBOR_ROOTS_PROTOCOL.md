# E2068 — Exact earlier versus later one-edit rescue of required line starts

## Observations and comparison roster

Use the exact strict derived E008 TRAIN archive in the registration.
Preserve ZL and IT and the typed and canonical maps separately.
Order eligible records in a literal page by unique source-line
offset. Select each center line whose two neighboring eligible
records have consecutive ASCII-decimal locus ordinals in that
order, increasing by one on each side. This is adjacency of
recorded textual loci. Some physical or editorial connections
can be unknown and no continuity from a manuscript image is
assumed. Both sides come from the same literal page. No original
position is moved or filled.

For each original word role (first, body, last) and joint typed
and canonical widths, make a set of distinct donor types from
each neighboring line. Give both sides the smaller of the two
set sizes in that cell. A donor type appears at most once in a
cell. If it occurs in different roles, those are separate cells.
Treat the selected subset as exchangeable over the types,
independently by cell. If no shared cell contributes, retain the
triple as unmatched. There is no choice of favorable donors.

The target types are first appearances in the center line that
have no exact or ordinary one-edit parent earlier in that line.
Use each type once per scored line and map. Reuse E2067's
ordinary substitution/insertion/deletion graph with no added
human normalization. Count roots independently by unit map.
The donor comparison grants any sampled matching type a place
in the starting stock. This retrospective best-case test can
bound the need for fresh introductions without choosing a
generative source probability.

## Exact event counts and outcomes

If a cell contains N donor types, K drawn types, and M
compatible types, the chance of drawing no compatible type
is choose(N−M,K)/choose(N,K). Multiply the absence chances
across contributing cells. Compute rescue by exact equality
and by equality or one ordinary edit. The increment from
edits is the latter probability minus exact-copy probability.
The primary measure is earlier minus later for that increment.
Also measure differences for exact copying alone and either
source. These are expected maximum-valid-availability rates
under the same budget, with no simulated histories.

Give each physical group equal weight after averaging its
roots. Every comparison needs 100 roots in at least 15 groups,
with 40 root probabilities that differ across sides in at least
12 groups. Use paired physical-group ranges and every group
deletion with an absolute practical margin of .02. All four
earlier-positive, later-positive or equivalent primary panels
give the corresponding joint outcome. Otherwise use OPEN or
UNASSESSABLE. Preserve all individual support and secondary
findings, including contradictions. Observation in the later
arm is a control with the same information budget and does
not represent an available past word.

## Verification and resources

Use combinatorial counts versus a finite falling-product audit
and direct ordered roots versus graph reconstruction. Preserve
per-root hash, both expected exact and all-anchor probabilities,
and exact nonzero contrast indicators. Encode nearest 10^12
probability grid, with outward error bounds of 2/10^12 on the
composite contrast and 1/10^12 on the others. A maximal ledger
of two roots per original word, across the maps, qualifies
before native access. Maintain group checkpoints, exact source
and graph identity. Two exact strict E008 passes, one per phase.
240 s and 768 MiB per phase, one MiB progress and eight MiB
encoded result. Failure or cap retires the unused phase.
No raw transcription, additional witnesses, external, image
or protected sources. Prior failed and completed scopes remain
closed. Adaptively reused transcriptions are correlated.
