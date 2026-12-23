# Cycle 32 — What accounts for the reversed model's likelihood gain?

E1230 found no joint directional difference or equivalence in the
incremental gain from indexing spelling by word age. Both pooled and
age-aware models nevertheless gave higher unspaced line probabilities
when fitted and evaluated in reverse. The pooled reverse advantage
was .032221 ZL and .030905 IT bits per grouped unit. Those scores
include probability of the observed total glyph length. The reversal
also changes which edge word is the common-law opening.

| Candidate | Distinguishing predictions | Decision |
| --- | --- | --- |
| Decompose the pooled reverse advantage at exact observed line lengths | A length-accounting explanation predicts practical equivalence after dividing out the exact joint probabilities of the leaf's line lengths. A glyph-sequence explanation predicts a reverse gain that survives that conditioning. A negative conditional result would mean length likelihood hid a forward advantage. | Select. No new tunable parameter. It resolves what kind of evidence drives the directional comparison. |
| Add a fully continuous word-free comparator | If latent boundaries carry useful information beyond nearby glyphs, the current word model should beat a continuous predictor at the same line lengths. | Defer. Exact length normalization needed for a fair comparison is the same dependency as the selected decomposition. E1124 already tested a different reset versus continuous model with visible spaces and ends. |
| Isolate original line opening versus terminal word | The directional score difference could originate mainly at the line edges or persist across the interior. | Defer until the length and conditional sequence contributions can be separated. Omitting edge words by their recorded cuts would change the information supplied. |

Use POOLED_FULL only as the primary target. Preserve the exact E1230
folds, glyph grouping, original line cohort, smoothing, common
opening recipe, and shared E1205 shifted-Poisson/Gamma count law.
From each directional local law compute the positive boundary kernel
for word length and final glyph conditional on preceding final glyph.
Integrate the opening by uniformly averaging the preceding-final
states. Compose the kernels over all word counts to score the leaf's
observed line-length vector. For each direction,
log P(glyph sequences given lengths) equals log P(glyph sequences)
minus log P(length vector). Verify the numerator from the sealed
E1230 archive. Keep line-level lengths separate inside the leaf
mixture, and never replace the shared count prior by independent
line priors.

Require full normalization of the finite word kernel under the age
cap, check tiny alphabets by explicit enumeration of glyph strings,
and qualify different length-composition orders. Preserve both
directional components and group resampling. Freeze a directional
margin, an equivalence band, the exact archive passes and resource
bounds before opening the cohort. The E1230 reverse model is recreated
with the same fit recipe, and the forward model uses its exact archived
E1193 pooled tables and stopping counts. No new raw, protected,
image or external access. An unassessable outcome would identify
the exact normalizer or resource bound that failed.
