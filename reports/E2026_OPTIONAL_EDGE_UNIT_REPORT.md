# E2026 — One optional edge unit cannot explain interior spelling changes

## In plain language

The previous models shared part of a word and could only
favor words of the same length. We let a shared spelling
appear on its own or gain one unit at the beginning or the
end. Both models use the same overall probabilities for
complete words, with the same manuscript lines and roles
supplied. We compared their predictions for complete held
parts and counted where an extra unit could produce the
observed longer spelling from the shorter one.

The leading rule comes closer to the total number of
length-changing neighbors. Both rules still miss pairs
that require a change away from either edge. Those pairs
occur more often than independent word draws predict.
They do so under both transcriptions and both unit maps.
Neither edge-only model can increase that rate, even if
the strength of sharing is chosen separately for each
part. Complete spelling scores give no reliable winner.
The next evidence check will ask how well the same
surface comparison can locate a documented historical edit.

## Placement observations and necessary capacity

The same 30,633 ZL and 220,169 IT cross-line,
different-role opportunities are retained in 30/42
physical groups, 99/150 parts and 3,725/11,085 familiar
slots. All the active part scores differ. Each class
concerns the set of endpoint deletions that could give
the observed shorter spelling. A label such as first only
means the first endpoint is the only eligible endpoint.
Another equivalent deletion may exist inside a repeated
run. Neither means that every possible compatible
deletion is interior.

| Transcription | First only | Last only | Both endpoints | Neither endpoint | Neither observed minus independent per 1,000 |
|---|---:|---:|---:|---:|---:|
| ZL typed | 363 | 14 | 0 | 284 | 2.56 [0.37, 4.73] |
| ZL canonical | 383 | 18 | 0 | 194 | 2.65 [0.34, 5.21] |
| IT typed | 2228 | 240 | 0 | 1333 | 3.35 [1.61, 5.38] |
| IT canonical | 2441 | 249 | 0 | 907 | 1.83 [0.55, 3.39] |

The neither class crosses all frozen coverage, practical
and influence gates. Last-only placement lacks sufficient
support in ZL. No observed pair qualifies at both endpoints.
These two disposition types remain in the data. Each law
cannot raise the rate for its inaccessible union. The leading
union is last-only plus neither. The trailing union is
first-only plus neither. For both laws in every panel, the residual above that
structural ceiling is positive under the frozen rule. The neither class alone gives the same
restriction for any mixture of these two fixed-edge laws
with the same supplied single-word probabilities.

| Transcription | Leading inaccessible union residual | Trailing inaccessible union residual | Trailing whole-indel residual at its full capacity |
|---|---:|---:|---:|
| ZL typed | 2.32 [0.02, 4.53] | 8.34 [2.24, 16.57] | 2.83 [−3.55, 11.03] |
| ZL canonical | 2.56 [0.16, 5.38] | 8.42 [2.11, 16.56] | 2.53 [−3.81, 10.70] |
| IT typed | 4.06 [2.09, 6.14] | 8.59 [5.78, 11.83] | 3.47 [0.26, 6.70] |
| IT canonical | 2.60 [1.12, 4.31] | 7.62 [4.49, 11.10] | 1.87 [−1.62, 5.31] |

Residuals in both tables are observed minus expected or
upper bound per thousand original opportunities. The upper
envelope grants each part any independent activity up to
its own common projected mass. The residual for the
trailing whole-indel envelope clears the rule only in typed
IT. All leading whole-indel ceilings exceed the observed
total by large amounts. This is unused capacity on allowed
sites, with no implication that the mechanism can match all
rates together. On the inaccessible sites the proof is exact
for the stated independent-activity law. When the shorter
word cannot equal the longer word with that edge removed,
the positive shared-piece term vanishes. The remaining
covariance is nonpositive at every allowed activity.

## Held complete-word forecasts

| Transcription | Leading over IID | Trailing over IID | Leading minus trailing | Leading indel residual | Trailing indel residual |
|---|---:|---:|---:|---:|---:|
| ZL typed | −0.0068 [−0.0269, 0.0163] | −0.0150 [−0.0450, 0.0225] | 0.0082 [−0.0106, 0.0247] | −0.27 [−6.71, 7.43] | 6.35 [−0.06, 14.82] |
| ZL canonical | −0.0079 [−0.0297, 0.0156] | −0.0092 [−0.0416, 0.0347] | 0.0013 [−0.0230, 0.0208] | −1.42 [−7.87, 6.20] | 6.40 [−0.03, 14.91] |
| IT typed | 0.0003 [−0.0147, 0.0148] | −0.0115 [−0.0244, 0.0016] | 0.0118 [0.0038, 0.0203] | 1.06 [−2.00, 4.38] | 7.36 [4.20, 10.67] |
| IT canonical | −0.0004 [−0.0134, 0.0138] | −0.0033 [−0.0182, 0.0127] | 0.0029 [−0.0088, 0.0151] | −1.45 [−4.83, 2.10] | 6.22 [2.88, 9.91] |

The first three columns are bits per familiar slot.
The other columns are observed minus expected events
per thousand for the frozen uniform strength law.
The typed IT score contrast has a positive interval,
with a deletion below the .01 practical threshold.
None of the four comparisons clears the frozen relative
rule. Neither law clears its score gain over IID. The
leading law's total-indel residual stays open in every
panel, with no equivalence. Its three-rate calibration
is open in typed ZL and mismatches in the other panels.
The trailing law mismatches in all four. The frozen
overall result is **OPEN**, accompanied by the separate
robust location exclusion for both laws.

The earlier E1456 analysis supplied adjacent one-edit
pairs and the actual added sign before comparing possible
sites. This experiment supplies neither an edit event nor
an added sign to the held word forecast. The new location
constraint is conditional on the fixed geometry, donor-
informed marginals and recorded unit coding. Rate intervals
resample reused TRAIN physical groups with fixed fits;
the transcriptions are related. A surface form pair can
have multiple edit histories, and inference about the
scribe's action needs independent evidence. The result
falls below the certified intermediate-breakthrough
standard and gives no reading.

## Verification and exposure

Freeze `f39b65f7548ca7198b8a127136aa8f07d2a5b968`.
Producer 126.17 seconds, auditor 371.64 seconds, below
121 MiB. The estimate was conservative for the producer
and the audit stayed within its 900-second cap. The two
complete result paths agree within 2.28e−13. Extra
verification reads only the new outputs. It reconstructs
part chances, activity ceilings, event counts, source
receipts and every frozen group interval and decision.
Both exact E008 TRAIN passes close. No other source
or protected data used. The original invented failure
and the fixture-only recovery remain separate.

[Protocol](../experiments/E2026_OPTIONAL_EDGE_UNIT_PROTOCOL.md) |
[Initial qualification](E2026_OPTIONAL_EDGE_FIRST_PREPARATION.md) |
Closure
