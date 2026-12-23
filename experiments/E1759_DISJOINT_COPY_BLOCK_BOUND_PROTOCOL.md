# E1759 — Can disjoint cross-line copying reproduce pairs and triples?

## Bounded decision

E1758 excludes arbitrary nonnegative independent page anchors
at the supplied aligned marginal probabilities, even if the
weights vary by physical group. Select a distinct mechanism.
A spelling may be repeated by a link between two slots, with
no other slot sharing that link. This can increase pairs
without the same persistent influence on three-way matches.
Test the capacity of all disjoint links, rather than a
chosen matching or fitted copying strength.

## Exact source and model

One exact E008 TRAIN pass per phase, SHA history UNKNOWN in
bounded coverage and manually reconciled with E008, E1697,
E1756–58. Keep the E1757 aligned known slots, same role and
class, with separate fitted marginals and original physical
folds. Require identical count geometry across witnesses.
No protected result enters. All links run between distinct
retained lines on the same page, within a supplied familiar
role/class cell. Choose them independently of the drawn
spellings, with at most one link per slot.

Each selected link can choose any copying probability. With
that probability draw one word from the cell marginal and
use it for both slots, otherwise draw the two independently.
Other blocks draw independently. This preserves all slot
marginals. If a cell has N slots and the longest line has L
eligible slots, the largest number of cross-line links is
min(floor(N/2), N−L), the complete multipartite matching
capacity. Each linked pair with copying weight theta
increases equality by theta times (1−p2), where p2 is the
independent equality rate. A triple containing that link
gains theta times (p2−p3), where p3 is the independent
three-way rate. A triple can contain at most one link.

## Bounds and decisions

At each cell use the two longest and two shortest eligible
lines to lower- and upper-bound possible third slots for
every link. The relaxation allows all links in a cell to use
those best or worst costs, even if no actual disjoint matching
can do so. Sum over cells at equal-group weights. Fit no
parameters. Intersect the achievable pair interval with the
observed tolerance .002. At its lower and upper ends use
fractional linear allocation for the minimum and maximum
possible triple expectations. Verify both extrema by exact
dual certificates. The triple tolerance remains .00025.
Quantize fitted p2 and p3 to 1e−12 before rational arithmetic,
and guard all decisions at tolerance shifts ±1e−9.

Require E1757's pair, triple, group and event support. Report
full view and every single-group deletion. An obstruction
requires all panels to miss, whether through insufficient
pair capacity or a triple interval outside tolerance. A
full-view overlap is capacity open, without a constructive
matching or a fitted forecast. Keep the reason per panel.

Qualify matching counts against brute force on tiny cells,
exact fractional allocation and its dual, the aligned count
signature and full invented audit. Expected under two minutes
per phase. Hard 180 s/512 MiB, 16 MiB output and 4 MiB
progress. Preserve failures and retire unused passes. No raw,
protected, images, outside access or native retry.
