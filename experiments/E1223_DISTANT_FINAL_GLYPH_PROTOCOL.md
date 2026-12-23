# E1223 — Does the first glyph help predict the final glyph?

Cycle 31 block 3 proposal. Freeze before any new payload pass.
See the [decision](20261104_CYCLE31_DISTANT_WORD_EDGE_DECISION.md).
The existing edge comparisons measure distance from an edge. This
test asks about the identity of the word's first glyph, with the
nearest omitted contiguous glyph as the direct competing predictor.
E1183's complete-word third-context comparison and E032's selected
line-end variants do not make this matched final-glyph comparison.

Use all admitted tail words of grouped length 6–12. Predict the
final glyph, given exact length, the stopping event and the two
immediately preceding glyphs. The common frozen AGE_SEP prediction
is proportional to its emission probability times its stopping
probability for each candidate glyph. This is a conditional
spelling comparison. All words and positions outside this fixed
endpoint contribute zero to the contrast.

Apply a shared calibration to the common prediction by fitting
one target intercept vector per supplied length. Use E1222's
conditional likelihood, ridge strength 4 and gradient criterion.
The two alternatives each add an equally penalized target intercept
vector conditional on one categorical field. FIRST uses the
first glyph of the same word. THIRD_BACK uses the glyph immediately
before the two already supplied. The fields are always distinct
positions. Fit each alternative on the same words, against the
same already calibrated conditional probabilities. No extra field
interactions, penalty change, word-type selection or rate search.
An absent fitting field level uses a zero increment.

One exact E1165 TRAIN frame and the corresponding sealed E1193
and E1198 model outputs per phase and view. Verify all admitted
identities, hashes, roles, exclusions and physical fit groups.
Exact frame hash history checks missed the index; reconcile
E1165/E1182/E1193/E1198 with their completed records. Verify exact
grouped word boundaries and length using independent indexing.
No raw, protected, image, external or historical source. Old scopes
stay closed.

Before scoring require 600 eligible words and 20 groups with at
least ten each in both views. Equal-group means in bits per
eligible final glyph, 2,000 paired draws seeds 1223000/1. FIRST
or THIRD_BACK wins if it beats BASE and the other alternative
by more than .005 with positive lower bounds in both views.
Otherwise both, one, or neither may improve on BASE under the
same margin, and the superiority criterion remains unpassed.
Retain the full signed score vectors, denominators, fallback
counts and group effects. No fallback length or target changes.
The finding cannot identify affixes, word meanings or historical
cause.

Qualify normalization after stopping, no access to the target for
feature selection, positions and unseen field fallback, derivative
agreement and probability accounting. Audit independent word
projection, aggregate conditional fitting and every paired draw.
Forecast under one minute and 16 MiB per phase, caps 600 seconds
and 128 MiB. Preserve original partials and retire unused passes
without retry. This draft opens no payload.
