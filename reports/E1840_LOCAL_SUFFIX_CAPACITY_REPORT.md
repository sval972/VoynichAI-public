# E1840 — Earlier words on the same page rarely supply unfamiliar endings

## In plain language

Perhaps a writer made an unfamiliar word at the end of a
line by taking the start of an earlier body word and
changing its ending. We allowed any earlier body word on
the same page, even one that was itself unfamiliar, and
let the writer add, drop or change up to two signs at the
end while keeping at least two initial signs.

Even with that freedom, only 17–23% of unfamiliar line
ends had a possible donor. We found no reliable advantage
for earlier over later lines after matching donor
opportunities, and one transcription lacked enough
matches in one sign system. The results leave room for
unseen roots or longer changes. Next test whether line
role is predictable from the retained beginning itself.

## Frozen evidence

**LOCAL_MAJORITY_EXCLUDED** in all four views. Novelty
uses the unchanged E1839 definition and the same 258 ZL
and 492 IT final occurrences. E1839's first prose report
said 256 for ZL. Its stored state counts, percentages and
decisions were correct. The prose and registry are
corrected here with the original commit preserved.

| View | Same line | Earlier other line | Union | Equal-group union [resample range] |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | 16 | 38 | 43/258 | .1141 [.0684,.1647] |
| ZL STA1 | 22 | 40 | 49/258 | .1377 [.0869,.1928] |
| IT EVA | 22 | 92 | 99/492 | .1402 [.0993,.1865] |
| IT STA1 | 28 | 104 | 115/492 | .1586 [.1109,.2105] |

The same-line and earlier-other-line sets can overlap.
The union includes unchanged donors, which cover only
three ZL and four IT occurrences in each map. All group
deletions remain below .5. This bound addresses the
specified earlier observed stock and required retained
prefix. The local and familiar-stock hypotheses overlap,
so their coverage fractions cannot simply be added as
evidence of a mechanism.

The ZL EVA matched direction comparison lacks the required
15 later matches. ZL STA1 and both IT maps meet support,
with earlier-minus-later estimates +.00087, −.00571 and
−.00881 and ranges crossing zero. The test leaves
chronological donor selection unresolved.

## Audit and closure

AUDIT_PASS, maximum delta 2.78e-17. Both exact TRAIN passes
closed. An invented-only failure from a shadowed name was
corrected and requalified before freeze. Original retained.
No raw, protected, images or outside data were accessed.
Freeze 4a686a07dcdf9957bc315b4287046ec2f3c0ddeb.
[Protocol](../experiments/E1840_LOCAL_SUFFIX_CAPACITY_PROTOCOL.md)
and closure.
