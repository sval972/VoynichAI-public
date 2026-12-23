# E1832 — Neither directed edit-copy law predicts spelling order reliably

## In plain language

For pairs of similar words on consecutive lines, we gave
each model both words and asked which one appeared first.
The forward rule chooses an earlier word and edits it.
The reverse rule starts with the later word. A separate
model uses the ordinary word frequencies for the two
positions. All three learn from other physical groups.

The reverse rule consistently scored worse than even
odds. The forward rule also fell below even odds in
IT. Both directed rules were too confident in all four
panels. The frequency model beat both directions in IT,
but did not reliably beat even odds. This gives no
support for the tested transfer direction. The next test
looks for a more specific shared spelling behavior.
It asks whether toggling an initial `q` preserves clues
about which complete word follows.

## Frozen evidence

**UNRESOLVED_EDIT_ORIENTATION**. All four support gates
pass. ZL has 181 and 183 eligible edit pairs in 26 groups.
IT has 1,090 and 1,096 in 39 groups. Different word
budgets and changed eligibility across the two sign
maps are retained. Values below are equal-group held
bits per pair. Ranges in brackets are group draws.

| Witness and units | Forward − blind | Reverse − blind | Marginal − blind |
| --- | ---: | ---: | ---: |
| ZL EVA | −.072554 [−.189413,+.037574] | −.327994 [−.549320,−.146343] | −.134615 [−.243346,−.038331] |
| ZL STA1 | −.089679 [−.213740,+.032257] | −.318231 [−.547622,−.121876] | −.134866 [−.250588,−.034103] |
| IT EVA | −.166758 [−.264637,−.069605] | −.279594 [−.482806,−.116022] | −.032881 [−.107734,+.039006] |
| IT STA1 | −.167316 [−.270583,−.066896] | −.281723 [−.480767,−.118871] | −.033041 [−.111937,+.038874] |

Both IT marginal comparisons against the directed laws
pass. Their respective margins over forward are +.133877
and +.134275. No winner passes the full rule. Directed
top-choice confidence exceeds observed accuracy by .112
to .249. The test assumes a uniform edit neighborhood
in the familiar equal-width stock. Its failure leaves
other kernels, mixtures and word-dependent transfer
open. Editorial order is supplied and does not establish
writing direction. No historical interpretation follows.

## Audit and closure

**AUDIT_PASS**, maximum delta 1.11e−16. Producer 5.65
seconds and auditor 6.85 seconds, under 102 MB. Two
E008 and four E1108 exact derived TRAIN passes closed.
No raw, images, protected or outside data. Freeze
`f9e3ccdd621c1428eed8bfa7d68c8122d7d4c58e`.
[Protocol](../experiments/E1832_HELD_EDIT_ORIENTATION_PROTOCOL.md)
and closure.
