# E1824 — Distance leaves the copy-adjusted edit contrast unresolved

## In plain language

We compared words on nearby and distant lines of the same
page. The comparison matches both recorded word widths
and uses the actual page vocabulary. The score is designed
so that merely increasing the share of exact copies does
not change the expected value under the pair benchmark.
It can still detect a preference for distinct variants.

Distant lines had more one-edit relatives at the point
estimate after this adjustment. The group ranges include
zero and the frozen test leaves the direction unresolved.
Next ask whether a pair of neighboring words recurs on
another line with one word unchanged and the other edited,
more often than their separate rates predict.

## Frozen evidence

**UNRESOLVED_COPY_ADJUSTED_DISTANCE**, all four support
gates pass. Both views agree on retained editorial order
for 87 pages. All 41 groups with cross-line opportunities
remain in the ledger. The matched comparison uses 21
physical groups. Each group weights comparable width
shapes by the lesser number of near and far opportunities.

| Units | Matched opportunities per distance | Distinct edits near / far | Near − far | All group deletions |
| --- | ---: | ---: | ---: | ---: |
| EVA | 4,967 | 1,046 / 2,965 | −.051600 | [−.076502,−.029180] |
| STA1 | 5,405 | 1,161 / 3,268 | −.035765 | [−.060470,−.012553] |

The edit counts are actual unweighted events in retained
shapes. Both views give identical point estimates and
deletions. Their independently seeded group ranges cross
zero. The ranges together span [−.153751,+.041792] in
EVA and [−.143802,+.059882] in STA1. These limits leave
both directions possible. Editorial order is supplied.
The reference tests a conditional pair score with fixed
stock and widths. It does not determine inscription order,
historical copying, word meaning or language.

E1458 also uses fixed page stock to study relatives. It
tests separated positions **within** a line for one-sign
length changes. This test compares **across** nearby and
distant lines for all one edits, with two exact widths and
the exact-copy adjustment. E1458 was reconciled after the
freeze and neither study's scope or result changes.

## Audit and closure

**AUDIT_PASS**, maximum delta 2.78e−17 in a group range.
Producer 8.87 seconds and auditor 15.27 seconds, under
100 MB. Both E008 derived TRAIN passes closed.
Freeze `54adf0f69ebe9753a1e7afdc541a4bf538028d2c`.
[Protocol](../experiments/E1824_COPY_ADJUSTED_LINE_DISTANCE_PROTOCOL.md)
and closure.
