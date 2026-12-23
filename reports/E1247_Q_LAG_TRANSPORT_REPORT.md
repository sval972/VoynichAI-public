# E1247 — Leading-q lag comparison on reused validation pages

4 November 2026. Cycle 35 block 3. Freeze `be1f94c5fc`.
Outcome `UNASSESSABLE_LAG_SUPPORT`, independent `AUDIT_PASS`.

## Plain-language account

The test asked whether a Voynich word is more likely to start with the
transcribed sign q when the immediately preceding word ends in y or when
the word two places back ends in y. It compared otherwise matching spellings
on the same page and in the same line position, using two transcriptions
separately. Both had to supply at least 30 occurrences in matching sets where
q usage varies. ZL supplied 18 and IT supplied 106. The independent check
reproduced those counts, so the study stopped before calculating an effect.

The apparent preference for the immediate word in the earlier training
comparison remains unresolved on these pages. A future comparison should
test a different prediction with an evidence base large enough to distinguish
the competing mechanisms in both transcriptions.

## Evidence and scope

| Transcription | Admitted lines | Opposing donor endings | Variable targets | Variable strata | Variable groups |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL EVA | 307 | 653 | 18 | 8 | 4 |
| IT EVA | 668 | 1,541 | 106 | 30 | 6 |

The minimum per transcription was 30 variable targets, six variable strata
and four groups. The ZL target count was the sole failing support component.
The fixed two-transcription gate precluded scoring either transcription. All
four compressed output digests and both receipts were independently verified
against the closure. Producer and auditor outputs are byte-identical within
each transcription.

The first word was unavailable in the derived ledgers. Eligibility could be
checked for the observed tail, so population equivalence to E1245 remains
unassessed. The 17 validation groups had prior exposure. Each exact E1111
ledger was read once by the producer and once by the auditor. These four
passes are closed. E1245's original source-audit failure remains recorded
and E1246 remains a saved-number check. There is no new intermediate
breakthrough or decipherment evidence here.
