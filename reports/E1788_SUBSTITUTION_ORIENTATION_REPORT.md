# E1788 — Too few adjacent substitutions for the joint direction test

## In plain language

We supplied two adjacent words that differed at exactly one sign
and asked which came first. One model used each slot's ordinary
spelling preferences. A second also learned whether a particular
sign substitution usually ran in one direction. The test compared
both with equal odds for either order.

ZL yielded 52 eligible pairs in EVA and 76 in STA1, below the
registered minimum of 100 in each. IT had enough pairs, but the
direction term showed little advantage over the slot model.
The independent audit also failed when nearly identical numbers
around 0.5 landed in different diagnostic bins. The study therefore
leaves direction open. Park this sparse task and consider an
ordering prediction about chains of related words across lines.

## Frozen outcome and audit

The producer and auditor candidate both reported UNASSESSABLE.
The formal result is **UNASSESSABLE_AUDIT**, and the original audit
failure is preserved. The table reports the candidate support and
IT scores for diagnosis only, in equal-group bits per eligible pair.

| Reading and units | Groups | Pairs | Covered off fold | Direction minus position [range] | Direction minus equal odds [range] |
| --- | ---: | ---: | ---: | --- | --- |
| ZL EVA | 21 | 52 | 22 | Below support | Below support |
| ZL STA1 | 26 | 76 | 36 | Below support | Below support |
| IT EVA | 32 | 125 | 77 | +.00063 [−.02471,+.02510] | −.08861 [−.19872,+.01599] |
| IT STA1 | 37 | 190 | 110 | −.00352 [−.01718,+.01115] | −.13680 [−.24452,−.03928] |

A postmortem used only the two already written result archives.
It found 14 law-by-pair boundary assignments at 0.5, and the
maximum continuous difference outside calibration was 2.37e−12.
The bin mismatch comes from comparing rounded floating-point
probabilities at a hard boundary. The postmortem preserves the
frozen comparator and its failure. It supplies no directional
decision, physical sign identity, language or meaning.

Both derived E008 TRAIN passes are closed. Producer and auditor
took 5.51 and 5.42 seconds, with peak usage below 108 MB. No native
rerun, raw source or protected access. [Protocol](../experiments/E1788_SUBSTITUTION_ORIENTATION_PROTOCOL.md)
and closure with exact boundary rows.
