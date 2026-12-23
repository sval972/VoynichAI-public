# E1902 - Edge-sign scores agree across matched transcription fits

## In plain language

We trained two edge-sign models, one from each Voynich
transcription, using the same manuscript lines for fitting.
We tested them on held lines where the transcriptions agreed
on every letter and break. Both saw the continuous string
and had to reconstruct the complete set of recorded spaces.

Both models predicted the recorded breaks much better than
the width-only baseline. Their probability scores were nearly
identical. The uncertainty in the difference in exact recovery
was slightly wider than the preset equivalence margin. So
both carry useful information on the agreed lines, while the
full portability criterion stays open. Next test whether q
and y account for most of the usable edge information.

## Frozen evidence

The strict inventories contain 679 common loci. They agree
exactly at 423 lines in 43 groups. The 52 common loci with
identical letters but different cuts and the 204 with different
letters have no held scores. Another 3 loci are ZL-only and
896 IT-only. These counts match the strict totals from E1900.
Each matched training fold has at least 2,731 paired edge
opportunities per fit. There are 2,921 recorded query cuts.

| Model | Complete log score, bits per original word | Exact lines | Cut Brier |
|---|---:|---:|---:|
| WIDTH | -2.31861 | .01868 | .13857 |
| ZL_EDGE | -.68359 | .38305 | .03312 |
| IT_EDGE | -.68394 | .36945 | .03332 |

The two edge law gains over WIDTH are +1.63502 [1.52258,1.73952]
and +1.63467 [1.51762,1.73976] bits. The exact recovery gains are
.36437 [.29776,.43622] and .35076 [.28510,.41952]. Both gain
requirements clear their frozen margins at the point and every
group deletion. Physical groups receive equal weight.

The ZL minus IT score gap is +.00035 [-.00315,.00379] bits and
the deletion range is [-.00014,.00108]. This meets the .025
equivalence band for scores. The exact recovery gap is +.01361
[-.01081,.03538]; its upper endpoint exceeds .03. Both deletion
extremes are within .03. The joint frozen decision is
**CROSS_WITNESS_EDGES_BOTH_EDGE_INFORMATIVE**.

The same physical material appears in both transcriptions.
The comparison holds the alphabet, widths, count rule and
fitting locus coverage fixed. It tests agreed held lines.
It provides no evidence about which record is preferable
in a disagreement or about physical word separation.

## Audit and closure

Independent AUDIT_PASS, maximum difference 1.42e-15.
Producer 13.5 seconds and auditor 13.7, both below 97 MiB.
Both exact TRAIN journals and outputs verified. Both passes
closed. No protected data or natural contested query used.
[Protocol](../experiments/E1902_CROSS_WITNESS_EDGES_PROTOCOL.md)
and closure.
