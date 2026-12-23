# Internal gallows form did not improve the next-word forecast

4 November 2026. Cycle 73 block 3. E1438 frozen at `7f9c8b4eef`.
UNRESOLVED, AUDIT_PASS.

## Plain-language account

Earlier tests found that wrapped and standalone gallows have
different neighbors inside a word. We asked whether the form also
helps predict the first sign of the following word. Both forecasts
already knew the current word's last two characters and several
placement and length cues. Only one forecast knew whether the
gallows was wrapped. We kept the gallows far enough from the end
that neither of the last two characters came from the gallows.

Adding gallows form lowered the average score in both
transcriptions. The loss was clear in ZL, while IT's range includes
both a loss and a small gain. The two-transcription result is
unresolved. The result narrows the evidence for extending the local
gallows pattern across a word boundary.

## Observations

Scores are FORM minus BASE in equal-group bits per target.
Positive values favor adding gallows form. Separate form means
are descriptive and weight groups within each form.

| Witness | Overall mean and 95% interval | Plain mean | Wrapped mean |
|---|---:|---:|---:|
| ZL | −.0625 [−.1260, −.0088] | −.0216 | −.3239 |
| IT | −.0541 [−.1344, .0264] | −.1134 | −.0848 |

| Witness | Plain retained / eligible (groups) | Wrapped retained / eligible (groups) | All retained (groups) | Parser-excluded lines |
|---|---:|---:|---:|---:|
| ZL | 542 / 2,241 (28) | 27 / 119 (17) | 569 (29) | 9 |
| IT | 1,401 / 5,171 (36) | 107 / 278 (34) | 1,508 (41) | 105 |

All support gates passed. The alternate parser, subtracted
off-fold counts, exact rational probability ratios and separate
group resampling reproduced all 7,809 eligible identities and
2,077 supported scores. Four TRAIN-derived passes closed.

## Inference and next decision

The specified cross-word forecast has no established gain. The
negative point estimates can reflect estimation cost in the smaller
form-specific pools. The IT interval is too wide for a joint loss
or small-gap result. The test concerns the next word's first sign
given the supplied length and junction information, and its
support is especially sparse for wrapped ZL targets. It cannot
settle longer-range dependence, historical production or meaning.
No intermediate breakthrough.

Close the exact cross-word scope and park further statistical
gallows-context variants. Screen one bounded physical question
using source-traceable eligible TRAIN examples, if existing
records allow it. An independent bench construction and an
integrated glyph can imply different visible joining geometries.
Require explicit rival predictions, a source-history check and a
documented uncertainty rule before registering any view. Park if
no eligible comparison can be specified.
