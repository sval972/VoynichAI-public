# E117: Fixed conditional references for Arabic electronic text

Registered and completed 2026-10-01. This experiment uses E116 repetition0/budget512 only, with no new text exposure. [Protocol](../experiments/E117_arabic_references_protocol_v1.md); [registration](../data/metadata/E117_preregistration.json); verified results.

## Question and frozen comparison

Can the previous word's final codepoint carry conditional information even when adding it worsens absolute prediction? For each of the two pre-existing views, retain the actual model and 99 fixed references. Shuffle target labels within exact length/position contexts independently in fitting and evaluation. Refit the same EDGE predictor; vocabulary, smoothing, x/c and c/y margins remain fixed. Reference tables need not be coherent word sequences.

The registered prediction was actual gain above the reference mean in each view. It passes for INCLUSIVE and fails for UNMARKED_PARAGRAPHS. No alternate draw, shuffle family, context or predictor is substituted.

## Observations

Gain is CTX loss minus EDGE loss in bits per target; positive means EDGE helps. All rows concern the single frozen draw, not the 16-draw E116 averages.

| View | Actual gain | Reference mean | Actual minus mean | Greater / equal | Conservative rank |
|---|---:|---:|---:|---:|---:|
| INCLUSIVE | -0.080582428 | -0.163612735 | 0.083030308 | 2 / 0 | 3/100 |
| UNMARKED_PARAGRAPHS | -0.153011012 | -0.148416431 | -0.004594581 | 48 / 0 | 49/100 |

The exact rank counts the actual plus every reference that is greater or equal; ranks use rational products, not rounded gains. Inclusive actual prediction remains worse than CTX but better than 97 of the 99 conditional references. Unmarked actual prediction is worse than the reference mean and falls near the middle. These answers differ from absolute usefulness.

## Support and verification

- INCLUSIVE: fitting 1536 rows/19 context cells, with 1513 rows in cells with multiple x and y; evaluation 192 rows/12 cells, with 184 such rows. References change [1243, 1313] training and [140, 165] evaluation labels; all 99 change the fitted edge table.
- UNMARKED_PARAGRAPHS: fitting 1536 rows/16 context cells, with 1528 rows in cells with multiple x and y; evaluation 192 rows/12 cells, with 186 such rows. References change [1264, 1331] training and [135, 158] evaluation labels; all 99 change the fitted edge table.

Independent replay checks label orders, source selection, count tables, vocabulary, context margins, every prediction/probability/loss, exact invariant U/CTX products, and both ranks. 200 fits, 38,400 predictions, 115,200 probabilities, 20 scientific tests and 6,970 prior artifact hashes pass. Each reference has a stored checkpoint; the independent integer-rational scorer is preserved from E104. A pre-run indentation error was corrected before any data preparation or model fit; no scientific result was replaced.

## Inferences and limitations

The inclusive draw supports a finite conditional comparison; the unmarked draw supplies no corresponding advantage. This does not establish a general Arabic property, a bracket effect or absence of word-to-word association. The two views contain different fitting/evaluation samples; editorial conventions remain unresolved. Both come from one edited medical work and one held-out calibration book, with overlapping developmental draws. The finite ranks are not source-population p-values. Vocabulary uncertainty, sparse contexts and source-group shift remain possible explanations rather than established causes.

Book2 and all main native holdouts remain closed. No manuscript reading, sound value, language identification or historical control certification follows. Reference-family tuning is closed after this experiment. [Next design](../experiments/E118_design_brief.md) specifies an unchanged-model learning curve, retaining the original draws.

## Plain-language explanation

We asked whether knowing how one word ends tells us anything about how the next word starts. First we kept the real Arabic examples. Then we scrambled the next-letter answers in a carefully limited way, preserving the information already available to the simpler predictor.

In the larger, inclusive sample, the real examples did better than almost all scrambled comparisons. In the sample drawn only from paragraphs without visible editorial marks, they finished around the middle. In both samples the more complicated predictor still lost to the simpler one on the real examples. A relationship can therefore be detectable without being useful to this particular predictor.

The samples contain different text, and we have not established what the edition's marks mean. We cannot blame those marks for the difference, or infer anything about the Voynich manuscript's language. Next we will give the same models more fitting examples while keeping their settings and evaluation examples fixed, to see how their performance changes.
