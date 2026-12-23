# E2067 — Exact minimum number of fresh starts under recorded line and word order

## Inputs and allowable operations

Use exact strict E008 TRAIN, separate ZL and IT and typed and
canonical units without merging spellings. Retain all original
word positions, including first and final roles, and literal
page and group membership. Order recorded lines within a page
by unique original source-line offset, then use archived
token order to locate each type's first admitted occurrence.
No inference about historical handwriting order is supplied.

Reuse E1588's verified full ordinary one-edit graph independently
in each witness and unit map. Edges between distinct types
require one substitution, one insertion or one deletion.
Never admit a type absent from the observed target page or
initial donor stock as a hidden intermediate. Allow repeats
and arbitrary reuse of observed donors at no charge. A new
type costs one fresh introduction if it cannot come from
an already available type. This is a finite feasibility
model with full hindsight and no source choice penalty.

Two nested donor stocks are examined separately. LOCAL starts
each literal page with empty stock. OTHER_GROUPS explicitly
supplies every observed type from other strict physical groups
in the same witness and units, with no chronology imposed on
that outside stock. A page type is anchored if it is already
in this supply, or if one ordinary edit from that supply can
directly produce it. Anchored types that were absent from
the supply cannot serve as donors until the selected ordering
admits them. Observed page types have the same induced graph
under both choices. Other pages of the same physical group
are excluded from the outside stock.

## Exact minima under three rival mechanisms

- ANY_PAGE can order all first appearances on the page freely.
  Each connected component with no anchor needs at least one
  fresh start, and a spanning tree makes that sufficient.
- FIXED_LINES preserves the first line event of every type,
  while allowing any reordering within that line. Build the
  components of the newly introduced types on the line.
  One fresh start is necessary and sufficient for every
  component with no anchor and no edge to an already
  available type from an earlier line. A spanning tree
  demonstrates sufficiency within each component.
- FIXED_WORDS uses actual first occurrence line and slot.
  A fresh start is necessary and sufficient at each
  unanchored type lacking an earlier neighbor. Process
  first occurrences in that order.

Every event has one distinct type and literal page. All three
counts must be nondecreasing at both stocks. Outside anchors
cannot increase counts. Store typed identity hashes with
first recorded coordinates, exact graph digests, anchored
vertices and the canonical root indices for each level.
The source census bounds total roster entries across both
witnesses to 19,933. The original line and slot ranges keep
every coordinate and index below 65,536. A full-cardinality
source-free test uses worst-case decimal widths and maximum
root lists under both stocks and maps. The output cap is
eight MiB with separate one MiB progress storage.

## Decision and verification

Report exact count and lower-bound fraction for all three
orders and both stocks. The primary order cost is FIXED_WORDS
minus ANY_PAGE in LOCAL, measured as a proportion of all page
type introductions. Decompose it into the cost of fixing
lines and the further cost of fixing within-line word order.
Give each physical group equal weight after pooling its
pages. Compare all four witness/map panels with frozen group
ranges and all one-group deletions at a margin of .05.
Support needs at least 500 type introductions in 20 physical
groups. All four positive panels give LOCAL_ORDER_COST.
All four equivalent give LOCAL_ORDER_EQUIVALENT_AT_MARGIN.
Otherwise retain OPEN, UNASSESSABLE and the observed counts.
Apply the same scale and reporting to the outside stock
without letting it overwrite the primary decision.

Producer indexed edit geometry and union-find components are
verified by pair enumeration and graph search in the audit.
Exhaust small invented cases with line and token barriers
and full outside stock. Run one producer and one auditor
phase after qualification, each 240 seconds and 768 MiB
with the bounded encoded output defined above. Stop and
retain the original failure if a guard fails. Retire unused
passes. No original scans or raw text, other witnesses,
external or protected readings. The archive and any previous
failed studies remain unchanged. These are exact bounds on
this observed graph and model, below an independent
intermediate-breakthrough standard.
