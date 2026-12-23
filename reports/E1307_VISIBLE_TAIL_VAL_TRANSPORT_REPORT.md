# E1307 — The visible-tail bridge gain did not carry reliably to reused validation

4 November 2026. Cycle 47 block 2. Freeze `c6b28e33b1`.
Outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

On the training pages, a spelling two signs away from an earlier
word was easier to predict when a third spelling connected the two
by changing one sign at a time. We asked whether that advantage
would carry to other leaves after fixing the rules. We used only
words after the first word of each line and compared the bridge
rule with an ordinary spelling model and a rule favoring the
absence of a bridge.

Both transcriptions supplied enough pairs to score. The bridge
rule scored slightly below the ordinary model in ZL and slightly
above it in IT when each leaf counted equally. Neither difference
was clear. When every pair counted equally, the ordinary model
scored higher in both. This limits the case for a bridge advantage
across leaves. The earlier training gain remains an observation
in that material, and the test leaves open what produced it.

These leaves were previously evaluated, and both transcriptions
describe the same manuscript. This result meets no intermediate
breakthrough standard. Close this validation comparison. On TRAIN,
check whether the existence of both possible one-step paths predicts
a different result from either path alone. First check whether
that comparison is already covered or is too sparse to distinguish
a two-route production model from a simple earlier-neighbor effect.

## Frozen evidence

| EVA view | Admitted lines | Paired targets | Donor-target pairs | Groups with pairs | Mutable bridged / unbridged |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | 307 | 328 | 658 | 14 | 120 / 231 |
| IT | 668 | 2,077 | 5,082 | 17 | 1,147 / 1,976 |

| Contrast, bits per pair | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| BRIDGE minus BASE | −.00878 [−.04119, +.02201] | +.01192 [−.01606, +.04281] |
| BRIDGE minus UNBRIDGED | +.01918 [−.04190, +.07694] | +.07893 [+.02313, +.14184] |
| UNBRIDGED minus BASE | −.02796 [−.05679, +.00181] | −.06701 [−.09976, −.03692] |

Pooled BRIDGE minus BASE is −.04435 in ZL and −.02438 in IT.
The corresponding E1306 TRAIN equal-group values were +.02740
and +.02137. The fixed rule required a gain above .01 bits and
a positive lower bound against both rivals in both views.
No model passed. In IT, BRIDGE still beats the opposite tilt,
while BASE and BRIDGE remain unresolved. Distinct numeric line
identifiers govern the donor pool. They supply no independently
verified physical chronology.

Four authorized derived E1111 ledger passes and eight exact
TRAIN archive passes are closed. No new fit or access to the
manuscript images, raw corpus, f57, STA, other validation, FINAL
or provider TEST. A deterministic hash assigned each group to
one archived TRAIN fit for both views. The redacted outputs
retain occurrence identities, counts, flags and scores. Both
independent parser and numerical paths agreed within tolerance.
Fourteen owned checks passed. See [the protocol](../experiments/E1307_VISIBLE_TAIL_VAL_TRANSPORT_PROTOCOL.md)
and the exposure and closure record.
