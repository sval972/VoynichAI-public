_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1345 — Inside-word associations hurt cross-space predictions in both manuscripts

4 November 2026. Cycle 54 block 5. Freeze `f64118529c`.
Outcome `NATIVE_DIRECTIONAL_GATE_MISSED`. Independent `AUDIT_PASS`.

## Plain-language account

The preceding test found that associations learned inside words
hurt predictions across spaces in Voynich, while associations
learned across spaces helped inside words. We asked whether that
literal characters in both manuscripts, the same number of fitting
examples per association, and the same scoring strata.

In both manuscripts, importing associations from inside words made
predictions across spaces worse than simple glyph frequencies. That
part of the earlier pattern occurs in known writing. The other
direction did not pass the preset check for both Voynich readings.
The estimate for ZL changed sign and its range included zero. IT
still showed an improvement. Both Wormianus readings lost accuracy
in that direction. The full Voynich pattern did not survive the
common measurement, so this test cannot establish its historical
specificity.

The comparison changed the character representation, admitted
population, association fitting size and evaluation weighting from
E1344. It does not isolate the contribution of any one change.
that may be shorter than manuscript lines. Next cycle, prioritize
a production rule that predicts both spacing and glyph sequences,
with a separate consequence for observed recurrence. No physical
boundary ownership, language or intermediate breakthrough follows.

## Frozen evidence

Transfer minus marginal in bits per matched target, standardized
across three common cells, with central 95% group-resampling ranges.

| Reading | Across spaces, matched targets / groups | Across spaces | Inside words, matched targets / groups | Inside words |
| --- | ---: | ---: | ---: | ---: |
| Voynich ZL | 2,656 / 43 | −.297102 [−.405071, −.159360] | 1,303 / 42 | −.085149 [−.190225, .030977] |
| Voynich IT | 2,755 / 43 | −.301630 [−.408562, −.161818] | 1,689 / 42 | .143376 [.007401, .251416] |
| Wormianus FAC | 12,820 / 123 | −.448561 [−.474459, −.422683] | 13,220 / 123 | −.207212 [−.224949, −.188340] |
| Wormianus DIPL | 22,377 / 123 | −.438404 [−.461381, −.415628] | 15,344 / 123 | −.267643 [−.288984, −.246824] |

All eight support gates passed. Secondary Voynich-minus-Wormianus
differences were .144116 [.035614, .286673] across spaces and
.266541 [.161405, .357798] inside words. Both comparisons give equal
weight to each reading within a corpus and use shared group resamples
for related readings and roles. The differences are descriptive
relative to the failed native check.

## Verification and closure

All 50 focused checks passed. The audit reproduced the fitted
probabilities using exact fractions, matched support, group
totals and paired resampling. Both receipts and all eight source markers were reconciled
against the four exact input identities per phase. Producer and audit took 6.66 and 5.28 seconds. Both compressed
numeric packets total 114,415 bytes. Four derived TRAIN passes and
50% used and 50% remaining. The secondary window was unavailable.
