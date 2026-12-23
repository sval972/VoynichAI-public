# E1311 — The variant gain carries to IT and remains uncertain in ZL

4 November 2026. Cycle 48 block 1. Freeze `c727d24acc`.
Outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

With the first words hidden, an earlier training test found
that similar spellings help predict a word beyond the benefit
of exact repeats. We froze that comparison and applied it to
the same 17 previously evaluated validation groups covered by
the standing grant. Both models used the same earlier words,
target length and preceding glyph. The broader model rewarded
spellings one or two glyphs away as well as exact repeats.

The broader model improved the IT score by about .034 bits
per word when each group counted equally. ZL had a smaller
gain of .017 bits, with an uncertainty range that includes
zero. The registered test required clear gains in both views.
Both had enough targets to score, so the uncertainty is in
the result itself. The two transcriptions represent the same
manuscript, and the groups have prior evaluation exposure.

This leaves the broader advantage over exact repetition
unresolved across transcriptions. The model that combines exact
repeats and variants improved on the ordinary spelling baseline
in both views as a descriptive comparison. The
study meets no intermediate-breakthrough standard and leaves
the origin of the variant effect open. Close this validation
comparison. On TRAIN, screen whether changing exactly two
glyphs is preferentially a swap of their order. That prediction
separates a narrow reordering account from replacement under
the local spelling law, subject to adequate support.

## Frozen evidence

| EVA view | Admitted lines | Targets | Groups with targets | Exact-match targets | Variant-match targets |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | 307 | 592 | 15 | 124 | 393 |
| IT | 668 | 3,163 | 17 | 829 | 2,394 |

| Contrast, bits per target | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| BOTH minus EXACT, primary | +.01726 [−.02109, +.05353] | +.03360 [+.00905, +.06100] |
| BOTH minus VARIANT | +.06706 [+.02288, +.11927] | +.02123 [+.01463, +.02916] |
| BOTH minus BASE | +.08674 [+.02396, +.14105] | +.05890 [+.03553, +.08504] |
| EXACT minus VARIANT | +.04980 [−.01526, +.11766] | −.01237 [−.04291, +.01480] |
| EXACT minus BASE | +.06948 [+.02392, +.12373] | +.02531 [+.01788, +.03413] |
| VARIANT minus BASE | +.01968 [−.01939, +.05631] | +.03767 [+.01287, +.06542] |

Pooled BOTH minus EXACT was +.03348 in ZL and +.02230 in IT.
Six and three groups had negative primary gains. The corresponding
E1310 TRAIN group means were +.03481 and +.03530. Two of the
17 ZL groups supplied no eligible target under the fixed donor
rules. All 17 were represented in the projected input.

Fourteen owned checks passed. Producer 12.57 seconds and
audit 13.10 seconds. Both scope projections and mismatch mass
recurrences agreed on redacted records and all reported scores.
Four derived E1111 passes and eight numeric TRAIN archive
passes are closed. See [the protocol](../experiments/E1311_VISIBLE_TAIL_VARIANT_VAL_PROTOCOL.md)
and the exposure and closure record.
