# E1885 - Better mixed spelling leaves line recurrence unexplained

## In plain language

Combining whole words and fragments improved earlier forecasts
of individual unfamiliar words. We asked whether that would also
reproduce the manuscript's repetitions and similarly spelled
neighbors. The model generated each noninitial word independently.
It received the recorded widths and positions, without the actual
words. It used one spelling fit for body words and endings.

The mixture improved forecasts over plain spelling in both roles
and transcriptions. It matched how often unfamiliar endings occur.
It generated too many unfamiliar body words and too few edited
neighbors and exact repeats between lines. The next comparison
will give both spelling models the exact familiarity label at each
slot, to test whether the recurrence miss survives that control.

## Frozen evidence

**MIXED_LINE_OPEN**. Both views meet support. ZL has 5,000
noninitial words in 43 groups and IT has 12,676 in 45.
Forecast means weight physical groups equally. Score in
bits per original word at supplied widths and roles.

| Contrast | ZL [range] | IT [range] |
|---|---:|---:|
| MIX minus BASE, novel body | +2.07795 [1.62929,2.59154] | +1.43559 [1.18644,1.67961] |
| MIX minus EDGE, novel body | +.22348 [-.04619,.53348] | +.22986 [.07022,.40584] |
| MIX minus WHOLE, novel body | +1.06500 [.87896,1.29031] | +.69949 [.57285,.84146] |
| MIX minus BASE, novel final | +2.16310 [1.45002,2.98470] | +2.01666 [1.54887,2.51751] |
| MIX minus EDGE, novel final | +.51568 [.19602,.86374] | +.58772 [.36978,.81982] |
| MIX minus WHOLE, novel final | +1.08521 [.54773,1.72782] | +.70890 [.49126,.95470] |

MIX passes all three forecast contrasts on novel finals in
both views. ZL novel body versus EDGE stays open, preventing
a joint forecast declaration. All-slot MIX minus BASE is
+.40568 and +.19305. Scores use independent complete slot
probabilities, with no fitted dependence.

| Measure | ZL observed / MIX median | IT observed / MIX median |
|---|---:|---:|
| Novel body | .24251 / .39947 | .19984 / .29590 |
| Novel final | .38458 / .39325 | .31138 / .30421 |
| Whole cut among novel finals | .48653 / .45847 | .59705 / .49765 |
| Adjacent edit | .04470 / .01550 | .04531 / .02052 |
| Cross-line cross-role exact | .00536 / .00216 | .00695 / .00296 |

MIX passes novel-final generation in both witnesses and
complete-cut frequency in ZL only. It misses both recurrence
screens and body novelty in both. No joint generator passes.
A proper spelling forecast is insufficient for the layout-
conditional recurrence seen here. The exact input geometry is
preserved by hash, with each generated width checked.

## Audit and closure

Independent AUDIT_PASS, maximum difference 1.78e-15.
Producer 57.3 seconds and auditor 60.9. Both exact E008 TRAIN
passes closed. No protected, raw, historical, image or outside
access. No original boundary or meaning follows.
[Protocol](../experiments/E1885_MIXED_SPELLING_LINE_ADEQUACY_PROTOCOL.md)
and closure.
