# E2035 — Matched donor edit rules leave whole-word prediction open

## In plain language

We used words on one set of lines to predict complete spellings
on other lines of the same page. Both edit rules saw the same
donor words and made identical predictions for word widths. One
could replace a unit with two. The other could add or remove a
single unit. Neither model consistently improved the word
forecasts. The replacement rule brought the predicted number
of related pairs closer to the manuscript's count, but a
substantial excess remained. Next check whether such a pair
actually points to one underlying spelling in a known edition
that records both abbreviated and expanded words.

## Full-word evidence

Both samples pass coverage in all four panels. FULL includes
3,732 ZL and 11,104 IT familiar target slots in 30 and 42
groups. The donor-absent sample retains 2,354 and 5,860 slots.
Both edit rules have hundreds of hits even in the smallest
donor-absent panel. Word widths remain withheld and have
identical predicted joint distributions across the three laws.
The all-familiar rows include some parts with zero cross-line
pair opportunities.

| Witness and units | Full REPLACE minus BASE [95% group range] | Full REPLACE minus INSERT [95% group range] |
|---|---:|---:|
| ZL typed | −.0143 [−.0343,+.0093] | −.0061 [−.0335,+.0220] |
| ZL canonical | −.0109 [−.0315,+.0109] | −.0089 [−.0434,+.0185] |
| IT typed | −.0107 [−.0330,+.0146] | +.0141 [−.0182,+.0437] |
| IT canonical | −.0057 [−.0290,+.0174] | +.0257 [−.0024,+.0542] |

Scores are equal-group bits per familiar word. In the canonical
IT donor-absent sample REPLACE gains +.0320 [.0097,.0558] over
BASE, but +.0373 [−.0007,.0777] against INSERT stays open.
No scoring sample in any panel selects either edited law.
The frozen joint outcome is **OPEN**.

## Pair-rate evidence

All original E2029 counts, contributing parts and baseline
residual points reconcile. REPLACE lowers the point difference
in all panels and still undershoots the replacement-only rate.

| Witness and units | BASE residual per 1,000 | INSERT residual | REPLACE residual [95% group range] |
|---|---:|---:|---:|
| ZL typed | +14.75 | +14.51 | +12.51 [+2.21,+25.22] |
| ZL canonical | +16.91 | +16.09 | +13.83 [+2.42,+28.17] |
| IT typed | +15.52 | +15.23 | +12.19 [+4.34,+22.47] |
| IT canonical | +22.59 | +21.26 | +17.33 [+6.37,+31.97] |

All four REPLACE differences pass the excess rule. None of the
three laws calibrates all four observed pair rates in any
panel. Each law predicts words independently conditional on
the fitted page inputs. The local donor analysis keeps the
same opportunity counts and reports all events separately.
These forecasts leave open what generates each page's word
inventory and relations between words.

## Audit and scope

Both exact archives agree at
`f580a746717444151e2658f58286a027ad337a79e2cfc1fd0acb1a143c05f58c` under freeze
`001e86752bee60d840fb2164fab7054674f6367e`. The source-blocked
dispatch verified actual invented receipt fields and rejected an
invalid receipt. Output-only verification reconstructs every
stored score, event count and product, exact baseline anchor,
resample, deletion and decision. Producer and auditor ran
274.41 and 533.02 s below 128 MiB. Both strict derived TRAIN
passes consumed and closed. No raw, protected or external
material entered. The complete predictions concern familiar
spellings with the recorded roles supplied. The two witness
records and unit maps remain dependent evidence.

[Protocol](../experiments/E2035_MATCHED_DONOR_FORECAST_PROTOCOL.md) |
Closure
