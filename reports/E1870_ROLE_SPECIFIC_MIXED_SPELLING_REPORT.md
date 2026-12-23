# E1870 - The mixed spelling gain extends to the body of the line

## In plain language

The mixed whole-word and edge-fragment forecast did well on line
endings. We tested whether it also helps on unfamiliar body words.
The same model scored both roles and was trained with equal weight
for each. The comparison matched body and final words on the same
page and at the same width under two ways of counting signs.

The model improved forecasts in both positions. The extra gain at
line endings passed in IT and remained uncertain in ZL. The whole-word
component showed a stronger line-ending tendency than the fragments,
although matching only by physical group weakened the ZL result.
This makes it harder to explain the entire forecast advantage as a
line-ending process. Next compare fragments from one known longer word
with fragments drawn from separate words at the same lengths.

## Frozen evidence

**ROLE_SPECIFIC_MIX_OPEN**. Both primary supports pass. Effects are
equal physical-group means in bits per novel word. Body includes
second and interior positions. First words only veto novelty.

| Witness | Groups / pages / matched weight | MIX body [range] | MIX final [range] | Final minus body [range] |
|---|---:|---:|---:|---:|
| ZL | 24 / 41 / 118 | +1.41192 [.88986,1.99205] | +1.81696 [1.15577,2.53754] | +.40504 [-.33590,1.06931] |
| IT | 37 / 61 / 300 | +1.35012 [1.03733,1.71157] | +2.12807 [1.41693,3.07241] | +.77795 [.08025,1.57110] |

Both role gains are positive and exceed .10 in both views. Their
difference clears the full held rule only in IT. The ZL range also
exceeds the comparability band. The group-only sensitivity estimates
+.09293 [-.74448,.77592] and +.80904 [.09285,1.68287] for MIX.

| Single branch | ZL final minus body [range] | IT final minus body [range] |
|---|---:|---:|
| WHOLE | +.66598 [.07299,1.31698] | +.84452 [.14985,1.67877] |
| EDGE | -.12537 [-.84200,.39990] | +.26517 [-.36579,1.00538] |

The branch contrasts are secondary. The ZL group-only WHOLE contrast
is +.25220 [-.46772,.98675]. Match strata discard body/final
occurrences 742/124 ZL and 1,180/158 IT when the opposite role
is absent at both widths. Matched stratum weights are minima of
the role counts. The direct forecasts are conditional on observed
width and the strict transcription. No original cut or meaning
is identified by the role comparison.

## Audit and closure

Independent AUDIT_PASS, maximum difference 1.78e-15. Producer 22.9
seconds and auditor 25.4. The initial invented run caught an incorrect
assumption about the second-position role code. Both invented runs
passed after that correction and before freeze. Both exact E008
derived TRAIN passes closed. No historical, protected, raw, images
or outside access. [Protocol](../experiments/E1870_ROLE_SPECIFIC_MIXED_SPELLING_PROTOCOL.md)
and closure.
