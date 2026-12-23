# E1780 — Alignment adjustment does not improve the held mixed-link forecast

## In plain language

The earlier alignment adjustment made it possible to choose
shared link strengths that match the observed rates. Here we
fit the strengths on other groups and asked the model to
predict complete spellings on held groups. It had to account
for the probability of the hidden word itself as well as the
effect of a visible word on another line.

The adjusted model scored lower than the original mixed
model on average in both transcriptions, with ranges that
still include zero. It also missed the joint rate checks.
We therefore park this adjustment. The next study tests a
different prediction by asking where one-edit differences
occur within words while controlling the mix of operations.

## Evidence and limits

Both views retain 68,600 pairs in 41 physical groups, with
1,696 exact and 4,813 one-edit matches. Both also retain
1,495,145 triples with 1,985 exact matches. All five nested
weight fits qualify under both word laws.

| Complete conditional bits per target | ZL | IT |
| --- | ---: | ---: |
| ADJUSTED_MIX − RAW_MIX | −.01883 [−.07110,+.00951] | −.02209 [−.07585,+.01736] |
| ADJUSTED_MIX − ADJUSTED_IID | +.00138 [−.03948,+.04021] | +.04058 [−.03170,+.14946] |
| ADJUSTED_IID − RAW_IID | +.00987 [+.00399,+.01516] | −.00265 [−.03123,+.02452] |

The adjusted mixture's exact gaps are −.002030/−.000420,
one-edit gaps +.001265/−.003721 and triple gaps
+.0000840/+.0000937. Its triple checks pass but exact
and one-edit checks fail after considering all deletions.
RAW reproduces the earlier E1777 rate gaps. No score
or joint rate decision passes.

The analysis supplies shared aligned familiarity, role,
class and layout. It uses related TRAIN views. E1779's
target-adaptive common-capacity result still applies.
There is no inferred historical link, language or meaning.

AUDIT_PASS, maximum arithmetic difference 7.28e−12.
Both E008 derived TRAIN passes closed. Producer 77.98 s
and auditor 78.56 s, each under 137 MB. No protected,
raw, prior outcome or outside access.
[Protocol](../experiments/E1780_ADJUSTED_LINK_COMPLETE_FORECAST_PROTOCOL.md)
and closure.
