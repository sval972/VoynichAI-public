# E1405 — Literal h explains most of the observed shortening difference

4 November 2026. Cycle 66 block 5. Freeze `ebf8b6679a`.
UNRESOLVED. Independent AUDIT_PASS.

## Plain-language account

Under the grouping rule, each literal `h` saves one unit and a gallows
glyph enclosed by `c` and `h` saves one more. We verified this for all
18,095 previously scored words. The literal `h` count accounted for
roughly four fifths of the observed shortening difference between
Currier A and B. This is an accounting result under the chosen rule.

We then asked whether knowing the cohort helps predict whether gallows
are grouped when the number of relevant letters, word length and line
position are already known. The matching cohort beat the opposite
cohort in both transcriptions, but neither reliably beat the pooled
forecast. The test therefore leaves open whether separate placement
rules help. A next test can ask whether the larger `h` contribution
comes from the number of `c` characters that must be grouped or from
how often an available `s` joins an `h`.

## Evidence

These are observed A minus B differences in equal-group means per word
across the E1403 population. They are descriptive and unadjusted for
length or line position.

| Witness | Total shortening | Literal h | Three-character gallows groups |
|---|---:|---:|---:|
| ZL | +.224759 | +.171396 | +.053363 |
| IT | +.245613 | +.202086 | +.043527 |

The `h` fractions are 76.3% and 82.3%. These are fractions of the mean
shortening difference. The experiment did not apportion E1403's gain
in predictive score across these components.

The forecast supplied literal length, position category, `c` count,
`h` count, and the pooled number of `f k p t` letters. Both witnesses
passed the opportunity gate. Each opportunity had a `c` and a gallows
letter. The scores are equal-group bits per opportunity with paired
resampling ranges.

| Witness | Opportunities | Positive triple counts | Matching minus pooled | Matching minus opposite |
|---|---:|---:|---:|---:|
| ZL | 802 | 277 | +.002209 [−.074108, .078503] | +.161463 [.025453, .309221] |
| IT | 1,961 | 668 | −.004826 [−.040014, .031979] | +.110571 [.041978, .184755] |

Both pooled ranges cross zero and extend outside the small-gap bounds.
Word-weighted matching-minus-pooled scores were +.022951 ZL and
+.012209 IT. The difference between weighting schemes is descriptive.
The controls pool the four gallows letters and do not supply the whole
literal inventory. A cohort advantage could still reflect different
letter identities, word composition or other cohort differences.
The two transcriptions share one manuscript. This result falls short
of an intermediate breakthrough or a historical claim about glyphs.

## Verification

The producer counted grouped tokens and fit off-fold counts directly.
The auditor counted literal triples independently, used the regex
segmentation path, and subtracted query-fold counts before calculating
exact probability ratios. All identities and component totals match
the E1403 records. Numeric word components, opportunities and scores
are retained with all 2,257 original line identities. All six exact
TRAIN archive passes are closed.
