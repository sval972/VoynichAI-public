_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1241 — The matched exchange detects whole-form reuse in the historical control

## Plain language

We applied the spelling exchange to two editions of the same
expands them. We matched pairs so swapping endings kept the
local spelling and stopping events unchanged in both readings.
We then checked how often the actual and exchanged spellings
appeared on other pages.

The actual spellings recurred far more often than the exchanges
in both readings. The advantage differed little between the
abbreviated and expanded forms. This shows that the diagnostic
can detect whole-form structure in one known historical text.
The Voynich result remains unresolved. The corpora differ in
their alphabet, vocabulary, matching and eligible populations,
so this comparison cannot reject a language explanation for
the manuscript.

Next check whether merging less common historical codepoints
into one class can substantially reduce the historical signal
on exactly the same pairs.

## Frozen results

Freeze `5030a68e78`. `HISTORICAL_ATTESTATION_GAIN`, independent
`AUDIT_PASS`. The comparison retained 295 pairs in 112 pages
where both readings change under exchange.

| Reading | Original attested | Exchanged attested | Equal-page gain and 95% resampling range |
| --- | ---: | ---: | ---: |
| FAC | 378/590 | 63/590 | .5773 [.5290, .6272] |
| DIPL, primary | 382/590 | 70/590 | .5720 [.5224, .6229] |
| FAC minus DIPL | | | .0053 [−.0040, .0145] |

All 59,158 accepted records and 4,068 exclusions remain in the
ledger. Six checks passed, with producer 5.78 s and auditor
6.57 s. Two exact historical archive passes closed. No native
or protected data were opened. This is a control on the
diagnostic, with no manuscript reading or certified breakthrough.
See the [protocol](../experiments/E1241_HISTORICAL_SPELLING_EXCHANGE_PROTOCOL.md)
and closure.
