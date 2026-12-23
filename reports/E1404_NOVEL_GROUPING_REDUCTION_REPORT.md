# E1404 — The grouping signal on unfamiliar spellings remains inconclusive

4 November 2026. Cycle 66 block 4. Freeze `0eba526b2e`. UNRESOLVED.
Independent AUDIT_PASS.

## Plain-language account

We asked whether Currier A/B still helps predict how much glyph
grouping shortens a word when its exact spelling never appeared in
the fitting folios. We kept the original forecasts and marked words
as familiar or unfamiliar by checking their spellings across the
other folds, including words the original test had excluded.

On unfamiliar words, the matching-cohort forecast beat the opposite
cohort in both transcriptions. It beat the pooled forecast in one
transcription, while the range in the other included zero. The
unfamiliar-word result therefore missed the joint criterion.
Weighting by the number of words instead of giving each physical
group the same weight also moved both pooled-comparison gains
slightly below zero. This leaves open how widely the original gain
applies across words and manuscript groups.

The next candidate can distinguish how often a word contains letters
that must be grouped from how often a gallows glyph actually sits
inside a three-character group. Those two contributions can be
tested separately under the frozen grouping rule.

## Evidence

Gains are equal-physical-group means in bits per word, with paired
resampling ranges. All unfamiliar support gates passed across all
five folds. The familiar rows are descriptive.

| Witness and subset | Words / groups | Matching minus pooled | Matching minus opposite |
|---|---:|---:|---:|
| ZL unfamiliar | 1,387 / 39 | +.045430 [−.016596, .111035] | +.203266 [.098256, .312654] |
| IT unfamiliar | 2,579 / 42 | +.093751 [.015137, .206571] | +.222158 [.102762, .386032] |
| ZL familiar | 3,819 / 39 | +.063912 [.019864, .108208] | +.228201 [.153849, .307870] |
| IT familiar | 10,310 / 42 | +.072116 [.036753, .106676] | +.224044 [.164613, .284134] |

The unfamiliar word-weighted matching-minus-pooled gains were
−.000112 ZL and −.003968 IT. The positive equal-group point estimates
and the unfamiliar matching-versus-opposite advantages are compatible
with some portability. Familiar and unfamiliar words can differ in
length, position, and distribution across groups, so the subset
contrast cannot show that exact repetitions caused the original
gain. Unfamiliar words may still contain familiar fragments. These
training transcriptions share a manuscript. The result falls short
of an intermediate breakthrough and provides no reading evidence.

## Verification and access

The producer reconstructed vocabulary outside each fold directly.
The auditor used per-spelling fold masks. Both verified frame
identities and length joins, reproduced the original group totals
and point scores, and checked additivity across the two subsets.
All 2,257 line identities and numeric novelty positions are retained
without spellings. Six registered TRAIN archive passes are closed.
