# E1819 — The product-state limitation also occurs in known historical writing

## In plain language

We used the same sampling and vocabulary rules to compare
the Voynich training text with a known historical edition.
The test asks whether independent choices at positions in
a shared spelling family can produce the observed balance
of one- and double-edit relatives.

Both historical forms exceed the model's ceiling under the
relative rule. The Voynich point gap stays positive after
every deletion, but the group range narrowly crosses zero.
The earlier role-specific Voynich result remains a constraint
at its own scope. This comparison shows that the limitation
also occurs in this edition of known writing.

Next test a different family. Four spellings can form a
chain of three one-edit links with no extra links. A shared
state using that chain predicts a different pair and triple
balance from a state with independent positions.

## Frozen evidence

**NATIVE_OPEN_HISTORICAL_OBSTRUCTED**, **AUDIT_PASS**.
All four support gates pass. The native frame has 1,987,284
center contexts in 35 groups. Both historical forms have
13,879,746 in 123 page events. The native readings share
the same strictly aligned words and exact additive-one
marginal. Historical words and fits remain separate.

| Reading | One-edit rate | Double-edit rate | Gap as share of one-edit rate | Adjusted gap and group range |
| --- | ---: | ---: | ---: | --- |
| ZL EVA | .057673 | .009929 | .360143 | +.015003 [−.000169,+.029736] |
| IT EVA | .057673 | .009929 | .360143 | +.015003 [−.000186,+.030304] |
| Historical facsimile | .004580 | .000118 | .414176 | +.001439 [+.000935,+.002014] |
| Historical diplomatic | .003870 | .000073 | .532130 | +.001672 [+.001271,+.002138] |

The adjusted gap subtracts one tenth of the observed
one-edit rate as a relative margin. It exceeds zero in
all deletions in all four readings. Only the historical
lower group endpoints also exceed zero. The study uses
one historical edition in two forms and a role-neutral
cohort. It establishes neither a general property of
historical texts nor a Voynich language.

Freeze `f59d597d2367421dbe5aa28f36605f51eb70124d`.
Four exact derived TRAIN and historical passes closed.
Producer 18.34 s, auditor 21.42 s, under 327 MB, maximum
audit delta 2.99e−19.
[Protocol](../experiments/E1819_HISTORICAL_PRODUCT_SUPPORT_CONTROL_PROTOCOL.md)
and closure.
