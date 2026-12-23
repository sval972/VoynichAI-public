# E1712 — A two-phase duration rule predicts i better, with joint generation still unresolved

## In plain language

Each model had to predict the complete spelling of a word with one
internal i or e run. They all generated the surrounding spelling
the same way. One used a fixed chance of continuing the run.
Another changed that chance after the first sign. The third joined
pieces made of one or two signs.

The rule that changes after the first sign predicts i words better
than both rivals in each transcription, including unfamiliar words.
None of the models reproduces all the observed properties. Even
the winning i model makes too few doubles, unfamiliar spellings
and repeats. For e, no rule wins the score comparison. Next
compare two ways of reusing earlier page spellings to see which
can account for exact repeats and length variants together.

## Frozen evidence

CLOCK_SCORE_ADVANTAGE for i and UNRESOLVED_COMPLETE_SPELLING
for e. No joint generator for either sign. AUDIT_PASS with
maximum 7.105e−15. The table gives equal-group complete-word bits
and paired ranges. Relative gains isolate the duration component
because the scaffold law is common.

| Witness | Panel | Words | CLOCK − GEOM | CLOCK − BURST |
| --- | --- | ---: | --- | --- |
| ZL | FULL | 910 | +0.64179 [0.46031,0.80398] | +0.03530 [0.01744,0.06399] |
| ZL | NOVEL | 253 | +0.33008 [0.07147,0.57218] | +0.05503 [0.01409,0.12481] |
| IT | FULL | 2,297 | +0.64747 [0.50166,0.77596] | +0.03752 [0.01830,0.06663] |
| IT | NOVEL | 484 | +0.35204 [0.16403,0.52470] | +0.03845 [0.00102,0.08106] |

i generation uses the retained layout of 910/2,297 positions
with 435/1,131 closest eligible line pairs. Of those pairs,
137/336 are adjacent in the original line. No actual lengths,
scaffold, word identity or full first word is supplied.

| Witness | Measure | Observed | CLOCK median | Registered check |
| --- | --- | ---: | ---: | --- |
| ZL | S2 | 0.71651 | 0.60060 | miss |
| ZL | S3 | 0.02934 | 0.02532 | pass |
| ZL | width | 5.83377 | 5.90152 | pass |
| ZL | novel | 0.29890 | 0.18370 | miss |
| ZL | repeats | 0.04653 | 0.02036 | miss |
| ZL | stretch | 0.02888 | 0.01497 | pass |
| IT | S2 | 0.73130 | 0.57751 | miss |
| IT | S3 | 0.03414 | 0.02334 | miss |
| IT | width | 5.59093 | 5.69123 | pass |
| IT | novel | 0.19991 | 0.14684 | miss |
| IT | repeats | 0.08685 | 0.01731 | miss |
| IT | stretch | 0.04046 | 0.02248 | pass |

The novel, repeat and S2 checks fail for CLOCK in both i views.
The e samples contain 2,042/4,950 eligible words. Their joint
novelty and duration checks fail. Every law generates all 39
cohorts with the same scaffold draws within a replicate. The
independent audit agrees on all generated hashes. The observed
single-run membership and layout remain supplied. These are
conditional spelling predictions, with no physical piece, meaning
or certified intermediate breakthrough.

Two derived TRAIN passes closed. Native phases under ten seconds
and 99 MB. No protected, raw, images, outside data, older result
payload or retry.
[Protocol](../experiments/E1712_SINGLE_RUN_COMPLETE_SPELLING_PROTOCOL.md)
and closure.
