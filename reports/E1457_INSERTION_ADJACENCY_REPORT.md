# E1457 — Adjacent length variants under fixed line inventories

4 November 2026, cycle 77 block 3. `UNRESOLVED`, independent
`AUDIT_PASS`. Registered in `5261add607`.

## Plain-language account

We asked whether two words that differ by a single added
sign tend to sit next to each other. We compared the observed
order with a reference that keeps every word on the same
line, leaves the first and last words in place, and permits
interior words to trade positions only with words of the same
length. This gives an exact expected count of adjacent pairs.

One transcription contained 108 such pairs and the reference
expected about 106. The other contained 271 and the reference
expected about 262. With equal weight per manuscript group,
the estimated excess was slightly negative in the first view
and slightly positive in the second. Both uncertainty ranges
include zero. The study leaves the contribution of immediate
ordering unresolved. It cannot explain how the words reached
the same line. A distinct next comparison can test whether
related words share a line more often than their page's word
stock and the shape of each position predict.

## Frozen results

| Witness | Eligible adjacent positions | Observed | Exact mean count | Variable positions / groups | Equal-group residual per 1,000 [95% interval] | Pooled residual per 1,000 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ZL | 1,658 | 108 | 105.884127 | 310 / 32 | −1.415465 [−11.869405, +10.088091] | +1.276160 |
| IT | 4,344 | 271 | 261.502778 | 847 / 39 | +1.323068 [−6.395761, +9.096247] | +2.186285 |

Both witnesses pass the 100-opportunity/15-group support gate.
There are 25/50 forced hits and 1,323/3,447 forced misses. All
eligible opportunities, including those fixed by the reference,
are retained across 43/44 scored groups. Both directional rules
miss. ZL's interval extends beyond the ±10 equivalence margin,
so the joint small-residual rule also misses.

The producer weighted distinct shorter forms by occurrence
count and deduplicated each longer word's possible deletions.
The auditor enumerated labeled donor pairs and used a separate
insertion matcher. Both reproduced the exhaustive owned shuffle
check, all E1456 line/boundary/opportunity/hit totals and every
native reference numerator and denominator. The bootstrap
endpoints agree within 2 × 10⁻¹⁵. Four derived TRAIN passes are
closed. Each phase took under a second.

The analysis uses literal transcription signs, with repeated
sign ambiguity retained by counting the word pair once. The
interval reflects variability across reused physical groups.
The two transcriptions are related views of the same manuscript.
No language, decipherment or intermediate breakthrough is established.

[Protocol](../experiments/E1457_INSERTION_ADJACENCY_PROTOCOL.md) · Closure
