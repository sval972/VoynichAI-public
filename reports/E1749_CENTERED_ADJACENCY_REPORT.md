# E1749 — A promising edit cue with insufficient calibration support

## In plain language

We tested two ways neighboring familiar spellings could depend
on each other. One favors identical words and the other favors
words differing by one edit. Both preserve the original spelling
probabilities at each position. We learned each preference on
separate training folds and then predicted the next word.

Only two of five ZL folds had enough repeat examples to qualify
the repeat calibration, against four required. The experiment
therefore cannot select a winner. Diagnostic scores suggest the
edit law is worth examining, but the edit-only law still misses
identical repeats. The next test will ask whether a combination
could even match both observed rates in both transcriptions,
without reopening this forecast calibration.

## Evidence

UNASSESSABLE, AUDIT_PASS. There were 2,495 ZL pairs in 42
groups and 7,303 IT pairs in 45 groups. All edit calibrations
and all IT repeat calibrations qualify. ZL repeat calibration
is available in folds 3 and 4 only. The absent calibrations
use the predeclared zero, and the frozen support failure stands.

| Diagnostic contrast, bits per eligible pair | ZL | IT |
| --- | ---: | ---: |
| EDIT − IID | .04504 [.01613, .07932] | .03802 [.01979, .05783] |
| EDIT − EXACT | .04165 [.01327, .07475] | .01990 [−.00142, .04278] |
| EXACT − IID | .00339 [−.00389, .01236] | .01812 [.00745, .02890] |

The edit-only observed minus expected repeat gap is .01604
[.00674, .02671] ZL and .01349 [.00816, .01911] IT. Its edit
gaps are .00822 [−.01116, .02889] and .00462 [−.01046, .02046].
The repeat-only fit leaves positive edit gaps in both views.
The registered joint rate decision is unassessable with the
calibration support failure. The above statistics are diagnostic
and do not qualify as mechanism or language evidence.

Maximum audit difference 5.552e−17. Producer 14.96 s and auditor
38.57 s, each under 108 MB. Exact two TRAIN passes closed.
No raw, protected, image or outside access. No rerun or
intermediate breakthrough.
[Protocol](../experiments/E1749_CENTERED_ADJACENCY_PROTOCOL.md)
and closure.
