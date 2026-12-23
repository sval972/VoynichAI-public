# E1206 — Better glyph prediction still misses adjacent word repeats

## Plain language

The position-aware model predicts glyph streams better than the pooled pair
model, even when spaces and counts are hidden. We checked a different question.
How many exact repeats of adjacent tail words would each model produce? We
summed over complete spellings and line word counts without sampling text.

The transcriptions contain 49 repeats in ZL and 110 in IT. The position-aware
model expects about 19 and 42. Supplying the recorded counts barely changes
those expectations. This leaves an adjacent repetition pattern unexplained
by these fitted spelling laws. An immediate-repeat mechanism is a candidate
to test, with complete word prediction and an explicit alternative source
of repeated words as controls.

## Results and audit

Freeze `481c4e1f2c`. All 2,137 eligible lines and 86 witness-specific groups
remain. Repeat pairs involving the supplied first word are outside the target.
The model receives its last glyph and the selected line opportunities.

| Witness | Observed repeats | Expected AGE_SEP | Expected POOLED_FULL | AGE_SEP with observed counts | Observed / expected pair opportunities |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL EVA | 49 | 19.2203 | 19.7200 | 19.2996 | 4,247 / 4,229.3 |
| IT EVA | 110 | 41.6724 | 42.8061 | 41.7630 | 10,299 / 10,280.1 |

`AGE_UNDERPREDICTS`. Equal-leaf observed-minus-expected residuals for AGE_SEP
are .034834 per line in ZL [.009103, .064736] and .037532 in IT
[.021684, .055049]. With observed counts they are .038441 [.012849, .068259]
and .040347 [.024630, .057846]. Both models underpredict in the mean. AGE_SEP
predicts slightly fewer repeats than POOLED_FULL in both views. All negative
leaf residuals remain. This is a check of the mean and a paired leaf resampling
range, not a claim about the full repeat distribution or a historical copying
process. Count calibration alone does not explain this fitted deficit.

Seven source-free checks passed. The audit rebuilt complete-word transition
and equality probabilities with a forward recurrence, checked the infinite
count expectation by positive summation with a tail bound, and verified every
line and paired draw. Producer 8.619 s, auditor 10.590 s. Four exact TRAIN
frame and twelve numeric archive passes closed. No raw text, image or
protected input was used. Grouped units and adaptive TRAIN reuse limit the
claim. This supplies a constraint on the tested laws, with no new language
evidence or certified intermediate breakthrough. See
[the protocol](../experiments/E1206_ADJACENT_REPEAT_EXPECTATION_PROTOCOL.md),
results and
exposure closure.
