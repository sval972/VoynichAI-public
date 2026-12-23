# E1286 — Similar words exceed the spelling baseline at both distances

## Plain language

We asked whether a word is unusually similar to the word just before it,
compared with the word two places back. We used three consecutive words
of the same grouped glyph length. A variant differs from the target at
one or two positions. We counted all qualifying sequences, including
exact repeats and words with more than two changes. The spelling model
used the same target length and the same preceding boundary glyph for
both comparisons.

Variants were more common than the model predicted at both distances
in both transcriptions. The uncertainty ranges leave the difference
between distances unresolved. The result identifies a shared shortfall
in this spelling model. It does not establish that either earlier word
was copied. The next comparison will give a reference the actual words
on each line and ask how much of the shortfall remains when their order
within the same length is randomized.

## Registered comparison

Freeze `55e6a2a53c`. Both support gates passed. ZL had 168 eligible
triples in 30 groups, with 158 distinct-donor triples. IT had 416 in
40 groups, with 397 distinct-donor triples.

| Witness | Distance | One change observed / expected | Two changes observed / expected | Combined observed / expected |
| --- | --- | ---: | ---: | ---: |
| ZL | One word back | 23 / 8.03 | 21 / 19.04 | 44 / 27.07 |
| ZL | Two words back | 20 / 8.23 | 25 / 18.97 | 45 / 27.21 |
| IT | One word back | 34 / 19.69 | 59 / 47.73 | 93 / 67.42 |
| IT | Two words back | 41 / 20.72 | 64 / 49.10 | 105 / 69.82 |

The primary equal-group residual contrast in probability units was
−.08936 [−.20919, +.01815] in ZL and −.04477 [−.12311, +.03389] in IT.
Pooled contrasts were −.00515 and −.02308. Neither direction passed
the preregistered criterion. The count excesses are descriptive.
The design selects equal-length triples, and the witnesses are related
TRAIN transcriptions. These limits preclude a broader order or
production inference. No certified intermediate breakthrough or
reading follows.

Four owned tests and both metadata preflights passed. The forward
producer (3.84 s) and backward auditor (3.57 s) agreed with each other
on native evidence and with exhaustive enumeration on owned data.
Four derived TRAIN frame and eight numeric archive passes closed.
See [the protocol](../experiments/E1286_MATCHED_SUBSTITUTION_INCIDENCE_PROTOCOL.md)
and the closure.
