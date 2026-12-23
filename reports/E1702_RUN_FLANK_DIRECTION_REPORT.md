# E1702 — A following-sign gain for typed i weakens on unfamiliar spellings

## In plain language

We hid the number of signs in each internal run, then predicted
it from its position alone or with one immediate neighbor.
In both transcriptions the following sign gave better i
forecasts than the preceding sign on the full sample and on
the agreed words. The gain stayed below the preset requirement.
On words absent from the fitting groups it weakened in one
transcription and reversed in the other. For e the preceding
sign helped on the full samples, with one unfamiliar sample
again reversing the direction. The test leaves the directional
rule unresolved.

The models knew that a run was present and where its surroundings
lay. They could still miss how often runs last for two or more
signs. The result concerns literal typed spelling and does
not identify a graphical unit. Next test if words that differ
only in run length provide direct evidence of length alternatives
beyond nearby-letter association.

## Frozen evidence

UNRESOLVED_DIRECTION for i and e. AUDIT_PASS, maximum
2.776e−17. The exact-anchor roster contains 4,665 words
in 679 common lines. All full, anchored and novel panels
clear the support rule. Scores are equal-physical-group bits per
run and the ranges are paired group resamples.

| Sign | Witness | Panel | Runs | RIGHT − LEFT [range] | RIGHT − BASE | LEFT − BASE |
| --- | --- | --- | ---: | --- | ---: | ---: |
| i | ZL | FULL | 912 | +0.04997 [+0.00904,+0.10016] | +0.04281 | -0.00717 |
| i | ZL | ANCHORED | 833 | +0.04880 [+0.00629,+0.10086] | +0.04637 | -0.00244 |
| i | ZL | NOVEL | 255 | +0.02788 [-0.04304,+0.09367] | +0.00830 | -0.01958 |
| i | IT | FULL | 2,313 | +0.04600 [+0.00242,+0.09846] | +0.05757 | +0.01157 |
| i | IT | ANCHORED | 833 | +0.04809 [-0.00604,+0.10445] | +0.05636 | +0.00827 |
| i | IT | NOVEL | 496 | -0.06219 [-0.15077,+0.02448] | -0.00296 | +0.05923 |
| e | ZL | FULL | 2,217 | -0.10549 [-0.16804,-0.04241] | -0.00038 | +0.10511 |
| e | ZL | ANCHORED | 2,082 | -0.09837 [-0.16108,-0.03062] | -0.00201 | +0.09635 |
| e | ZL | NOVEL | 694 | -0.10398 [-0.18364,-0.02430] | -0.04216 | +0.06183 |
| e | IT | FULL | 5,332 | -0.08930 [-0.13302,-0.04485] | +0.02553 | +0.11483 |
| e | IT | ANCHORED | 2,082 | -0.10086 [-0.17105,-0.03076] | +0.00884 | +0.10969 |
| e | IT | NOVEL | 1,291 | +0.03441 [-0.02986,+0.10173] | +0.01049 | -0.02392 |

The i full-view observed double rates are .68439 and .68810,
versus RIGHT expectations .60971 and .58903. The two i novel
3+ rates are .06888 and .06520, versus RIGHT expectations
.02378 and .01538. All i absolute panels fail for all models.
For e, LEFT passes the two rate margins in both full views
and misses in both anchored views. The ZL novel rate panel
passes for all three. The IT novel panel misses for all three.
The absolute check concerns the supplied run cohort.

The original invented assertion incorrectly required a constant
flank to reproduce BASE exactly despite the additional smoothing.
The assertion was corrected before any native pass, preserving
its original receipt and the original model and decision rule.
Two exact derived TRAIN passes closed, under nine seconds and
101 MB each. No raw, images, protected, outside data, prior
payload or native retry. No language evidence or certified
intermediate breakthrough.

[Protocol](../experiments/E1702_RUN_FLANK_DIRECTION_PROTOCOL.md)
and closure.
