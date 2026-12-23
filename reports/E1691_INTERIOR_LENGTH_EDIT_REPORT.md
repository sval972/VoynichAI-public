# E1691 — Length-changing edits help unfamiliar forecasts, with no overall winner

## In plain language

We let the model draw from earlier words with the same outer
signs and one more or one fewer sign. One rule could insert
or delete any interior sign. The other could only lengthen or
shorten an i or e run. The comparison used the same earlier
donors and the same chance of choosing an unfamiliar spelling.

Both edit rules improved unfamiliar-word forecasts in both
transcriptions. General editing improved more on average, but
its advantage over stretching is uncertain in ZL. The generated
pages still had too few adjacent length variants. ZL also had
too few comparable adjacent positions for the joint rate check.
Next, test how much of the earlier initial-novelty constraint
survives all the recorded spacing choices in ZL.

## Frozen evidence

UNRESOLVED_LENGTH_EDIT, AUDIT_PASS 3.553e-15.
Freeze 84b554c389991ab7a3a5d45a7a14f1bf6020d0c0.
Strict novel positions 799/1,815 in 41/45 groups.
GENERAL reaches 66/154 of these in 22/25 groups. STRETCH
reaches 17/35 in 9/13 groups. All score support gates pass.

| Strict-novel gain | ZL | IT |
| --- | --- | --- |
| GENERAL minus NO_EDIT | +.14824 [.06780,.24457] | +.12736 [.05911,.20954] |
| STRETCH minus NO_EDIT | +.07244 [.00549,.17678] | +.02991 [.00333,.06131] |
| GENERAL minus STRETCH | +.07580 [−.00799,.16768] | +.09745 [.02951,.17950] |

All three laws have identical generated familiarity choices
within each replicate. The specific adjacency panel has
76/173 eligible pairs across 21/24 groups. ZL misses its
100-pair support floor. In IT the observed length-changing
rate is 374.634 per 1,000 compatible adjacent pairs, versus
GENERAL 237.282 and STRETCH 207.879. For literal stretch the
observed IT rate is 168.566 versus STRETCH 93.074. No joint
panel passes. These models supply word lengths and edges
and assign probability to the remaining spelling only.
Typed i/e operations have no established physical or semantic
interpretation from this comparison.

Both phases used the pinned E008 derived TRAIN archive once,
with the two passes closed. Producer 34.32 s and auditor
37.98 s under 242 MB. No protected, raw, image, outside input,
old result payload or native retry.
