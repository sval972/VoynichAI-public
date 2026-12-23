# E1710 — Neighboring word edges give no repeatable gain for run length

## In plain language

We predicted the length of a typed run with the rest of its
word supplied. The comparison then added either the last sign
of the previous word or the first sign of the next word. All
three predictors received the same weight of training evidence.

The following edge gives a small improvement for i in both
transcriptions. Neither improvement clears the preset rule.
For e the directions vary by transcription and the gains are
small. The comparison gives no clear added value to either
neighboring edge. This leaves broader context effects open.
Next ask whether two features inside the same word, leading q
and the choice of run length, behave as separate choices.

## Frozen evidence

UNRESOLVED_EXTERNAL_CONTEXT for both signs, AUDIT_PASS with
maximum 1.388e−17. The universal alignment gives 3,044 exact
consecutive three-word matches in 679 common lines. Both full
known and informative panels and both anchor panels are
supported. The table gives equal-group bits per run on the
informative panels.

| Sign | Witness | Events / groups | LEFT − BASE [range] | RIGHT − BASE [range] |
| --- | --- | ---: | --- | --- |
| i | ZL | 369 / 36 | -0.02867 [-0.07530,+0.00840] | +0.00561 [-0.01696,+0.02522] |
| i | IT | 1,179 / 42 | +0.01253 [-0.00045,+0.02615] | +0.03239 [-0.00367,+0.06133] |
| e | ZL | 713 / 31 | -0.00018 [-0.01577,+0.01310] | -0.01118 [-0.03447,+0.01360] |
| e | IT | 2,197 / 40 | +0.00520 [-0.00848,+0.01902] | +0.01400 [-0.00546,+0.03622] |

For i the anchor RIGHT gains are +.01427 and +.02672,
both ranges crossing zero. The positive ZL RIGHT − LEFT
informative point of .03428 stays below its .05 margin and
does not imply improvement over BASE. All i rate panels miss
for every model. All e models meet the rate margins on the
informative and anchor panels, and miss on the known panels.
The unfamiliar cohort is supported for IT e only. There all
three laws coincide. No actual first word, complete word
generation or positional causality is supplied by the test.
No language, meaning or certified intermediate breakthrough.

Two exact derived TRAIN passes closed, under ten seconds and
104 MB per phase. No protected, raw, image, outside source,
old payload or retry.
[Protocol](../experiments/E1710_EXTERNAL_NEIGHBOR_RUN_PROTOCOL.md)
and closure.
