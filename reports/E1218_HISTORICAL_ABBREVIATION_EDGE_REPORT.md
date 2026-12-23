_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1218 — Both historical readings favor the word start

## Plain language

We asked whether documented abbreviation changes which word edge best
predicts interior glyphs. We used two scholarly readings of the same
expands them. Both prediction models knew word length and the same
two preceding glyphs within each reading. We compared their performance
on pages held out of the fitting groups.

Both historical readings favored counting from the start. The
abbreviated reading's preference was slightly smaller, but the
difference between readings was uncertain. This one edition therefore
does not show that documented abbreviation can produce the
manuscript's word-end advantage. The next manuscript test will ask
whether that advantage changes when the model sees the following
glyphs instead of the preceding ones.

## Frozen outcome

Freeze `6997e2961d`, `UNRESOLVED` for the paired FAC-minus-DIPL
contrast, independent `AUDIT_PASS`. All 123 paired page events passed
the gate. The 59,158 accepted paired words included 21,275 marked
changes and 37,883 unchanged words, with all 4,068 exclusions preserved.
FAC and DIPL had 29,012 and 32,878 differing targets respectively.

| Contrast | Mean bits per differing codepoint | Paired range |
| --- | ---: | ---: |
| FAC END over START | −.081439 | [−.095903, −.067379] |
| DIPL END over START | −.085480 | [−.101165, −.069395] |
| FAC minus DIPL for END over START | .004041 | [−.005469, .014585] |
| FAC END over POOLED | .288783 | [.269736, .306912] |
| DIPL END over POOLED | .361454 | [.342388, .379871] |

The point difference misses the .005 margin and its range spans zero.
Both readings use exact Unicode codepoints, with the same fold-specific
top-22 alphabet plus one other category. The two readings retain their
own observed spelling and length, so the number and identity of scored
positions may change. This is one edited historical work with a distinct
representation and fitting distribution. It cannot establish a
cross-language discriminator, reject all abbreviation mechanisms,
or identify Voynich writing or meaning.

Four invented-data checks passed. The auditor reconstructed the
event counts and refit and rescored the same page pairs. Producer
26.98 s, auditor 30.97 s, 87,521,830 decoded bytes per pass. Two exact
historical archive passes closed. No raw or protected source used.
See the [protocol](../experiments/E1218_HISTORICAL_ABBREVIATION_EDGE_PROTOCOL.md),
results and closure.
