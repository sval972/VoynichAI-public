# E1881 - Recorded spacing alone can reverse the orientation gain

## In plain language

The earlier worst-case test could choose complete readings from
either transcription. We asked whether switching transcriptions
was necessary to reverse the orientation result. We first kept
every recorded ZL letter fixed and chose only among complete ZL
spacing options. Then we allowed one transcription per manuscript
group, and finally allowed switching by line.

Spacing choices alone can reverse the point estimate in both
fixed fits. The combined reversal is slight in the ZL fit and
its uncertainty range crosses zero in both fits. The uncertain
lines alone give a much stronger worst-case reversal. Switching
transcriptions can lower the estimate further, but is unnecessary
for that outcome. This concerns the recorded options and fixed
models. Next test whether the mixed spelling benefit differs
at marked and ordinary line junctions after matching width and novelty.

## Frozen evidence

**NESTED_READING_SPACING_SUFFICIENT** on the combined and new-only
rosters. The full choice set reproduces E1879's exact points.
Both scopes use the same group mask for all three reading sets.
Numbers are exact quantized extrema in bits per novel body word.

| Fit / panel | ZL spacing lower [range] | One witness per group lower | Mixed lower |
|---|---:|---:|---:|
| ZL combined | -.00459 [-.32214,.24978] | -.03811 | -.08534 |
| IT combined | -.12864 [-.43144,.11885] | -.18389 | -.23326 |
| ZL new only | -.58971 [-1.17543,-.12816] | -.64284 | -.69468 |
| IT new only | -.77710 [-1.35024,-.28642] | -.80512 | -.86142 |

Combined ZL-only upper points are +.48959 and +.38278. The
new-only upper points are +.40537 and +.17179. Hence there are
both favorable and unfavorable admissible complete readings.
The combined point reversals exceed the half-millionth-bit
rounding guard but do not satisfy the robust negative criterion.
Both new-only lower endpoints pass the robust negative rule
for the minimizing selections.

Allowing a coherent alternative witness lowers the combined
lower point by .03351 and .05525 bits. Allowing switching
within groups lowers it by another .04723 and .04937 bits.
Every nested inequality is verified on the same physical groups.
All attained choice certificates are retained. No claim follows
about which reading is original or what would happen after refitting.

## Audit and scope

Independent AUDIT_PASS, maximum difference 1.78e-15. Producer
26.5 seconds and auditor 29.6. Both exact E008 derived TRAIN
passes closed. No raw, protected, historical, image or outside
access. [Protocol](../experiments/E1881_SPACING_VERSUS_WITNESS_BOUNDS_PROTOCOL.md)
and closure.
