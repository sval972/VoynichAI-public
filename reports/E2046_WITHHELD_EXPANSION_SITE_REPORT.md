_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2046 — Replacement relatives help find the documented site

## In plain language

In the previous test we gave the program the location of an
abbreviation. This time it had to choose the character to expand.
A rule learned from written words that replace one character
with two found more of the documented sites than a rarity rule
or a rule learned from ordinary insertions. It improved the
full spelling forecasts, including for written forms absent
from fitting. Exact full spelling recovery remained about 11%
overall. The task tells the method that each word contains one
change of the specified kind. Next count how many candidate
short symbols are needed to account for the Voynich edge
excess under a fixed inventory of such changes.

## Frozen findings

All 9,231 cases and 1,507 absent written types reconcile
on 123 page events. The common raw predictor reproduces 1,304
correct, 7,128 wrong and 799 abstentions with the true location
supplied. There are 256 correct, 1,196 wrong and 55 abstentions
in the absent-type subset. All three models use the same conditional
output distribution at every possible location. The six unknown
output cases remain, all in the full cohort.

| Cohort | Cases | Replacement minus scarcity | Insertion minus scarcity | Replacement minus insertion |
|---|---:|---:|---:|---:|
| All cases | 9,231 | +0.201 [+0.183, +0.220] | −0.667 [−0.709, −0.625] | +0.868 [+0.817, +0.923] |
| Absent written types | 1,507 | +0.309 [+0.244, +0.377] | −1.326 [−1.427, −1.226] | +1.635 [+1.501, +1.772] |

Values are gains in equal-page bits per expansion forecast with
fixed 95% group resampling ranges. All six support gates pass.
The full replacement-versus-scarcity deletion range is
[+.197,+.204], and its replacement-versus-insertion range is
[+.858,+.873]. The likelihood contrasts earn **SITE_SIGNAL**.
Insertion scores worse than the scarcity reference on both
cohorts. Replace and insert receive the same written types
and matched flank opportunities.

| Cohort | Model | Site correct / wrong / abstain | Whole expansion correct / wrong / abstain | Joint loss, bits |
|---|---|---:|---:|---:|
| All cases | SCARCITY | 5,682 / 3,272 / 277 | 876 / 7,574 / 781 | 7.739 |
| All cases | REPLACE | 6,406 / 2,792 / 33 | 1,003 / 7,464 / 764 | 7.538 |
| All cases | INSERT | 4,403 / 4,790 / 38 | 762 / 7,757 / 712 | 8.406 |
| Absent types | SCARCITY | 782 / 651 / 74 | 208 / 1,243 / 56 | 8.705 |
| Absent types | REPLACE | 927 / 549 / 31 | 222 / 1,239 / 46 | 8.397 |
| Absent types | INSERT | 435 / 1,035 / 37 | 84 / 1,367 / 56 | 10.032 |

The replacement site choice has 69.4% top-one accuracy overall.
The correct whole expansion figure is 10.9%, compared with
14.1% for the same raw fragment law given the site. The absence
of a written type from fitting leaves 61.5% exact site recovery
and 14.7% exact whole expansion recovery under the replacement cue.
The input includes the fact and direction of one exact width change,
and the score concerns this selected contrast. Detecting whether a
word was changed and interpreting its meaning remain separate.

## Verification and limits

The two independent archive paths agree byte for byte at
`df3feb4b77f01eae1e53b2d005ba7350fb236398af0dc96682eef18658ac3f92`
under freeze `67a88768cf4d1766b5dacd6c440e0da08dc5b3ff`.
Output-only verification confirms every source receipt, all page
and case counts, known-site anchors, exact choices, group losses,
deletions and resamples. Producer and auditor ran 14.25 and
16.62 s, below 267 MiB. Both exact E013 derived passes close.

This is one reused paired edition, Karl Gunnar Johansson's
rules use written forms only and inherit a chosen raw output law
from E2045. Score improvement is evidence about a documented
historical correspondence in this edition. It supplies no Voynich
site labels, decipherment or independent intermediate confirmation.
No native, raw, protected or external source entered.

[Protocol](../experiments/E2046_WITHHELD_EXPANSION_SITE_PROTOCOL.md) |
Closure
