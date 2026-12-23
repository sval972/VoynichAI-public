# E1833 — Initial-q variants give no reliable next-word advantage

## In plain language

We asked whether examples with an initial `q` added or
removed can predict the word that follows. The control
used a different but similar donor word. Both models
received equally many examples from the same training
groups and matched widths, roles and edge marks. They
predicted a complete next word or an unseen category.

The q alternate led the matched control at the point
estimate in both readings. Neither difference met the
frozen criterion. Both models gave too much probability
to words in the donor pools. The evidence does not
establish that the spellings function as interchangeable
words. Next test a different kind of dependence. A stable
page vocabulary predicts that a role contrast in opening
and closing marks cannot systematically reverse across
matched lines.

## Frozen evidence

**UNRESOLVED_INITIAL_Q_CONTEXT**. Both support gates
pass. ZL has 937 queries in 36 physical groups and 87
different donor odds. IT has 2,855 queries in 43 groups
and 342 different donor odds. The two toggle directions
contribute 369/568 ZL and 1,379/1,476 IT. Unknown next
words remain in the score (174 and 456 respectively).

| Reading | Alternate − control | Alternate − baseline | Donor event excess confidence |
| --- | ---: | ---: | ---: |
| ZL | +.084024 [−.004743,+.243051] | −.079949 [−.176931,+.080319] | +.123455 |
| IT | +.013578 [−.058723,+.102378] | −.265747 [−.324681,−.179403] | +.201869 |

Contrasts are equal-group bits per matched query. Group
ranges for the alternate advantage cross zero in both
readings. The control loses to BASE with negative upper
endpoints in both. The donor models reserve identical
probability for the union of their observed successor
words. That event occurs in 93 ZL and 381 IT queries, and
the model prediction exceeds it by more than the .08
calibration tolerance in both views and all deletions.
This applies to the specified one-q rule and forecast.
It supplies no physical unit, language or reading.

## Audit and closure

**AUDIT_PASS**, maximum delta 5.55e−17. Producer 3.74
seconds and auditor 12.57 seconds, under 104 MB. Both
exact E008 derived TRAIN passes closed. No raw, images,
protected or outside data. Freeze
`9e57e55fbc6dd42ecdd7df9864b3659b00155c16`.
[Protocol](../experiments/E1833_INITIAL_Q_SUCCESSOR_TRANSFER_PROTOCOL.md)
and closure.
