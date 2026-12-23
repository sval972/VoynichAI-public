# E1748 — Earlier-line reuse at 10% cannot account for familiar adjacent forms

## In plain language

We gave the models the actual earlier lines and allowed them to
choose whichever reuse rule and rate was most favorable for each
adjacent pair. We looked only at spellings already familiar to
the model. With reuse capped at 10%, even the best possible
predictions produced too few identical neighbors and too few
neighbors differing by one edit in both transcriptions.

With all reuse weights allowed, the best one-edit averages still
fall below the observed averages. The differences are less
consistent across groups, so the wider family remains unresolved.
For exact repeats, the model would need to allow at least about
29–32% reuse just for its optimistic average to reach the observed
average. Those percentages are lower bounds under the model,
rather than estimates of how the manuscript was written.

## Evidence

Both support gates pass. ZL has 2,495 pairs in 42 groups, with
142 one-edit and 48 exact pairs. IT has 7,303 pairs in 45 groups,
with 378 one-edit and 115 exact pairs. All rates below use equal
physical-group weights. Gaps are observed minus the optimized
upper rate, with the paired fixed-fit group ranges.

| Event / view | Observed | Upper at .10 | Gap at .10 | Upper at 1 | Gap at 1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| EDIT ZL | .06903 | .02753 | .04150 [.02298, .06162] | .05358 | .01545 [−.00326, .03589] |
| EDIT IT | .06426 | .02905 | .03522 [.02088, .05120] | .05769 | .00657 [−.00810, .02307] |
| EXACT ZL | .02174 | .00804 | .01370 [.00425, .02402] | .15740 | −.13566 [−.16672, −.10698] |
| EXACT IT | .01926 | .00827 | .01099 [.00585, .01621] | .15871 | −.13946 [−.16708, −.11309] |

Both events reach FIXED_CAP_INADEQUATE. The optimistic
one-edit point does not match even at the full cap in either
view, but its fixed-fit group intervals cross zero. For exact
matches the optimistic point thresholds are .318895 ZL and
.286384 IT. Independent pairwise maxima can assign different
laws to the same slot in adjacent pairs, so these bounds are
generous and give no sufficient global law.

Conditioning supplies both target classes and familiarity,
as well as editorial role and actual earlier retained lines.
The comparison addresses independent draws from the named
sources, with no reading, general mechanism or independent
confirmation. The next candidate couples adjacent familiar
spellings directly while preserving each slot's original
spelling probabilities.

AUDIT_PASS, maximum difference 6.939e−18. Both independent
edit graphs and per-pair bounds agree. The producer took
27.47 s and auditor 39.83 s, both under 129 MB. The original
invented pipeline had insufficient familiar pairs and is
preserved. Its corrected fixture passes both support gates.
Two exact E008 TRAIN passes closed. No protected access.
[Protocol](../experiments/E1748_EARLIER_LINE_ADJACENCY_BOUND_PROTOCOL.md)
and closure.
