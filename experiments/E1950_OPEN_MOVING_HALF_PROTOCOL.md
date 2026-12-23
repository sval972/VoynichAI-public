# E1950 - Predict the moving half without the actual page inventory

## Question and rivals

E1948 learned a one-parameter grammar preference under
supplied page fragment inventories. It improved normalized
pairing scores but missed recurrence and unfamiliarity.
E1949 gave no practical reason to add its particular
neighbor adjustment to that stronger grammar model.
This experiment removes the actual moving-half inventory
and tests whether the grammar still improves predictions
and accounts for both rates.

E1165 independently recombines parts with all cuts summed.
E1928 compares learned intact and recombined forms while
predicting a complete unspaced stream. E1933 removes both
fragment stocks but supplies the actual midpoint sign pair
and compares recurrence coupling. The present held target
is the entire missing half at a supplied fixed half, width
and role. The actual moving midpoint sign and actual moving
stock are absent. All laws get the same smaller information
budget and retain positive probability for unseen parts.

## Source and target

One producer and one auditor pass on E008 strict typed TRAIN
and E1495's immutable compiled finite grammar. Both hash
lookups return UNKNOWN_IN_INDEX_COVERAGE. Manually reconcile
E008, E1495–97, E1592, E1632 and E1948–49. Keep all old
source and execution scopes closed, including original
external rule bodies, rendered sources, frequencies and
examples. No raw, image, outside, other-witness or protected
input.

Score every original slot with its actual width, line role
and one fixed half. Use E1932's midpoint split. Keep both
strict witnesses separate, with heads fixed and tails fixed
as separate panels. One-sign slots are completely known to
all laws and retain their opportunities and denominator.
For every other slot keep all strings of the required
moving half length over the unchanged E1938 typed alphabet.
The whole physical fold is excluded from each fit.

## Finite independent laws

The prior for a candidate fragment b of length k at width
and role is proportional to A^k*n(b)+1, where A is the
typed alphabet size and n is the off-fold count at that
width and role. This is the empirical stock plus total mass
one uniform over all possible moving strings. No held stock,
within-page mixture or reuse parameter.

JOIN multiplies this prior by the unchanged E1938 joint
midpoint ratio. At the known fixed join sign u and candidate
moving join sign v use the strength-20 smoothed conditional
on u divided by the positive marginal. Use only off-fold counts.
ALPHABET and GRAMMAR tilt the same JOIN law toward two
different predicates. ALPHABET favors the existing grammar's
fixed alphabet and length support. GRAMMAR favors spellings
accepted by its full finite transition rules.
Each uses one positive odds coefficient, estimated only from
fitting slots under the new open JOIN law. Use E1948's
nearest-lattice baseline class probabilities, symmetric
two-event prior, and integer-root bisection. Fit coefficients
separately by witness, orientation and excluded fold. Both
simply change the two class masses with no rejection or
admission forced in a predicted slot.

## Exact normalization and moments

Partition possible candidates by moving join sign and one
of three categories. These are outside the source alphabet
or length, inside those limits but grammar-rejected, and
grammar-accepted. Every candidate of a given class has the
same join and odds multiplier. For a head fixed at its
known prefix, count accepted continuations forward from
the corresponding automaton state. For a tail fixed as a
known suffix, count moving prefixes by their final sign and
state before appending the suffix. Check the accepted
counts against exhaustive small strings and against the
unconditional alphabet counts. For each class the exact
normalization mass is its number of possible fragments
plus A^k times its empirical occurrence mass.

At each slot compute the probability of an unfamiliar word
as one minus the exact mass of words present in the other
folds with the same fixed half and width. For exact word
repetition, two slots of different fixed half or width
cannot match. At a shared fixed half and width, group the
candidate dot products by their common grammar class.
For a class with C possible strings, the product of the two
prior numerators sums to C plus A^k times the two empirical
count totals plus A^(2k) times the empirical dot product.
Use the two class multipliers and exact normalizers to
obtain the cross-slot equality probability. Sum only
different literal lines on the same page, preserving all
pairs in the actual denominator. Evaluate deterministic
singletons directly. No generated sample enters this moment
calculation. Archive page moment sums at ten decimal places
after summing exact-probability contributions.

## Frozen decision

Require at least 200 slots across at least 25 physical
groups with both grammar-accepted and other candidates
in each view and orientation. Keep all original slots.
Retain alphabet opportunities and moving fragments unseen
in fitting rows as separate diagnostics.

Positive discrimination requires GRAMMAR over ALPHABET
above .02 bits per original slot in the mean and all
leave-one-group means, with lower 95% fixed-group endpoint
above zero, throughout all four panels. Compare both to
JOIN using the same original targets. Equal group weighting,
2,000 paired group draws, seed 1950000 plus 100 per witness,
30 per orientation and the contrast or endpoint offset.

For adequacy require GRAMMAR exact repetition deficit within
±1 per thousand different-line same-page opportunities and
unfamiliar excess within ±20 per thousand original slots.
Points, deletions and both range endpoints must fit both
limits throughout. JOINT requires both skill and adequacy.
SCORE_ONLY needs skill alone. Other assessed outcomes are
OPEN. Gate failure is UNASSESSABLE. Score differences
concern probabilities of individual missing halves while
the moment predictions additionally use independent slots.
Success would still leave one actual half and geometry
supplied. Failure of these independent laws cannot decide
all repetition or language mechanisms.

## Qualification and bounds

Exhaustively enumerate complete small alphabets including
unseen fragments, disallowed symbols, one-sign fragments,
ends and both orientations. Verify exact normalization,
familiarity and cross-role repeat probabilities, plus both
full-sized invented paths. Use 600 seconds, 512 MiB memory,
4 MiB result and 1 MiB progress per phase, with a journal
before each of the four reads and progress after each
group. Protect original partials and retire unused passes
on failure. No retry.
