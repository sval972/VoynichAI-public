# E2070 — Same-width page readings retain a material recorded order cost

## In plain language

The two Voynich transcriptions sometimes spell a position
differently while recording the same number of signs. We
compared shared lines that agree on word count and both ways
of counting signs at every word. For each retained page we
then let the model use whichever complete reading and system
of units gave it the smallest ordering cost.

Keeping recorded order still required about five additional
independent starts per 100 words compared with rearranging
the same page's words freely. The difference also survived
on the pages with differing spellings. Much of the cost
concerns the line where a spelling first occurs. Next test
whether the recorded order uses fewer independent starts
than a fair comparison that moves complete interior lines
only among locations with the same word count.

## Frozen evidence

Of 679 shared original strict lines, 530 agree on each original
word width in both maps. The others differ in word count (95),
typed widths (35) or canonical widths given the typed match (19).
Another 37 matching lines fall on 25 pages with fewer than three
eligible lines. No retained page has a contradictory line order
between the records. The roster is 493 lines and 4,089 shared
word positions across 57 literal pages and 35 physical groups.
Forty-three pages have an eligible spelling disagreement, with
111 affected slots. These strict shared layouts are a subset
of both original inventories.

| Contrast | Positions / pages / groups | Exact pooled numerator | Equal-group percentage points [range] | Decision |
| --- | ---: | ---: | ---: | --- |
| Total minimum | 4,089 / 57 / 35 | 293 | +4.753 [3.564, 5.924] | POSITIVE |
| First-line placement minimum | 4,089 / 57 / 35 | 256 | +3.940 [2.751, 5.108] | POSITIVE |
| Span from minimum to maximum | 4,089 / 57 / 35 | 127 | +3.242 [2.293, 4.234] | OPEN |
| Minimum on pages with spelling disagreements | 3,470 / 43 / 27 | 264 | +5.251 [3.846, 6.531] | POSITIVE |

Each of four options on the same literal page uses its whole
retained transcript and one unit system. Because the model
starts pages independently and the denominator is shared,
summing per-page minima reaches the exact overall lower
envelope. The minimum is 293 additional starts across the
matched roster. Changing which options are supplied may still
affect the size of the cost. The spread is OPEN at the
three-point margin. The finding establishes no preference
between physical readings. These are finite assumptions on
one strict TRAIN corpus, with correlated transcriptions and
unknown omitted forms. The result does not identify writing
chronology, a language or a certified intermediate breakthrough.

## Verification and disposition

Freeze `b447c5612dd3777bf26153f4e99280cd0682f726`. Exact AUDIT_PASS and identical
result digest `f9c90f7d9520ea71ae9d59eb0d3f974fd147f0e0c691ec195828a02441b46584`. Producer 2.115 s, auditor 1.587 s,
both under 102 MiB. Encoded result 45,439 bytes.
Independent roster join, ordinary edit geometry, all four
fresh-start certificates, page-choice bounds, and every group
range agree. Both exact E008 TRAIN phases are consumed and
closed. No raw, outside, image or protected material entered.
[Protocol](../experiments/E2070_PAIRED_PAGE_ORDER_FLOOR_PROTOCOL.md) |
Closure
