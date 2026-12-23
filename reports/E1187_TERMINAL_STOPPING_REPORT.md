# E1187 — Terminal-word stopping on training folios

## Plain language

Izumo’s model uses a supplied word count to decide when a line is complete.
It uses the same word-ending rule for every word. We asked whether a separate
rule for ending the last word improves predictions. Both versions knew the
first word and the number of words left. They predicted the symbols and endings
in the remaining words on training folios withheld from each fit.

The separate last-word rule improved the average by a small amount in both
transcriptions. Both gains fell below the registered threshold, and both
uncertainty ranges included zero. The audit reproduced the result. This
specific last-word adjustment earns little predictive value on these training
folios. Last-word effects that depend on a particular symbol or on available
space remain outside the comparison. A different prediction to check is whether
the previous word’s length matters once its final symbol is known.

## Results and scope

Freeze `accb67dc02`. Both support gates passed. ZL had 1,569 matched last-word
events across 32 groups with at least ten each. IT had 4,016 across 40 such
groups. The complete score used 2,137 lines and 75,960 predicted units across
86 witness-specific groups. Below, gains are ROLE minus GLOBAL in bits per
predicted glyph unit. Brackets are the registered paired group bootstrap ranges.

| Witness | Equal-group gain | Range | Pooled gain | Negative groups |
| --- | ---: | --- | ---: | ---: |
| ZL EVA | .001231385 | [−.000780471, .003273255] | .001300748 | 16 / 42 |
| IT EVA | .000699624 | [−.000467634, .001797648] | .001378560 | 16 / 44 |

Fitted LAST stopping offsets were lower than fitted BODY offsets in all ten
folds. This is a description of the fitting groups. It does not replace the
off-fold endpoint. The conditional comparison provides no evidence that the
shelf is the manuscript’s historical mechanism, and it leaves line-count
prediction and first words outside the score. Both witnesses are transcriptions
of the same manuscript and these TRAIN frames have a history of adaptive reuse.

The audit reconstructed unit events, word roles and monotone hazards, and
checked every scored line, group and bootstrap draw. Nine source-free checks
passed. Producer and audit each read 424,519 decoded bytes. Runtime 5.623 s and
21.748 s. All four registered passes are closed. The exact comparison ends here.
See [the protocol](../experiments/E1187_TERMINAL_STOPPING_PROTOCOL.md),
results and
exposure closure.
