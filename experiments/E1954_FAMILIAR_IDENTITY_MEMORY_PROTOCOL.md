# E1954 - Test matched memory within the familiar spelling class

## Decision

E1953 supplies correct familiar-or-unfamiliar status at each
slot and still underpredicts repeats. Nearly all the remaining
gap is among familiar spellings. E1951's unconditional memory
changes both the probability of familiarity and relative
probabilities within the class. Test the latter change alone,
with the same confirmed status and a matched memory mass.

A complete-word preference predicts higher probability for
the actual familiar identity than a preference learned only
from the fixed midpoint sign. If both models remain short in
recurrence, the result leaves within-class dependencies or
different identity probabilities open. Both models receive
the same status answer, so their conditional scores cannot
show that they forecast familiarity.

## Sources and shared information

One producer and one auditor pass on the exact E008 strict
typed TRAIN archive and immutable E1495 compiled DFA. Both
literal hashes return UNKNOWN_IN_INDEX_COVERAGE. Manually
reconcile E008, E1495–97, E1592/E1632, E1950–51 and E1953.
All of their earlier exact passes and external bodies remain
closed. No raw, images, protected sets, published examples,
frequencies, another witness, or outside retrieval.

Keep the original two strict witnesses and both fixed sides
separate. All laws get actual fixed half, width, line role,
page and line geometry. They also receive the same actual
other-fold familiarity class at each slot. Full spellings
seen in any fitting fold of the same witness are familiar.
The held physical fold is entirely excluded from fitting.
No actual moving-half identity, midpoint sign or stock is an
input to the normalized forecasts. Keep unchanged singletons.

## Laws

Start from the exact E1950 grammar. For every slot condition
on the observed familiarity boolean as in E1953 SLOT_CLASS.
For unfamiliar predictions all three models use the same
grammar probabilities restricted to unfamiliar forms.

For a familiar position with fixed half a, let F be grammar
probability of familiarity, and beta be the E1951 empirical
mixture weight n_a/(20+n_a). The word memory is entirely
familiar. Its conditional memory weight is therefore
beta/(beta+(1−beta)F). Use this exact same within-class
memory weight for the sign arm.

- GRAMMAR is the original grammar normalized in the class.
- SIGN_MEMORY uses the empirical moving-half distribution for
  the fixed sign, width and role, restricted and normalized
  to familiar full spellings compatible with a.
- WORD_MEMORY uses the empirical moving-half distribution for
  the full fixed half, width and role. This reproduces E1951
  word memory given familiarity.

Each memory arm mixes its restricted empirical law and the
same restricted grammar at the exact common weight.
A zero support count leaves both identical to the grammar.
When beta is positive each empirical distribution has mass
in the familiar class. All weights are fixed before held
outcomes. No parameter search, local cache or new source fit.

## Frozen criteria

A slot is informative when actual familiarity is true and
the two matched empirical additions change its relative
probabilities differently. Require at least 200 informative
slots in 25 groups per view and orientation. Retain all
original slots and report complete scores given class.
Require WORD_MEMORY over both SIGN_MEMORY and GRAMMAR by
more than .02 bits per original slot at the point and all
one-group deletions, with positive lower fixed-group range,
in all four panels.

Compute exact independent-slot pair equality probabilities
separately for familiar and unfamiliar pairs. Their sum is
the primary recurrence endpoint. Keep all original cross-line
opportunities as denominator. Unfamiliar predictions and
moment contributions are exactly identical in all three arms.
The total point, deletions and range must be within ±1
per thousand for joint recurrence adequacy. Use equal group
weights, 2,000 paired draws and seed 1954000 plus 100 per
witness and 30 per orientation, with separate offsets.
Compare the unchanged GRAMMAR page moments against E1953
SLOT_CLASS before interpretation.

JOINT requires both the prediction and recurrence conjunction.
SCORE_ONLY needs prediction alone. Other assessed cases are
OPEN, and insufficient support returns UNASSESSABLE.
The result concerns literal spelling recurrence under extra
information. The binary answer and a normalized score do not
certify a historical mechanism, language or reading.

## Qualification and limits

Check exact conditional mass, equal within-class mixture
weights, exhaustive pair probabilities and both full source-free
paths with several legal and familiar continuations and a
planted identity preference. Native limits 600 seconds, 512 MiB,
4 MiB result and 1 MiB progress per phase. Journal before
each read and flush per group. Preserve original failures
and retire remaining passes. No retry.
