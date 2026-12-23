_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1200 — Documented abbreviation changes the position score in one historical edition

## Plain language

Knowing position inside a word helped predict Voynich glyphs. Could documented
scholarly readings of the same words. They differ only at explicitly marked
abbreviations. We fitted the same four kinds of predictor used for Voynich,
with historical pages withheld from fitting and paired across readings.

The separate-effects predictor with position information lost to the pooled
pair rule in both historical readings. Expansion narrowed its loss by .010
bits per typed character. Pair-specific predictions also beat separate effects
when both knew the position. This one abbreviation intervention therefore did
not produce the predictive pattern seen in the Voynich training comparison.
The historical fits had more observations, and the representations differ.
The next test should check whether training size alone can reproduce the
contrast before interpreting it as evidence about writing mechanisms.

## Results and verification

0.9.9, Karl Gunnar Johansson, Menota, CC BY-SA 4.0. Both phases accounted for
63,226 records. The 59,158 accepted paired words include 21,275 changed and
37,883 unchanged; 4,068 exclusions remain unchanged. All 123 historical page
events passed the fold support gate. FAC had 111,034 target-position codepoints
and DIPL 126,047. The common fold-specific alphabet kept 22 exact codepoints
and one other category. The denominators are all observed codepoints.

| Contrast | Abbreviated FAC | Expanded DIPL | FAC − DIPL | Paired FAC − DIPL range |
| --- | ---: | ---: | ---: | ---: |
| AGE_SEP − POOLED_FULL | −.038650 | −.028299 | −.010352 | [−.013132, −.007629] |
| POOLED_FULL − POOLED_SEP | .155804 | .178713 | −.022909 | [−.025719, −.020194] |
| AGE_FULL − AGE_SEP | .138923 | .150488 | −.011566 | [−.014120, −.009126] |

`DIPL_LARGER` for the registered primary contrast. The historical test evaluates
glyph emission factors conditional on word prefixes at positions 3–7. Only
these factors differ, and no absolute word or line probability is compared.
The secondary aligned check retained 831 triples whose glyphs matched exactly
but whose positions changed. Pooled AGE_SEP minus POOLED_FULL was −40.30 bits
in FAC and +121.51 in DIPL on those same targets. On 94,193 unchanged-position
triples the corresponding totals were −7,610.36 and −6,401.68 bits. These are
descriptive totals. The fits also change, so the aligned check cannot isolate
position as the only cause of the difference.

Eight source-free checks passed. The independent replay verified all record
decisions, word positions, fit counts, page scores and paired draws. Producer
18.594 s, auditor 20.741 s. Both decoded 87,521,830 bytes and closed their
scoped pass. Neither raw source nor Voynich text was opened. This is a
calibration from one reused edited text. Its known abbreviation intervention
cannot stand in for all historical writing, ciphers or languages. See
[the protocol](../experiments/E1200_PAIRED_HISTORICAL_POSITION_PROTOCOL.md),
results and
exposure closure.
