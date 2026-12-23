# E1408 — The Currier shortening advantage falls with shared backoff

4 November 2026. Cycle 67 block 3. Freeze `dd6e16149a`.
UNRESOLVED residual. Joint drop criterion passed. Independent AUDIT_PASS.

## Plain-language account

Adding the `c` count had reduced the advantage of the Currier-specific
shortening forecast. It also divided the examples into smaller sets.
Here both the pooled and cohort-specific forecasts drew on the same
fallback distribution when few fitting examples were available.
The advantage still fell in both transcriptions when the forecasts
received the `c` count.

A third forecast used `c` only to rule out reductions that could not
occur. That change accounted for most of the drop under this setup.
Fitting separate cells by `c) count recovered some of the lost advantage.
The remaining gain over pooling passed the threshold in IT but
was inconclusive in ZL. This narrows the interpretation of the drop
and leaves the residual effect open.

## Evidence

Each entry gives matching minus pooled in equal-group bits per word
with a paired resampling range, or a contrast of those gains.

| Contrast | ZL | IT |
|---|---:|---:|
| Blind to c | +.075600 [.040562, .113414] | +.083944 [.048749, .121580] |
| Restrict outcomes using c | +.006958 [−.025425, .039272] | +.009547 [−.015386, .035794] |
| Refit using c | +.018643 [−.005510, .045584] | +.030296 [.011944, .052637] |
| Blind minus refit | +.056957 [.034650, .079317] | +.053647 [.032156, .076398] |
| Blind minus restricted | +.068643 [.042105, .094820] | +.074397 [.044940, .102770] |
| Restricted minus refit | −.011686 [−.028096, .004042] | −.020750 [−.036085, −.004465] |

For the refitted forecast, matching minus opposite was +.110081
ZL [.056306, .170660] and +.119765 IT [.080198, .169292].
The two primary drops passed. Neither a joint residual advantage
nor a small residual passed. The masked contrast describes one
diagnostic in these forecasts. The masking step also changes which
predictions must sum to one. It does not establish that `c) is the
historical cause of the cohort difference. One fixed backoff cannot
exclude other sample-size effects. This is reused TRAIN evidence
and falls short of an intermediate breakthrough.

The exact backoff and shortening scope is closed. A distinct next
question is whether `c`-bearing words cluster within lines beyond
what their lengths, position, and each line's inventory predict.

## Verification

Both phases used the same 18,095 words, including four singleton
outcomes, and preserved all 2,257 line identities. Direct fitting
and floating predictions agreed with subtractive fitting and
rational predictions. The drop decomposed word by word and by
group. Four sealed derived TRAIN passes are closed.
