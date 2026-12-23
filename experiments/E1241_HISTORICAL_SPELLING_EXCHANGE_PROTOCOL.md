_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1241 proposal — Exact spelling exchanges in paired historical readings

Cycle 34 block 3. See
[the decision packet](20261104_CYCLE34_HISTORICAL_EXCHANGE_DECISION.md).
The draft and invented checks open no source payload.

used by E1200 and E1218. SHA-256
`3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d`.
The history lookup missed the bounded index. Reconcile E013,
E274, E1200 and E1218 identities and prior scopes. Retain all
59,158 accepted paired records and 4,068 exclusions, all 123
page events, and separate abbreviated FAC and expanded DIPL
spellings. Use exact Unicode codepoints and original historical
page hash folds. No extra raw or document access.

Pair occurrences within each page using at least five codepoints
and equal length, codepoints two and three, and final codepoint
in both readings. Within a matched bucket pair the first
unused record with the earliest unused record having a different
first codepoint in each reading. Use stable record IDs. Do not
select by later spelling, abbreviation status, frequency, or
target outcome. Exchange the suffix after position three.
Check exact context, age and stop factors in each reading.
The archive does not define a line-terminal role for this
comparison. The shared preceding sentinel verifies the exchange
identity because each original prefix stays with its original
context. Score the same pairs where both readings change under
the exchange. Preserve all other pairs and unmatched records.

Before vocabulary evaluation require at least 100 such pairs
in 15 historical pages. Otherwise UNASSESSABLE_HISTORICAL_SUPPORT
and no scores. For each reading count attestation among accepted
words in the other page folds. The primary DIPL original-minus-
exchanged attestation fraction uses equal page weight and 2,000
draws, seed 1241000. A mean above .05 and positive lower bound
gives HISTORICAL_ATTESTATION_GAIN. A mean below −.05 with negative
upper bound gives HISTORICAL_EXCHANGED_GAIN. An interval inside
±.03 gives HISTORICAL_ATTESTATION_EQUIVALENT. Otherwise UNRESOLVED.
Report FAC and the paired FAC-minus-DIPL contrast as diagnostics.
Retain both abbreviation categories and exact word counts.

A positive result qualifies this diagnostic in one documented
edition. A negative, equivalent or unresolved result does not
make the Voynich result evidence against meaningful language.
Cross-corpus differences and adaptive selection preclude a
language ranking. Freeze the producer and auditor passes, scoring
checks and resource bounds before executing. No new native or
protected inputs, raw TEI, images, external acquisition, or
reopening of previous scopes. One new pass per phase on the same
derived archive, using a single byte read and checksum before
decompression. Forecast under 60 seconds and 16 MiB output
per phase. Caps are 300 seconds, 16 MiB compressed input,
192 MiB decoded input and 32 MiB output. Preserve partial results
and retire unused passes if either phase fails. The audit starts
only after producer completion.
