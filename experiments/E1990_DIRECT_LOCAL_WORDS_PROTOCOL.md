# E1990 - Direct versus factored local spellings at identical width probabilities

## Question

The cross-role recurrence constraints in E1986 and E1987
assume E1971's fitted individual word laws. Its same-page
update acts once on width and again on spelling within
each width. A direct whole-word update uses the same
donor words and width probabilities, with a different
prior allocation over spellings. Can predicting complete
spellings better change the cross-role recurrence conclusion?

E1962 compares same-page spelling with actual widths supplied.
E1971 separately introduces hidden-width prediction. E1872
tests unfamiliar finals, and E1887 gives width to the model.
Here two complete familiar-word laws have exactly the same
width and donor weight, but different probabilities within
each width. One has no extra parameter or extra donor sample.

## Source and paired forecasts

Only E008 strict derived TRAIN at SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
One producer and one auditor. Literal SHA history
UNKNOWN_IN_INDEX_COVERAGE. Reconcile E008, E1962, E1971,
E1972, E1986 and E1987. Previous exact passes remain
closed. No older result payload, raw, protected, images,
historical or outside input.

Use the exact E1972 familiar held parity frames, original
roles and off-fold training. Both witnesses remain separate.
Supply the opposite-parity familiar donor words and the
target's actual role and familiar status. Its spelling
and width are withheld. Let q0 be the E1971 complete
role law before any page update. Let n be the number of
same-page donor words in the given role. Use the original
mass 20 in both proposals. FACTORED is E1971 BOTH_LOCAL.
DIRECT gives word w probability (20*q0(w)+c(w))/(20+n),
where c(w) is its donor count at that role.

Both probabilities have the same width marginal
(20*q0(width)+c(width))/(20+n). Verify exact equality at
every part and role before scoring. The direct spelling
update within a candidate width assigns prior mass
20*q0(width). FACTORED assigns prior mass 20 to the
within-width update. These different allocations give
two proper forecasts on the same words and information.
Score full joint vectors under independent slot draws.

## Decisions and absolute moments

Primary held score is DIRECT minus FACTORED per familiar
slot with equal group weights. Require 200 slots where the
candidate role distributions actually differ in 25 groups
per witness. Use fixed 2,000 group resamples and deletions
at seeds 1990000 and 1990100. Either score arm must gain
more than .02 bits per word at the point and every
deletion with a same-signed 95% group range in both views.
Otherwise OPEN or UNASSESSABLE. Diagnostic scores for
actual donor-visible and absent targets use offsets 1,2
and the original overall support.

Using E1986's role geometry, compute equal-group exact,
one-substitution and one-indel rates for different-role
pairs on different lines. For both models give bounds
under independence from exact integer products at 10^24.
Require 5,000 different-role pairs across 25 groups and
report whether all three residuals meet ±1 per thousand
in point, group range and every deletion. Seeds offsets
10–15 by model then exact/sub/indel. Also compare observed
exact equals with twice the independent upper probability
in each model. Positive excess beyond 1 per thousand at
the point and all deletions and a positive fixed range
in both views excludes centrally symmetric role laws at
that marginal. Use offsets 20,21. These are conditional
robustness checks, rather than a universal marginal bound.

Verify the exact E1972 all-role source frame and E1986
cross-role counts and factored exact residuals against
published values. Qualify two proper laws, matched widths,
named slot coverage and the full invented producer and
auditor. Test the actual frozen dispatch without opening
the source. Expected up to four minutes per phase, hard
600 seconds, 512 MiB, 4 MiB result and 1 MiB progress.
Checkpoint every group, retain original failures and close
unused passes. No native retry or backfill. No historical
mechanism, semantics, glyph width or language inference.
