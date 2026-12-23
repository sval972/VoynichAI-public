# E1781 — Edit locations leave both specified laws possible

## In plain language

We asked where words that differ by one edit are changed.
We held the numbers of substitutions and length changes
fixed so that a model could not match the pattern just
by predicting a different mix of those operations. For
length changes, we kept every position that can produce
the observed shorter form.

About 56.6% of the observed changes are at word ends
after giving physical groups equal weight. The two
specified laws and their mixtures can reach that share.
This test gives no evidence for a distinct preference
for changing word beginnings or endings. Next test
whether the excess of one-edit neighbors extends across
different line roles, where the marginal word laws differ.

## Evidence and limits

The aligned observation gives 4,813 one-edit matches in
35 physical groups, with 2,260 EDGE and 2,553 INNER.
No observed matched edge permits both a terminal and
interior edit under the literal rule. Candidate positions
for the entire off-fold edge graph, including ambiguous
positions, remain in the exact result archive.

| View | Operation-matched terminal share | Attainable range |
| --- | ---: | ---: |
| ZL | .56556 | [.53231,.68608] |
| IT | .56556 | [.55657,.72882] |

All full and deletion panels stay open at the frozen
.05 margin and guard. Substitutions contribute 1,088
terminal and 968 interior matches. Length changes
contribute 1,172 and 1,585, respectively. Neither
descriptive operation panel violates the fixed margin.

The bound gives both laws freedom to mix separately
within each stratum while conditioning on the observed
number of unambiguous edits. It makes no claim about the
total edit rate, which is a different test. The literal
EVA units and shared aligned observations do not establish
physical signs, historical operations or meaning.

Byte-identical AUDIT_PASS. Two E008 TRAIN passes closed.
Producer 21.90 s and auditor 22.47 s, each under 131 MB.
No protected, raw, prior outcome or outside access.
[Protocol](../experiments/E1781_CROSS_LINE_EDIT_POSITION_PROTOCOL.md)
and closure.
