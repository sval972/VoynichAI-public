# E2116 — Recover a recorded space after swapping the order of two word lengths

## Question

E2115 predicts both first signs given the recorded
space and finds a typed carry loss on familiar words
in both views. Invert that question. Give both models
the same joined pair of words and the exact two word
lengths without their order. This yields exactly two
possible locations of the space. Can a stopped word
law identify the recorded cut, and does a two-sign
history improve on a one-sign boundary description?

A continuous sign law with no seam mechanism and
equal prior odds of the two length orders assigns
equal weights to both. A one-sign stopped law can
prefer one location using the immediate signs at the
cut. A two-sign law can additionally use the local
incoming context and next signs. E1120 has all cuts
given a line word count. E1876 compares a recorded gap
with a separately sampled internal position. E1924
compares models fit with differently placed cuts.
E2091 swaps halves of distinct words under forced
group states. Here the two candidate cuts share the
entire same joined tape and both exact lengths.

## Frozen input and competing laws

Use original E008 strict noninitial words, adjacent
on the same original line, both in the INTERIOR role.
Require both widths at least two and unequal.
Concatenate the typed tokens without spaces. The two
options are the original left width and the original
right width as cut location. The observed cut choice
is a scored target. Both options have precisely two
words in the same role and the identical unordered
lengths. Do not supply the original width order.

Fit E2089's one- and two-sign literal transition
laws and same start distribution on all eligible
off-fold INTERIOR words of the four fitting folds.
Use E2088's two cross factor laws for longer choice
only and longer stopping only. All four assign complete
stopped word weights with the same start. Score each
candidate as the product of its two word probabilities.
Conditioning on the joined tape and unordered two
lengths means any hard positive marginal correction
by word width cancels within a law. Maintain no page
or vocabulary adaptation. The four roles of the
model comparison are ONE, STOP2, CHOICE2 and TWO.
FAIR gives exactly half probability to each cut.

Independent verification can cancel common factors
in the full products. For ONE the only differing
terms use the last sign before the proposed cut and
the first after it. The ratio factor at the cut is
the old left sign's STOP times the new right sign's
start chance divided by the continuing transition
from left to right. For TWO and crossed laws, the
unchanged first start and final STOP cancel. The
cut factor uses termination of the left pair, a
new head and its reset transition, divided by the
two transitions that would have crossed the cut
in an uninterrupted word. Both calculations give
the same binary log odds. No fit to true cut labels
occurs in the held words.

## Assessment

Primary is TWO minus ONE, with a two-versus-fair gain
required for joint support of TWO_SIGN_CUT_GAIN.
A supported opposite difference with ONE over FAIR
supports ONE_SIGN_CUT_GAIN. If both beat FAIR and
depth is equivalent in both views, record
CUT_GAIN_WITH_DEPTH_PARITY. Both beating FAIR with
unresolved depth is CUT_GAIN_DEPTH_OPEN. Distinguish
unassessable and mixed outcomes. Keep ONE over FAIR,
TWO over FAIR, TWO over STOP2, TWO over CHOICE2,
CHOICE2 over ONE and STOP2 over ONE. This directly
separates the effect of context for choosing a sign
from using context to continue and stop.

FULL needs 300 observed pairs and 20 groups. Keep
an exact stock-count-matched companion with the same
number of complete fitting-known words across the
two options. Also keep the nonoverlapping companion
whose left original noninitial index is even,
chosen without looking at spellings or predictions.
Each companion needs 150 pairs and 15 groups.
FULL may contain overlapping pairs. All estimates
and resampling use the physical group as cluster.
Equal-group bits per binary assignment, 2,000 paired
draws, all group deletions, .02-bit point and
deletion rules, and established arithmetic guard.
Report equal-group cut accuracy at ties half credit,
with a 10^-10-bit odds guard. Seeds 2116000 plus
1000 per view, 100 per panel in named order and
contrast index above. No companion rescues a primary.

## Custody and reproduction

One new producer and auditor read of the exact strict
derived E008 archive with frozen E005 folds. Literal
SHA lookup is unknown in bounded coverage and manually
reconciled to E008, E1876, E2088 and E2115. No old
experiment pass, raw, images, outside, historical or
protected data. Verify exact split identities, width
permutation and the complete normalization on small
invented arrays and both full invented phases. Check
all original incoming opportunities, group scopes and
fits. Cap 240 s, 768 MiB, 1 MiB progress and 8 MiB
encoded result. Checkpoint by group. Preserve original
failure and retire unused phases without replay.
