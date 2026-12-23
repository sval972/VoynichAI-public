# E1703 — Agreeing words require local length alternatives at fixed spelling scaffolds

## In plain language

We grouped words by the exact spelling outside a run, while
keeping the line position category fixed. The two transcriptions
agree on many cases in which the same spelling pattern occurs
with different run lengths on the same page. A rule allowed to
pick a new length for each pattern on every page still needs at
least 75 exceptions for i and 169 for e among the repeated
patterns in agreed words. A few conflicts occur within individual
lines as well.

In the forecast test, favoring one length per pattern worked
better for e, while the evidence for i was uncertain. A good
forecast can favor a common length and still require genuine
alternatives. The next test will ask whether words on the same
line tend to use the same length after accounting for how often
each length occurs on the page. These are typed forms and could
represent different words or variants. No word meaning follows.

## Frozen evidence

UNRESOLVED_SCAFFOLD_FORECAST for i, SINGLE_FORECAST_ADVANTAGE
for e. AUDIT_PASS, maximum 1.110e−16. 4,665 exact anchor words
in 679 common lines. Held-fold scores on known scaffolds are
equal-physical-group bits per run.

| Sign | Witness | Known runs | SINGLE − MULTIPLE [range] | SINGLE − BASE |
| --- | --- | ---: | --- | ---: |
| i | ZL | 688 | +0.04862 [-0.00744,+0.10275] | +0.08396 |
| i | IT | 1,852 | +0.06132 [-0.03646,+0.15338] | +0.05682 |
| e | ZL | 1,579 | +0.06889 [+0.01194,+0.13932] | +0.12299 |
| e | IT | 4,145 | +0.06622 [+0.01787,+0.11691] | +0.14490 |

For i, SINGLE's anchor means versus MULTIPLE are .05464 and
.06024. Only its anchor panels meet the absolute rate margins
in both views. ZL's unfamiliar panel has 45 events and misses
support. IT's unfamiliar panel has 69 and both scaffold
forecasts lose substantially to BASE. For e, SINGLE clears
the known and anchored rate checks in both views. Both scaffold
models lose to BASE on the supported unfamiliar panels.

The frozen exact within-page contradiction passes for both signs.
For the shared anchor cohorts, exact occurrence floors at
corpus, physical group, page and line scope respectively are
216/101/75/11 for i and 377/228/169/39 for e. The page
denominators are 383 and 932 events in repeated cells. The
i page conflicts occupy 50 cells across 15 physical groups.
The e conflicts occupy 124 cells across 21. Both witnesses
reproduce those numbers on anchor words. Full ZL and IT floors
are separate. These bounds use full exact run lengths and let
an oracle select the most favorable length in each cell.
They apply to the declared typed scaffold and supplied word
boundaries. Distinct lexical forms, physical representation
and historical mechanism remain open. No certified intermediate
breakthrough.

The first invented fixture varied lengths only across pages.
A local cycle provided the missing within-page known answer
before freezing. Original fixture, full output and assertion
are preserved. Two exact derived TRAIN passes closed, under
nine seconds and 110 MB per phase. No earlier payload, raw,
images, protected, outside material or retry.
[Protocol](../experiments/E1703_RUN_SCAFFOLD_REALIZATIONS_PROTOCOL.md)
and closure.
