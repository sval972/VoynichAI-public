# E1392 — Currier labels do not improve the tested full repetition patterns

Cycle 64 block 2. `UNRESOLVED` under the registered separation criterion.
Independent audit passed.

## Plain-language account

We replaced the glyph names in each word with numbers marking where the same
glyph repeats. For example, `abaca` and `xyxzx` both become `01020`. A one-to-one
renaming preserves that pattern. We tested whether learning a separate pattern
distribution for Currier A and B improves predictions on excluded groups when
word length and line position are already supplied.

The separate distributions did not improve full-pattern prediction in either
transcription. The grouped-glyph analysis showed a small gain for predicting
the number of distinct glyphs in a word, but lost more when predicting where
repeats occur. That is a clue about what to test next. Check whether the coarse
count cue persists on words whose complete spellings were absent from fitting.
The current result leaves open whether that cue reflects recurring vocabulary.

## Frozen evidence

All four analyses passed the support gate. The fitting cells supplied each
word's exact length and original line role. Positive gain favors fitting
separately by cohort. Values are equal-group bits per scored word.

| View and units | Words scored | Full pattern [range] | Number of distinct units [range] | Pattern at fixed distinct count [range] |
| --- | ---: | ---: | ---: | ---: |
| ZL literal | 4,559 | -.076116 [-.110282, -.037498] | +.001412 [-.010474, .012658] | -.077529 [-.111234, -.041179] |
| IT literal | 13,494 | -.071890 [-.101064, -.044859] | +.008311 [-.002112, .018002] | -.080200 [-.104405, -.056008] |
| ZL grouped | 4,522 | -.024650 [-.056299, .011358] | +.018219 [.001349, .035754] | -.042869 [-.074355, -.010287] |
| IT grouped | 13,442 | -.019005 [-.053248, .014854] | +.019741 [.004352, .036532] | -.038746 [-.064284, -.011482] |

Both views' grouped distinct-count point gains are larger in A. The B point
gains for that diagnostic are negative. The diagnostic ranges do not change
the full-pattern verdict. The tested separate fit can lose because detailed
patterns are hard to estimate from few examples, so the comparison does not
establish a common conditional word law. The two representations also differ
in unit lengths and scored coverage. The result falls short of an intermediate
breakthrough and supplies no reading or language attribution.

## Verification and closure

The two phases used different first-occurrence and fold-count calculations,
verified the normalized pattern prior and exact likelihood ratios, and
checked the additive score partition. All 2,257 line identities, original
unsupported grouped positions, and off-fold cell exclusions are retained.
Six derived TRAIN passes closed under freeze `0a9b77251e`.
