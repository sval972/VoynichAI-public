# E1870 - Is the mixed spelling advantage specific to line ends?

## Decision

E1857 compares the availability of complete splits and finds a
role difference only in IT. E1859 and E1868 train the comparison
on final words. E1869 combines complementary whole and fragment
spelling sources. A gain at ends may reflect a line-ending
process or a general property of manuscript spelling. Compare
predictive gains on unfamiliar final and body words under a
single role-neutral forecast. This is a new held role prediction,
with equal training role weights and paired sign widths.

Park further component mixture variants. Park a native inverse
because the intact historical control shows that the score can
improve without a deliberate missing space. Select the matched
role test as a prerequisite to interpreting the spelling result
as evidence of a specific ending mechanism.

Exact SHA history lookup for E008 misses bounded coverage.
Reconcile E008, E1857, E1859 and E1868-69. One new exact derived
E008 TRAIN pass per phase. No protected, raw, historical, images,
outside or older payload access. Preserve both strict witnesses
and no native retry.

## Forecast and matching

Use E1869 BASE, WHOLE, EDGE and the fixed equal-component MIX.
Use the E1859 nested grid and physical fold splits, but average
body and final held tuning scores equally within each fitting
physical group before taking an equal-group mean. Each branch
has one role-neutral weight. The score distribution receives
only the literal EVA width. The complete spellings and their
roles are known only to evaluation. First words veto novelty
without entering the fitting vocabulary. Novelty requires no
occurrence in any position of the outside-fold fitting lines.

Form strata within held physical page, matching exactly the
EVA width and STA1 width of the word. Keep novel body and final
words in each stratum. Use a stratum weight equal to the smaller
role count and the mean score for each role, retaining every
occurrence within each role mean. Average by that weight within
page, then equally across pages within physical group. A separate
fixed sensitivity groups by physical group instead of page, with
the same two widths and count rule. The primary claim uses pages.
Report losses of support and all stratum counts.

A line-end process predicts a larger gain for final words after
matching. A general spelling property predicts reliable gains in
both roles of comparable size. A role prediction opposite to
the line-end account also remains possible.

## Frozen decision

Primary final-minus-body difference in MIX minus BASE held
score, in bits per complete novel word. Require 12 groups,
15 pages and 60 matched stratum weight per witness. Equal
physical-group means, 2,000 fixed group resamples and every
group deletion. Seeds 1870000 plus 100 times witness index,
plus ten for group-only sensitivity and the contrast offsets.
For a final-specific decision require .10 bits or more in full
and every deletion with lower endpoint above zero, plus a
positive final gain under the same .10 rule, in both witnesses.
Use the symmetric criterion for stronger body gains. For a
comparable general gain require both role gains pass .10 and
all difference endpoints and deletions lie within +/-.10
in both witnesses. Otherwise report OPEN or UNASSESSABLE.
Report WHOLE and EDGE separately by role and whether the
direction persists in the fixed group-only sensitivity.

Verify both exact widths, novelty, group balancing, independent
role averaging, exact separation of training and assessment,
score signs and support outcomes with both invented phases.
Hard 300 seconds, 512 MiB and 16 MiB output per phase. Expect
under 90 seconds. Checkpoint each fold. A role effect concerns
conditional spelling and does not identify a physical gap or
semantic word.
