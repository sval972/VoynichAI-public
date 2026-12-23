# E1263 — Fixed-edge trigram scores can be exactly direction-neutral

4 November 2026. Cycle 38 block 4. Freeze `52c14d76b0`.
Directional smoothing comparison `UNRESOLVED`, independent `AUDIT_PASS`.

## Plain-language account

We asked whether a model using groups of three glyphs ranks alternative
spellings differently when it reads in opposite directions. The
alternatives shared their first two and last two glyphs and every
adjacent glyph count. Both directions were fitted to the same words.

With smoothing that treats every possible glyph equally, both
directions gave exactly the same probabilities in all 119 tested
occurrences. This is a mathematical consequence of what the test
holds fixed. Direction-specific smoothing changed probabilities in
118 occurrences. The forward version scored higher on average, but
only ZL cleared the frozen comparison thresholds. The result gives no
reliable smoothing winner across the two transcriptions.

Next examine order across several words. Keeping a line's actual word
inventory and local junction glyphs fixed can expose word-to-word
preferences that this within-word test cannot measure.

## Why the symmetric laws coincide

For a candidate (w), the forward trigram contexts are the directed
adjacent pairs in (w) with one occurrence of its last pair removed.
The backward contexts are the reversed adjacent pairs with one
occurrence of the reversed first pair removed. Each context multiset
is fixed across candidates. The initial bigram probability is also
fixed in each direction. Thus both the initial term and the context
denominators cancel when normalizing over the class.

The same off-fold training word contributes a count for (abc) in
the forward fit and (cba) in the reverse fit. Uniform smoothing
adds the same mass to both numerators. The two normalized symmetric
laws are therefore identical. Directional smoothing changes only
the surviving numerator factors in this comparison. This statement
concerns the fixed-edge classes and model family, with no claim
about unconditioned word probabilities or reading direction.

## Frozen evidence

| Contrast | ZL EVA, bits per word | IT EVA, bits per word |
| --- | ---: | ---: |
| Forward smoothing minus backward smoothing | .34282 [.01953, .87101] | .06129 [−.05939, .25165] |
| Forward smoothing minus symmetric | .22093 [.01503, .52158] | .03866 [−.02323, .12105] |
| Backward smoothing minus symmetric | −.12190 [−.35682, .00901] | −.02264 [−.14116, .05201] |
| Occurrences with exact symmetric agreement | 36/36 | 83/83 |
| Occurrences with different directional distributions | 36/36 | 82/83 |

Both support gates passed. The two calculations checked all candidate
probabilities, one through numerator products and one through full path
products. Group scores and resamples agree within floating-point rounding.
Both receipts and output hashes were verified. Four derived TRAIN
output-ledger passes are closed. Related and adaptively reused
transcriptions limit inference. No reading, language or intermediate
breakthrough is certified.
