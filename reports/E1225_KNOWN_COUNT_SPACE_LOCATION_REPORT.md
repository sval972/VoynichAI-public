# E1225 — The individual-space run stopped at an archive comparison

## Plain language

We set out to compare probabilities for individual spaces when the
model is given the word count. Two independent algorithms agreed
on the invented checks. The manuscript run stopped during its first
verification because the check compared two selected models with
three scores from an archive. It produced no study score.

The error leaves individual-space prediction unassessed. The earlier
results on complete spacing masks and unspaced glyph streams remain
separate. The next study will use existing numeric outputs to measure
support for each recorded complete mask when the word count is hidden.
It does not retry the individual-space run.

## Original failure and closure

Freeze `57b1bb39f9`. The E1204 parameter layout supplies two selected
laws after dropping POOLED_SEP. The E1198 comparison archive includes
one more law, AGE_FULL. The `[1:]` slice of that archive therefore
has three elements. The fixture had omitted the fourth archived
entry and did not catch the schema mismatch. The original failure
and traceback are preserved.

One exact TRAIN frame and three numeric passes were consumed, all
for the ZL producer. Four remaining producer and eight auditor passes
were retired unopened. No audit, score, protected access, or retry.
The exact E1225 run is closed. See the
[protocol](../experiments/E1225_KNOWN_COUNT_SPACE_LOCATION_PROTOCOL.md)
and closure.
