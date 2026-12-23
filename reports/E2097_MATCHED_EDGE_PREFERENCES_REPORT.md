# E2097 — Broad shape makes better full-word forecasts than narrow page reuse

## In plain language

We compared four ways that earlier words could change the
spelling probabilities on a Voynich page. A page could favor
one exact word, the relatives formed by changing its first or
last sign, or a broader class. We arranged that each model
would give exactly the same total chance to every combination
of word length, opening q, ending y, and whether a word was
seen in fitting. The forecasts differed in how they divided
those chances among specific spellings.

The broad rule predicts the actual complete words better
in both transcriptions. Both edge-family rules improve over
the exact-word rule, but they lose to the broad rule. They
come closer on known single-sign variants. They overpredict
exact repeats, which the broad rule underpredicts at the
adjacent lag. The tested memory laws leave something out.
We will next test whether two learned spelling styles with
short local histories can account for the advantage of
looking two signs back within a word.

## Frozen comparison

**OPEN** under the frozen rule requiring an edge-family
winner. The planned contrasts favor SHAPE over every
narrower alternative for complete words and for realized
unfamiliar words in both witnesses. Both edge families have
a supported advantage over exact words on the full roster.
The orientation remains open, with opposite point signs
in the two witnesses. There is no independently confirmed
historical mechanism or intermediate breakthrough.

All ten calibrations use disjoint physical folds and pass.
The common agreement strength h ranges from
2.181 to 13.455% in ZL and
1.173 to 6.992% in IT.
These rates match previously adjacent shape agreements in
calibration. They need not match exact repeats. All four laws
share identical shape probabilities given any observed past.
Only the relative probabilities of spellings inside a shape
change. K is fixed from fitting. No target membership or
actual width is supplied. Scores are equal physical-group bits
per word, with paired 2,000-resample ranges and all-deletion
checks. There are 5,000/12,676 total and 1,452/2,877 realized
unfamiliar words from 43/45 physical groups.

### All complete words

| Comparison | ZL | IT |
| --- | --- | --- |
| Exact word − shape | −0.18816 [−0.27675, −0.10296] NEGATIVE | −0.30452 [−0.39496, −0.21922] NEGATIVE |
| Begin − shape | −0.15187 [−0.22263, −0.08033] NEGATIVE | −0.24494 [−0.32490, −0.16598] NEGATIVE |
| End − shape | −0.14584 [−0.22720, −0.06210] NEGATIVE | −0.24788 [−0.33149, −0.16759] NEGATIVE |
| Begin − exact word | +0.03629 [+0.01459, +0.05986] POSITIVE | +0.05958 [+0.03886, +0.08048] POSITIVE |
| End − exact word | +0.04231 [+0.01972, +0.06481] POSITIVE | +0.05664 [+0.03894, +0.07496] POSITIVE |
| Begin − end | −0.00603 [−0.03695, +0.02333] OPEN | +0.00294 [−0.02147, +0.02670] OPEN |

### Realized unfamiliar words

| Comparison | ZL | IT |
| --- | --- | --- |
| Exact word − shape | −0.33869 [−0.45621, −0.21792] NEGATIVE | −0.66505 [−0.81728, −0.51185] NEGATIVE |
| Begin − shape | −0.33630 [−0.44895, −0.23319] NEGATIVE | −0.64436 [−0.78877, −0.49668] NEGATIVE |
| End − shape | −0.31986 [−0.42255, −0.20973] NEGATIVE | −0.65157 [−0.79624, −0.50370] NEGATIVE |
| Begin − exact word | +0.00239 [−0.01784, +0.01965] EQUIVALENT | +0.02069 [+0.00380, +0.04073] OPEN |
| End − exact word | +0.01883 [+0.00362, +0.03685] OPEN | +0.01349 [+0.00164, +0.02789] OPEN |
| Begin − end | −0.01644 [−0.04055, +0.00394] OPEN | +0.00721 [−0.01181, +0.02704] OPEN |

## Absolute readouts

The two repeat rows for each view use the same target roster.
Both repeat lags and replacements are conditional on the
designated anchor alone. The shape and unfamiliarity rates
use full causal histories. The same-shape event requires
typed width, both flags and the fitting-stock category to
agree with the previous word. All rows pass the support gate.

| View and event | Opportunities | Observed % | Shape % | Exact word % | Begin % | End % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ZL Adjacent exact repeat | 4,310 | 1.643 | 0.824 | 4.960 | 3.365 | 3.903 |
| IT Adjacent exact repeat | 11,868 | 1.400 | 0.646 | 3.524 | 2.338 | 2.753 |
| ZL Lag-three exact repeat | 4,310 | 1.199 | 0.774 | 4.929 | 3.433 | 3.782 |
| IT Lag-three exact repeat | 11,868 | 1.031 | 0.658 | 3.531 | 2.347 | 2.777 |
| ZL Known one-sign replacement | 3,378 | 2.313 | 1.888 | 0.890 | 2.322 | 1.942 |
| IT Known one-sign replacement | 9,584 | 2.503 | 1.536 | 0.923 | 2.038 | 1.655 |
| ZL Same exact shape | 4,741 | 7.509 | 7.141 | 7.141 | 7.141 | 7.141 |
| IT Same exact shape | 12,388 | 7.415 | 6.907 | 6.907 | 6.907 | 6.907 |
| ZL Unfamiliar | 5,000 | 33.132 | 32.105 | 32.105 | 32.105 | 32.105 |
| IT Unfamiliar | 12,676 | 25.520 | 24.505 | 24.505 | 24.505 | 24.505 |

| View and event | Shape assessment | Exact word | Begin | End |
| --- | --- | --- | --- | --- |
| ZL Adjacent exact repeat | POSITIVE | NEGATIVE | NEGATIVE | NEGATIVE |
| IT Adjacent exact repeat | POSITIVE | NEGATIVE | NEGATIVE | NEGATIVE |
| ZL Lag-three exact repeat | OPEN | NEGATIVE | NEGATIVE | NEGATIVE |
| IT Lag-three exact repeat | OPEN | NEGATIVE | NEGATIVE | NEGATIVE |
| ZL Known one-sign replacement | OPEN | POSITIVE | OPEN | OPEN |
| IT Known one-sign replacement | OPEN | POSITIVE | OPEN | OPEN |
| ZL Same exact shape | OPEN | OPEN | OPEN | OPEN |
| IT Same exact shape | EQUIVALENT | EQUIVALENT | EQUIVALENT | EQUIVALENT |
| ZL Unfamiliar | EQUIVALENT | EQUIVALENT | EQUIVALENT | EQUIVALENT |
| IT Unfamiliar | EQUIVALENT | EQUIVALENT | EQUIVALENT | EQUIVALENT |

Absolute tests use observed minus predicted rates. Both edge
arms and WORD overpredict exact repeats at both lags.
SHAPE underpredicts the adjacent rates, with lag three open.
WORD underpredicts the known substitutions. Both edge arms and
SHAPE leave variant adequacy open at the half-point margin,
including the close ZL BEGIN estimate. There are 52/150 known
replacement events in 23/34 groups. Comparing point predictions
with E2096 requires care. E2096's variant prediction used the
entire prior history where E2097 uses only the previous anchor.
The tests use correlated witnesses and adaptive TRAIN. The
readouts leave unconditional page generation unverified.

## Verification and closure

Freeze `4cd75dfc95d698260c86b55689866e81309dafb5`. Producer SHA256
`9db0fbbdc0285576a8e4c11ec2972cd16a9070f5d92c5b2253ab76813455d213`. Independently sum first/last grouped
paths, verify each fitted shape mass including the unseen
length tail, and reconstruct causal counts, fold separation,
contrasts, support and paired summaries from current outputs.
Native audit delta 1.819e−12. Producer 33.829 s, auditor
40.326 s, both below 187 MiB, 379,677 decoded bytes.
The two source-free rehearsal failures remain: the original
toy had coincident shape and edge classes and the first
full rehearsal omitted the unseen length tail from a check.
Both were corrected before native access. Both exact strict
TRAIN phases close. No previous result body, external,
raw, image or protected access.

[Protocol](../experiments/E2097_MATCHED_EDGE_PREFERENCES_PROTOCOL.md) |
Closure
