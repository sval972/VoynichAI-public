# E2033 — Excess on agreeing lines, with the audit unopened

## In plain language

We asked whether unusually similar spellings require differences
between the two Voynich transcriptions. We kept complete lines
that both record word for word, including the lines that help
estimate how common each word is. The producer found a positive
excess in both transcriptions and both ways of counting recorded
units. The comparison is promising. A launcher error kept the
second calculation from starting, so the result remains partial.
Next test whether the related words cluster across lines even
after accounting for the spellings already available on each page.

## Producer evidence

The complete matching geometry recovers all E2013 anchors.
There are 38,465 cross-line pairs across all roles, 665 exact
repeats, 2,268 familiar slots and 362 original agreeing lines.
The primary restriction gives 12,793 different-role pairs in
28 physical groups, 78 page-parity parts and 2,194 target slots
in those parts. Both witnesses record 307 typed replacement-only
events in 21 groups and 494 canonical events in 22 groups.
All four support gates pass. Full baseline counts and point
residuals agree with E2029. The table weights groups equally.

| Transcription and units | Observed per 1,000 | Pure-addition ceiling | Difference [95% group range] | Smallest one-group deletion |
|---|---:|---:|---:|---:|
| ZL typed | 33.28 | 15.45 | +17.84 [+4.84,+33.47] | +12.86 |
| ZL canonical | 39.97 | 23.78 | +16.19 [+2.54,+31.46] | +11.43 |
| IT typed | 33.28 | 15.02 | +18.26 [+4.88,+34.03] | +13.29 |
| IT canonical | 39.97 | 23.18 | +16.79 [+3.02,+32.29] | +12.05 |

The producer meets the **COMMON_EXCESS** rule. Each comparison
of common versus full frames within the same physical groups
remains open. These observations suggest that literal
disagreement between the two recordings is not necessary for
the excess in this selected sample. Agreement can share the
same reading error, and selection uses the target spelling.
No full verdict, independent confirmation, language or meaning
is established.

## Technical failure and disposition

The 182.83-second producer completed under freeze
`273e826d36212519d3887b613ed2b45d08826870`, with a peak below 112 MiB.
The output SHA256 is `c547a33f73baf3856f6c4572a7b2ed33f1cbf0c25fc83efcd13d50ce7e34b857`.
Output-only verification reconstructed each role-cell sum,
the exact group probabilities, deletion ranges and frozen
resamples. The producer result and journals are retained in
their original form.

The audit launcher looked for `freeze` in the producer
completion receipt, whose field is `freeze_commit`.
The source-free dispatch check supplied a hand-written mock
with the wrong field and missed the error. This audit failed
before its phase marker and before any source read. Retire
its unopened pass under the frozen no-retry rule. One exact
TRAIN pass consumed and one retired. No protected data or
result was used. Future launch tests use the real receipt
from the invented completed phase.

Proceed separately with a conditional placement comparison.
Random assignment of the actual page's word inventory can
account for the cross-line count only if its placement
prediction agrees too. Holding the joint widths and roles
fixed will distinguish this from rearranging the permitted
slot shapes.

[Protocol](../experiments/E2033_MATCHED_REPLACEMENT_PROTOCOL.md) |
Closure
