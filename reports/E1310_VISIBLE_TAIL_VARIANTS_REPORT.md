# E1310 — Earlier spelling variants help with line starts hidden

4 November 2026. Cycle 47 block 5. Freeze `a73fccc265`.
Outcome `VARIANTS_ADD`. Independent `AUDIT_PASS`.

## Plain-language account

We asked whether words from earlier lines help predict a spelling
when those words differ from the target by one or two glyphs.
We hid the first word of every line and gave both models the same
earlier donor words, target length and preceding glyph. One model
favored exact repeats. The other kept that preference and also
favored spellings one or two glyphs away. Every eligible target
was scored, including targets with neither kind of match.

The broader rule improved prediction in both transcriptions by
about .035 bits per target. The gain persisted when every leaf
group counted equally and when every target counted equally.
This shows that the earlier finding did not require line-start
words under the tested rules. It supplies a prediction to check
on the reused validation leaves, where the narrower bridge
result was unresolved.

These are adaptive training data and two related transcriptions.
The comparison describes spelling at a supplied length and with
a supplied preceding glyph. It leaves the origin of the spelling
families open, and it meets no intermediate-breakthrough standard.

## Frozen evidence

| EVA view | Targets | Groups | Targets with exact matches | Targets with variants | Distinct donor glyph steps |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | 1,296 | 33 | 311 in 19 groups | 858 in 29 groups | 20,428 |
| IT | 7,388 | 41 | 2,156 in 39 groups | 5,662 in 41 groups | 80,190 |

| Contrast, bits per target | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| BOTH minus EXACT, primary | +.03481 [+.00830, +.06303] | +.03530 [+.02046, +.05144] |
| BOTH minus VARIANT | +.01561 [+.00384, +.03067] | +.02648 [+.01715, +.03774] |
| BOTH minus BASE | +.05360 [+.02400, +.08382] | +.06513 [+.04518, +.08628] |
| EXACT minus VARIANT | −.01920 [−.05076, +.01180] | −.00883 [−.02689, +.00765] |
| EXACT minus BASE | +.01879 [+.00471, +.03667] | +.02983 [+.02012, +.04155] |
| VARIANT minus BASE | +.03799 [+.01180, +.06571] | +.03865 [+.02354, +.05499] |

Pooled primary gains were +.03610 and +.03417 bits. Ten ZL
groups and five IT groups had negative primary gains. Both
support and work gates passed. The primary contrast cleared
the frozen .01-bit margin and positive lower bounds in both.

Twelve owned checks and both preflights passed. Producer
19.36 seconds and audit 21.33 seconds. The forward and backward
mass recurrences and both scope projections agreed on eligible
targets and all probability scores. Four derived TRAIN frame and
eight numeric archive passes closed. See [the protocol](../experiments/E1310_VISIBLE_TAIL_VARIANTS_PROTOCOL.md)
and the exposure and closure record.
