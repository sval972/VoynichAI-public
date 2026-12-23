# E1322 — Context still improves spelling prediction at fixed lengths on reused leaves

4 November 2026. Cycle 50 block 2. Freeze `98274f1ea8`.
Outcome `CONTEXT_ADVANTAGE_AT_EXACT_LENGTHS`. Independent `AUDIT_PASS`.

## Plain-language account

The earlier validation study gave the context model credit for predicting
both word lengths and spellings. We asked how much of that advantage would
survive if both models already knew every word length. We kept the earlier
fits and the same lines. The simpler rival can give a sign different overall
weights in each profile class, while the context model can change those
weights according to which signs came before it.

The context model still did better in both transcriptions, gaining about
.063 and .075 bits per sign in the part of the line after the first word.
Both uncertainty ranges were positive. On average, knowing the lengths
removed little of the earlier gain. The simpler model still did better on
three groups in ZL and two in IT.

This narrows one explanation for the difference between the profiles.
The tested constant sign weights cannot account for the spelling advantage
on these reused groups. Both transcriptions represent the same manuscript,
and the profiles were originally trained with annotations. The study leaves
the writing mechanism, language and meaning open. It meets no intermediate
breakthrough standard.

Next test on TRAIN whether allowing each class its own sign weights at
the start of a line, at a word boundary, and within a word is enough.
That rival would preserve common detailed context rules within each role.

## Frozen result

FULL_PROFILE minus EMISSION_MAIN_EFFECT in bits per observed tail glyph.
The primary mean weights the 17 physical groups equally in each witness.

| Witness | Lines | Glyphs | Exact-length conditional mean | 95% group resampling range | Pooled | Joint mean | Length-only mean |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ZL_EVA | 307 | 10,962 | .062804940 | [.035859952, .091510693] | .022533509 | .064398754 | .001593814 |
| IT_EVA | 702 | 26,562 | .075263621 | [.048085535, .103370992] | .027047755 | .077148858 | .001885238 |

Both means exceed .005 and both lower bounds exceed zero. All groups passed
support, with minima of five and twelve lines per group respectively.
The original rounded E1151 joint means reproduce within 1e-8. The diagnostic
length-only ranges are [.000412834, .002591332] and [.000818903, .002962550].
This decomposition is a predictive score identity, so its terms do not
identify causal contributions. The ranges reflect fixed-fit variation across
groups and do not capture training uncertainty or all forms of prior exposure.

## Probability, verification and scope

The conditional score divides the integrated spelling probability by the
integrated probability of the tail length vectors. The original common
Gamma word-count vector probability stays within each fit term. Each
group has one A/B class and one of five equally weighted latent TRAIN fits
in each rival. Length conditioning can change those mixture weights. The
first word remains fully integrated, with no observations from it used.

The independent path uses a different ledger projection, spelling-row
oracle, backward length recursion, and mixture arithmetic. All group
scores and 2,000 paired resamples per witness agree within the frozen
tolerances. The owned tests include a normalized mixture fixture where
averaging the individual conditional scores gives the wrong result.
The producer took 88.31 seconds and the auditor 45.76. The two compressed
aggregate packets total 343,446 bytes and contain no tail text, individual
length vectors or per-line probabilities.

The exact E1111 ledgers were each read once by the producer and once
by the auditor. The parameter-only TRAIN bundle was also read once per
phase. All six passes are closed. The standing grant covers 17 reused groups
and 34 faces. The two source identities remain separate. The parser decodes
unused role and y fields incidentally. The analysis uses no raw transcription,
image, STA, f57, f7, other VAL, FINAL or provider TEST. The original exposure
history and failed partials remain in place.

Latest account measurement is 47% used and 53% remaining weekly.
The secondary limit was unavailable.
