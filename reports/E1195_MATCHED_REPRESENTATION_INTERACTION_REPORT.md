# E1195 — The matched representation check misses its joint criterion

## Plain language

Could the interior spelling result depend on treating some typed letter strings
as single glyphs? We compared that grouping with literal EVA. We scored the
same positions under both readings, using only triples made of letters that
never occur inside a compound. At each position both predictors assigned
probabilities over the same twelve possible output letters.

In IT, the pair-specific rule improved prediction under both readings. In ZL,
the uncertainty ranges included zero under both. The joint criterion therefore
missed. This leaves robustness on the matched subset unresolved. It cannot
tell us whether compound grouping caused the original effect, because the
grouped model itself missed the joint criterion on the narrower target.

The next useful step is to split the original score into predictions of which
symbol set comes next and predictions of the individual symbol within that
set. This can use stored numeric counts and show what the matched check removed.

## Results and verification

Freeze `f4697cd5c4`. Both support gates passed. ZL had 4,977 exact matched
positions and 37 groups with at least ten targets. IT had 11,538 and 41. The
common alphabet was `a d e g i l m n o q r y`. Fit each representation on its
full interior inventory, then normalize its predictions over the common alphabet
for these scored positions. Targets match by codepoint offset and word identity.

| Witness | Representation | FULL − SEPARABLE, bits per matched glyph | Paired group range | Pooled |
| --- | --- | ---: | ---: | ---: |
| ZL EVA | Grouped | .011565165 | [−.070925032, .066848327] | .053176952 |
| ZL EVA | Literal | .000320784 | [−.077260451, .052089313] | .037673697 |
| IT EVA | Grouped | .027938563 | [.014487381, .040962843] | .023670127 |
| IT EVA | Literal | .020194583 | [.007085397, .033022846] | .014311947 |

`MISSED` with independent audit pass. No pooled substitution or favorable
subset was used. Seven source-free checks passed. The audit verified exact
positions, fitted counts, conditional rows, line and group scores and paired
draws. Producer 3.460 s and auditor 4.044 s. Four TRAIN passes closed. The
matched support and renormalized outcome alphabet differ from E1193 and E1194.
This neither reverses those results nor establishes an effect in other units.
No validation or manuscript images were opened. See
[the protocol](../experiments/E1195_MATCHED_REPRESENTATION_INTERACTION_PROTOCOL.md),
results and
exposure closure.
