# E1472 — One-sign versus two-sign context for word stopping

Cycle 79 block 6. E1471's stop factor predicts the selected
break in supplied circular spellings. Here the actual stop
decision is the target. A one-sign hazard predicts no
additional gain from the penultimate emitted sign after
current age, role and most recent sign are supplied. A
two-sign hazard predicts a gain. An age-and-role benchmark
uses neither sign. E1182 tested duration shapes at a fixed
grouped shelf context. E1187 tested a role offset, with a
different conditioned score. Their exact scopes stay closed.

Use the exact separate E1165 literal TRAIN frames. For each
word, predict stop versus continue after each emitted sign
from the second sign onward. The first sign is retained
only as context. Do not supply completed length, following
signs or any earlier fitted scores. Age is the number of
signs emitted so far, capped at eight. Role is first,
interior or last word of the line. Outcomes are observed
stops and continuations at those same opportunities.

Fit on other physical folds. Start with a pooled Jeffreys
Bernoulli rate, then shrink the age/role row to it with
16 pseudo-observations. ONE additionally shrinks the
age/role/recent-sign row to that rate with 16. TWO uses
the same recursion for age/role/recent-sign/preceding-sign.
Score identical targets where TWO has at least eight
other-fold observations. All eligible fitting observations
remain, including unscored query cells. Retain all line
identities and event counts, word/offset/label and support
digests, excluded opportunities and fitting fold IDs.
Require 1,000 supported targets, 20 physical groups and
at least 100 stops and 100 continuations per witness.
Otherwise UNASSESSABLE_SUPPORT without aggregate scores.

Use equal-group bits per scored opportunity, 2,000 group
resamples and seeds 1472000/1472001. A win requires both
means >.01 with positive lower endpoints. TWO_ADVANTAGE
requires TWO over both. ONE_ADVANTAGE and AGE_ADVANTAGE
mirror that rule. ONE_SUFFICIENT requires ONE over AGE and
TWO-minus-ONE ranges inside ±.01 in both. Otherwise report
UNRESOLVED. Retain all contrasts and per-role coverage.
This is a hazard prediction conditional on supplied past
signs and line role, with no full spelling probability,
historical boundary identification or meaning claim.

Four exact derived TRAIN passes. No earlier result, raw,
image, external or protected access. Alternate traversal,
fold subtraction, rational probabilities and independent
group resampling. Owned fixtures verify no future features,
counts, proper Bernoulli mass, and output envelope. 90
seconds and 4 MiB per phase. Preserve partials and retire
remaining passes after failure. Review cycle 79 after audit.
