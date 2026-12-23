# E1325 — Detailed continuation helps in IT, while ZL leaves onset and continuation unresolved

4 November 2026. Cycle 50 block 5. Freeze `ba46acb07f`.
Primary outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

The full spelling model can use different neighboring-sign rules for each
profile class. We built two hybrids to find where those detailed rules help
beyond simple class weights by position. One uses the detailed rules at
line starts and immediately after spaces. The other uses them after a word
has begun, including when it decides to emit a space or end the line.
All four models know the same exact word lengths. We kept the old fits.

In IT, the second hybrid predicted better. It recovered almost all the
average gain of detailed rules over broad position weights. In ZL the
difference between the hybrids was small, with uncertainty in both
directions. The preset rule required the same result in both witnesses,
so the overall outcome is unresolved.

This leaves a concrete question about the difference between witnesses.
They cover different sets of eligible lines and can transcribe the same
line differently. Their fitted models can differ too. The next study should
match physical line locations and cross the fitted laws with the observed
transcription, so these explanations can make distinct predictions. E1325
identifies no historical cause, decoded text or intermediate breakthrough.

## Frozen results

Exact tail word lengths supplied. Units are bits per observed tail glyph.
Means weight original physical groups equally.

| Contrast | ZL mean and 95% group-resampling range | IT mean and 95% group-resampling range | Pooled ZL / IT |
| --- | ---: | ---: | ---: |
| Onset minus continuation | .002038 [−.014279, .019308] | −.023899 [−.033793, −.014618] | −.002209 / −.005564 |
| Onset minus broad roles | .007516 [−.001447, .020157] | .000489 [−.002111, .003271] | .000156 / .000144 |
| Continuation minus broad roles | .005479 [−.006096, .018808] | .024388 [.014845, .034457] | .002366 / .005708 |
| Full minus continuation | .007476 [−.001282, .020141] | .000414 [−.002208, .003163] | .000236 / .000162 |

The IT full-minus-continuation interval falls inside ±.005 descriptively.
The registered equivalence rule concerned onset versus continuation in
both witnesses. Neither direction nor practical equivalence met that rule.
The primary joint means were .004416 and −.023755, and length-only means
were .002378 and .000143. The factorial interaction means were −.000040
and −.000076. Twenty-one ZL and thirty-two IT groups favored continuation.
All 682/1,575 lines, 43/45 groups and 25,823/63,791 tail glyphs were retained.

## Verification and closure

Both independent paths recomputed first-word absorption and total word-count
normalizers for each hybrid and divided integrated spelling mass by exact
length mass. Audit independently verified row placement and all frozen
role-weight margins. The E1323 joint and conditional endpoint means
reproduced. Thirty source-free tests passed. Producer time was 87.63 seconds
and audit time was 69.20 seconds. Compressed aggregate packets total
4,076,245 bytes and contain no spellings or length vectors.

All eight derived TRAIN passes are closed. No new fit, raw material,
protected role, external request or earlier scope was used. Weekly account
allowance measured 48% used and 52% remaining. The secondary window was
unavailable.
