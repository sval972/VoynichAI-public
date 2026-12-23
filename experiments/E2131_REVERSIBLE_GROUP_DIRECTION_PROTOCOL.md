# E2131 — Reversible fragment transitions on exact internal sign paths

## Target and endpoint

Reuse the E2130 binary choice on strict E008 noninitial words, separate
for each transcription. Reverse the closed internal span chosen by
the existing inventory rule. Preserve the two outer pairs, every
outside sign, full sign inventory, the undirected adjacency counts,
role and width. Keep the same five physical folds, roster and stock
membership filters. Neither candidate's held fragment annotation
enters its score.

Fit the original E2109 middle-position factor and the original E2089
one-sign started and stopped law off-fold by role. POSITION and
DIR_TYPED are the E2130 position and position-plus-first-order scores.
FAIR remains equal odds. At equal widths the position factor and
common width normalization operate on identical candidate surfaces.

Reuse the original E2089 off-fold fragment dictionary, including typed
singletons for every sign. Fit the original E2089 one-unit stopped
law to exactly the documented fitting paths per role. DIR_GROUP
multiplies the common position factor by the sum of that law's
probabilities of every compatible grouping of the visible candidate.
REV_GROUP uses the same start and unit-specific stop/continue rates.
For every ordered pair of emitted units let J(i,j) be its count plus
20 times the original positive emission backoff B(j), excluding both
the start row and stop column. Replace J with (J + J-transpose)/2,
then normalize each row to obtain the reversible continuation law.
Multiply each row by its unchanged continue probability and append
its unchanged stop probability. Use the identical path sum and
position factor. Normalize each model over the same two visible
candidates. The position factor and known candidate width are shared.
There is no supplied observed parse, observed unit count or tuned span.

Detailed balance ensures reversibility in the continuation step.
An oriented multi-sign fragment is available in its literal spelling.
It need not spell the opposite visible direction. The same two words
can therefore receive unequal mass after summing over covert parses
even with symmetric latent flows. This law tests whether that
mechanism is sufficient on the same observed event.

## Decisions and verification

Primary REV_GROUP over DIR_TYPED on FULL. Require positive advantage
over POSITION in both views plus equivalence across both relative to
DIR_TYPED for REVERSIBLE_GROUPING_SUFFICIENT, or positive advantage
over DIR_TYPED across both for REVERSIBLE_GROUPING_FAVORED. If the
primary is negative across both and DIR_TYPED is positive over
POSITION across both, select TYPED_DIRECTION_BEATS_REVERSIBLE_GROUPING.
Keep unsupported and open/mixed results.

DIR_GROUP over REV_GROUP diagnoses added directional unit choice.
DIR_TYPED over POSITION replays the parent. DIR_GROUP over DIR_TYPED
and scores over FAIR are diagnostics. Include MATCHED_STOCK, where
the fitting-stock status is equal for both candidates, and UNFAMILIAR,
where both are absent. Neither panel rescues FULL. Fixed FULL support
150 choices in 15 groups per view, companion support 100 choices in
15 groups. Keep .02 bits, all group deletions, 2,000 paired fixed-fit
draws, 10^-10 bit numerical guard, equal physical-group weighting
and E2130 interval/inference rules. Seeds 2131000 plus 1000 per view,
100 per panel and listed contrast index. Accuracy ties count half.

Source-free qualification replays the E2130 exact path checks,
then independently sums all compatible invented paths. A variable
stop reversible singleton model ties on the closed excursion and a
single oriented multi-sign fragment breaks the tie. The full
invented routes, detailed-balance checks and 84 regression tests
precede the committed freeze. Verify the native E2130 roster and
common per-fold typed results using saved output. Forward versus
recursive grouped path sums, vector versus direct count tallies
and local versus complete stopped literal odds form the two routes.

Conduct one exact checked E008 strict TRAIN producer and then one
auditor pass. No protected, other archive, raw, image, external or
historical input. Per-phase bound 240 seconds and 768 MiB with group
checkpoints, 1 MiB progress and 8 MiB encoded result maximum. Preserve
an original failure and retire unused passes. Reports distinguish
conditional choice in the tested laws from any proposed reading.
