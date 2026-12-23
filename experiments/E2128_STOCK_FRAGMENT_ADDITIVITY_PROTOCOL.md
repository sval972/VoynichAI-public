# E2128 — Can the minimum fragment rule constrain any order of a fixed word stock?

## Exact question and input

For a typed string t, let G(t) be the fewest
fitting-known fragments needed to spell it.
Single-sign fallback guarantees a cover. E2122
finds that summing G across actual reported
words equals G on their concatenation. E2125
finds the same for matched single exchanges.
Those observations can be automatic if the
same equality holds for every concatenation
of the attested word types. Alternatively
some arrangements of the same types may make
a complete recorded cut mask incompatible.
Decide the property on exact fixed finite stocks.

Use the five original grouped E005 rotations and
separate strict E008 ZL and IT views. For each fit
use E2121's exact canonical fragments observed in
off-fold INTERIOR words, plus all typed single
signs. Primary stocks consist of every distinct
original INTERIOR typed word in the held fold.
The comparison stock contains every distinct
original INTERIOR typed word in the fitting
fold. Keep the separate outcomes for every
view and fold. The stocks are given for the
certificate, so no arbitrary new word outside
a stock is treated as known. The test allows
arbitrary repetition and sequence length.

## Exact graph certificate

States are empty and all nonempty proper suffixes
of fitted multi-sign fragments. At each supplied
word boundary a state records the part of an
already-started fragment that is still required.
When the next word consumes the remainder,
allow new fragments to start at any subsequent
matching typed position, including a fragment
that extends beyond the next boundary. Count
each fragment once at its start. If the word
is shorter than a compatible incoming suffix,
consume it without starting an extra piece.

A word w carries gain G(w) minus the minimum
number of newly started fragments for the
transition between its incoming and outgoing
states. Keep the maximum weighted edge over
all words in that stock, with a fixed lexical
witness at tied maxima. A path from empty to
empty spells an actual concatenation using a
specific set of complete fragments. An
arrangement can beat the sum of its separate
word minima exactly when such a path has
positive gain. The edge maximum keeps a word
witness, so every selected edge in a path
remains realizable.

Keep only states reachable from empty and
able to return. Relax maximum gains on all
retained edges. A positive closed path proves
a counterexample, with a direct minimum-cover
recheck on its concatenated string. An improving
path beyond the simple path length contains a
positive cycle, and repeating it sufficiently
gives a positive closed path. With no further
improvement, retain integer state potentials
certifying that every edge gain is at most its
potential difference. Their sum bounds every
closed path by zero. The ordinary separate
cover provides gain zero. The result in this
case is exact additivity for the whole finite
stock, irrespective of sequence length.

The program outputs a proof for every stock,
using hashed identities of states and words,
weighted edges, and either a feasible potential
vector or a closed positive witness path. The
primary outcome is exact universality in all
ten held stocks or at least one counterexample.
A certificate with a witness in only one view
does not establish a both-view phenomenon.

## Pair census and recorded controls

Separately count all ordered word-type pairs,
including repeats. For a candidate crossing
fragment split into a suffix u and a prefix v,
take any first word ending in u and a second
starting in v. A cover crossing the join can
use only one crossing fragment. With individual
optimal cover counts, it improves the total
exactly when both removed-end count differences
sum to at least two. Use exact bit sets to count
the union without double-counting a word pair.
Retain all pair counts, pairs permitting any
crossing, positive cover deficits, a verified
pair witness when present, and exact current
recorded same-line INTERIOR joins. The conditional
recorded word inventory is supplied. No bootstrap
or unknown manuscript probability attaches to
this complete finite census.

## Verification and close

Qualify direct enumerations including a crossing
that cannot save fragments, a two-word failure,
a longer-only failure with one crossing fragment,
a longer-only failure with two crossings and a
positive cycle needing repeated traversal.
Check complete native path continuity and gain
or integer inequalities on every edge.
Independently enumerate extension geometry and
minimum covers in the auditor. Both full
invented source executions and 84 regressions
must pass. Original exact previous phases
remain closed. One new E008 producer and
one independent auditor, with five fit and
stock checkpoints. No raw, images, historical,
external or protected data. Per phase caps
240 s, 768 MiB, 1 MiB progress and 8 MiB
encoded result. On failure retain the original
partial and retire unopened passes.
