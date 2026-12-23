_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1592 · Does the fixed word grammar locate disputed spaces?

## In plain language

The two recordings disagree by one space in 50 lines that otherwise have
the same letters. We took the small interval around each disputed space
and checked whether the fixed word grammar accepts leaving it intact or
cutting it at any possible position. Both recorded options and all other
single cuts inside the interval received the same test.

The grammar leaves exactly one recorded option in only three cases. In 31,
both recorded options are legal. In another 15, it accepts only one of the
recorded options but also allows a cut neither recording used. One case
has no legal option. Restricting the comparison to the two recorded options
would therefore overstate the grammar's ability to locate a boundary.

This is a reproducible limit on using the grammar by itself as a hard rule
for these disputed spaces. It does not tell us where the scribe left a gap.
Weighted forecasts could still prefer one option, as earlier work shows.
Keep that distinction and choose a different manuscript observation rather
than tune the spacing test.

## Frozen result

`GRAMMAR_RARELY_IDENTIFIES_RECORDED_CUT`, exact `AUDIT_PASS`, freeze
`d72fa76c9779a9ddb4c0ce1f015e648b33665b3d`. The original selector reproduces
470 glyph-matched lines, 418 agreed masks, 50 single-cut and two two-cut
disputes. All 50 single-cut cases in 21 groups score. ZL has the extra cut
in nine and IT in 41. All original dispositions and exclusions remain.

| Local disposition | Fixed word grammar | Alphabet and length only |
| --- | ---: | ---: |
| Unique recorded mask | 3 | 0 |
| Both recorded masks legal | 31 | 50 |
| One recorded mask and additional legal masks | 15 | 0 |
| Only unrecorded masks legal | 0 | 0 |
| No legal mask | 1 | 0 |

All three unique masks retain the recorded extra space. The pooled rate is
6%. The equal-group primary rate is 2.381%, with a 95% fixed group-resampling
range of 0–5.952%. Its upper endpoint falls below the .50 practical criterion.
The most permissive interval has seven grammar-compatible masks. Neither
the old E1275 fitted insertion odds nor E1495–97's full-word forecasts are
re-estimated. No full-line or escape-weight model was evaluated. The related
recordings and the externally manuscript-informed grammar limit any novelty
or inference beyond this cohort.

## Verification and closure

The audit independently enumerated the masks and traversed the immutable
733-state acceptor. Byte-identical archived results have SHA256
`0db46c7e9367d19aa416d23156c1cf0031f1ab72a908baa27b7137ddfb698328`.
Production .456 s and audit .415 s, both under 63 MB. All six exact TRAIN or
fixed-rule passes consumed and closed. No protected, raw, image, source page,
grammar effect with the short maximum word length was preserved and corrected
before the freeze. No certified intermediate breakthrough, language or reading.
