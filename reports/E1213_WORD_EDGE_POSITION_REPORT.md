# E1213 — Distance from the word end better predicts interior glyphs

## Plain language

We compared two ways to locate a glyph within a word. One counts from
the start, the other counts back from the end. Both models were given the
word length and the two preceding glyphs. We tested the same interior
glyphs in both models, where the counts disagreed, and checked predictions
on physical groups excluded from fitting.

Counting back from the end did better in both transcriptions and met the
preset margin. Both ways of counting also improved on using only the
preceding glyphs. This suggests that a word's ending helps organize
spelling several glyphs before the boundary. The test supplied word
length, so it cannot tell whether the writer knew or counted the length
in advance. The next question is whether a model with end-based spelling
still improves predictions when it must assign probability to the whole
word, including its length.

## Frozen results

Freeze `91e9a91135`, `END_ADVANTAGE`, independent `AUDIT_PASS`. Both
support gates passed. ZL had 3,108 differing targets and 32 groups with
at least ten targets. IT had 6,808 and 39. All 2,137 admitted lines,
75,960 tail glyphs, and 86 witness-specific groups remained in the records.
Both position tables use the same fitting events and number of strata.
The number of fitting positions in each word-length and clock-bin pair
is identical by reflection. Left-to-right context stays fixed.

| Witness | Contrast | Equal-group bits per differing target | Paired range | Pooled |
| --- | --- | ---: | ---: | ---: |
| ZL | END over START | .039780 | [.004701, .072029] | .038059 |
| ZL | START over POOLED | .262335 | [.216297, .307213] | .306680 |
| ZL | END over POOLED | .302115 | [.253377, .351446] | .344740 |
| IT | END over START | .048188 | [.019660, .075590] | .047459 |
| IT | START over POOLED | .264703 | [.213123, .323189] | .285442 |
| IT | END over POOLED | .312891 | [.262860, .364827] | .332901 |

On the all-tail denominator, END over START contributes .004559 ZL and
.004992 IT bits per glyph. These smaller effects concern a different
denominator and were not the primary criterion. Conditional position
can reflect suffix structure, spelling constraints, transcription, or a
production mechanism. Adaptive TRAIN reuse and related transcriptions
limit the inference. No decipherment, language, physical counting rule
or certified intermediate breakthrough is established.

Four source-free checks passed. The auditor reconstructed distance from
the end by scanning back from each stop, independently of the producer's
word-length calculation, and checked each fit and group draw. Producer
9.019 s, auditor 8.743 s. Four exact derived TRAIN passes closed. See the
[protocol](../experiments/E1213_WORD_EDGE_POSITION_PROTOCOL.md),
results and
closure.
