# E1215 — The word-end advantage carries to reused validation groups

## Plain language

We tested whether the earlier finding held on different manuscript leaves.
The two spelling models used the same preceding glyphs and the same
supplied word length. One counted from the start of the word and the other
from the end. We rebuilt their tables from training counts, checked the
tables independently, and sealed them before opening the previously
evaluated validation records.

Counting from the end predicted the matched interior glyphs better in
both transcriptions, beyond the preset margin. This shows that the
training result was not confined to its fitting groups. It leaves open
whether the effect reflects a word-ending rule, ordinary spelling, or a
process that first chooses length. A controlled shelf model can test
whether choosing length in advance is even necessary to produce the effect.

## Frozen results

Registration `2c7b10b376`, model and standing scope seal `cd9b7e7f38`.
Outcome `END_TRANSPORT`, independent `AUDIT_PASS`. Both gates passed.
The comparison retained 307 ZL and 668 IT known-tail lines on all 17
authorized groups per view. There were 1,528 and 3,262 differing targets.
Fifteen and sixteen groups had at least ten such targets.

| Witness | Contrast | Equal-group bits per differing glyph | Paired range |
| --- | --- | ---: | ---: |
| ZL | END over START | .092125 | [.023087, .153073] |
| ZL | END over POOLED | .336046 | [.238021, .424227] |
| IT | END over START | .100459 | [.053988, .148377] |
| IT | END over POOLED | .338005 | [.268260, .402263] |

END over START contributed .010107 ZL and .009731 IT bits per all known
tail glyphs, with positive paired ranges. These are the same 17 reused
validation groups as E1199. The result is a frozen transport to different
groups from the fit, with related transcriptions and prior exposure.
Word lengths and boundaries are supplied, and the first word is unavailable.
No interpretation, language, historical mechanism or certified intermediate
breakthrough is established.

Four source-free checks passed. Model phases took 2.44 and 3.94 seconds.
Validation phases took 2.01 and 3.04 seconds. Eight numeric TRAIN archive
passes and four exact standing-scope reused-VAL passes closed. Output
records preserve identities, exclusions and scores without validation
spellings. See the [protocol](../experiments/E1215_WORD_EDGE_POSITION_TRANSPORT_PROTOCOL.md),
results and closure.
