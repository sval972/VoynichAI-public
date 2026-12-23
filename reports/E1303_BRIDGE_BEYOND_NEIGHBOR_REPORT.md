# E1303 — A specific donor link adds uncertain gain beyond a generic neighbor

## Plain language

An intermediate spelling that links two words also guarantees
that the target has a similar word on an earlier line. We
asked whether the specific link still helps after giving the
spelling model that general fact. Every candidate differed
from its donor at two glyphs and had at least one spelling
on an earlier line that differed from it by one glyph.

Giving extra weight to a specific donor link added little
on average in either transcription. The uncertainty ranges
leave open a positive or negative effect. The next comparison
should test whether the simpler rule, rewarding any earlier
one-glyph neighbor, predicts better than the donor-link rule
over all original two-change opportunities.

## Frozen results

Freeze `1bc76a906c`. Both gates passed. Of E1300's 1,492
ZL and 17,850 IT pairs, 1,063 and 14,823 had a generic
neighbor, spanning 25 and 39 groups. The observed bridge
counts were 417 and 6,083. The stricter baseline expected
396.51 and 5,909.88. The remaining 429 and 3,027 pairs had
no one-glyph neighbor and were outside this conditional test.

| Contrast, bits per pair | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| BRIDGE minus conditional BASE | +.00167 [−.04565, +.04547] | +.00534 [−.02261, +.03547] |
| BRIDGE minus UNBRIDGED | +.06052 [−.03410, +.15443] | +.08978 [+.03343, +.15459] |
| UNBRIDGED minus conditional BASE | −.05884 [−.10863, −.01075] | −.08444 [−.11987, −.05399] |

Means weight physical groups equally. Pooled BRIDGE minus
BASE was −.01872 and −.03516. No law beat both rivals in
both witnesses. The registered result is `UNRESOLVED`.
The smaller estimates follow a change in both the
normalization set and the admitted pairs. They do not
measure how much of E1300's gain a generic model recovers
on all pairs. No intermediate breakthrough follows.

Seven owned checks and both metadata preflights passed.
Producer 34.86 s, independent audit 42.65 s. Four derived
TRAIN frame and twelve archive passes closed. See
[the protocol](../experiments/E1303_BRIDGE_BEYOND_NEIGHBOR_PROTOCOL.md)
and the closure.
