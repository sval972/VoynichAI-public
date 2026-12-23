# E1946 - Learn complete-half associations off fold

## Decision

E1945's calibrated law receives two pieces of information from the
page it predicts. One says which midpoint sign belongs to each
slot. The other says which complete fragments occur opposite
each sign. E1938 learns sign pairings from other folds and
fails joint rate calibration. E1946 asks whether predictive
associations with complete halves recover enough of that
information to improve the normalized assignment score and
match both recurrence and spelling familiarity.

The simple explanation predicts that midpoint signs carry the
useful transferable information once both page stocks are supplied.
The detailed alternative predicts that the rest of the fixed half
helps identify a plausible partner sign, or that the fixed sign
helps identify which complete moving half to use. Score the entire
held arrangement, including all forced slots. If detail improves
score without calibrating both rates, it carries transferable form
information while leaving the aggregate gap open. If the score
gains are unclear, the tested detailed predictors have no joint
advantage. Neither result establishes a historical segmentation.

## Source and scope

One producer and one auditor pass on the SHA-bound E008
converted strict TRAIN archive. Literal hash history returned
UNKNOWN_IN_INDEX_COVERAGE. Manual review reconciles the
published E008 source, the exact archive binding, slot views and
fold exclusions of E1938, and closed E1939/E1944/E1945 scopes.
Use only strict typed ZL_EVA and IT_EVA, analyzed separately.
The archive's filtered rows are handled by the unchanged
source parser. No new raw text, images, protected set, other
witness, external retrieval or rollover of earlier passes.

A literal page supplies its line and word slots, width, role, one
fixed half per slot and the multiset of opposite halves. The
target allocation is consumed only to score or assess the
prediction and never supplies a join table or conditional
fragment pool. The fit and unfamiliar vocabulary exclude the
entire physical group fold. Score heads-fixed and tails-fixed
separately. Retain single-sign slots and duplicate occurrences.

## Competing laws

Let a be the fixed half and u its join sign. Let b be a candidate
moving half and v its join sign. Within width and original role,
P(v) is the off-fold marginal with total mass one uniform over
the alphabet. Q(v|u) shrinks the sign join row to P with mass 20.
Q(v|a) shrinks the complete fixed-half row to Q(v|u) with the
same mass. R(b|v) is the complete moving-half distribution with
total mass one uniform over all compatible strings of that length
and join sign. R(b|u,v) shrinks its opposite-sign row to R(b|v)
with mass 20. An absent row therefore uses its exact parent.

- JOIN uses Q(v|u)/P(v). This preserves the E1938 sign law.
- FIXED_DETAIL uses Q(v|a)/P(v).
- MOVING_DETAIL uses JOIN times R(b|u,v)/R(b|v).
- BOTH uses FIXED_DETAIL times R(b|u,v)/R(b|v).

Assign from the same stock without replacement. Multiply each
weight by the number of remaining copies, divide by total
weighted stock and then remove one copy. Do not sample from
independent spellings. The E1938 digest seeds define a common
slot schedule for scoring and each of 19 paired generated
cohorts. Verify finite normalization with exhaustive small
duplicate stocks and compare exact ticket rows with E1938.
Ticket drawing and probability arithmetic have separate producer
and auditor implementations. Digest and rate calculations retain
every cohort result. No learned smoothing or model search.

## Requirements and interpretation

Before outcome calculation require at least 200 slots across
at least 25 physical groups for each detail factor in each
witness and orientation. A detail is informative for this gate
when its relative weights over the actual candidate inventory
differ from JOIN. No support threshold changes after access.

The primary contrast is BOTH over JOIN in held-assignment bits
per original word slot. A positive decision requires mean and
minimum leave-one-group change above .02, with the 95% fixed
group draw range above zero, in all four panels. The panel
scores use equal group weights and 2,000 group draws with
seed 1946000 plus 100 per witness, 40 per orientation and
contrast offset. Gains for each separate factor and its
conditional increment are diagnostics with the same margin.

Joint rate evidence for BOTH further requires both ends of the
group range, point and all deletion gaps inside ±1 exact
cross-line repetitions per thousand all-width opportunities,
and inside ±20 unfamiliar forms per thousand slots. A form is
unfamiliar when absent from every other physical fold. Use
cohort means within a group, equal group weighting and seed
offsets 10 plus four per metric and law index. Report generated
cohort ranges, same-width one-substitution rates and the
midpoint-table assignment distance as secondary diagnostics.
The 19 generated cohorts estimate these rates, and their range
does not describe uncertainty for a population of manuscripts.

Outcome JOINT needs primary score and both calibrations in all
four panels. SCORE_ONLY needs joint positive score while at
least one rate comparison is open. Other assessed cases are OPEN.
Insufficient breadth is UNASSESSABLE. Check recorded repeat
and unfamiliar counts and stock identities by literal page
against previously authored E1938/E1944 ledgers during review.

## Run bounds

The invented archive exercises duplicate stock, distinct full
halves behind a single sign and plausible missing detail. Run
both producer and auditor on invented groups first. Plan up
to five minutes local CPU for the native phases together, with
a hard cap of 600 seconds, 512 MiB and 4 MiB output per phase.
Progress receipts flush after each group. Preserve original
partial output if interrupted or failed. No rerun or backfill.
