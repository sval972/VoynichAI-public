_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1356 — Sharing a space propensity does not repair complete-line generation

4 November 2026. Cycle 57 block 1. Freeze `60e7253439`.
Outcome `GROUP_SCORE_CRITERION_MISSED`. Independent `AUDIT_PASS`.
Neither GROUP nor IID passed the joint generation check.

## Plain-language account

We tested a model with two ways of spacing text. One profile
favors spaces and the other disfavors them. The profiles retain
the same line-ending probabilities and relative glyph weights.
One model chooses a profile for a physical group and uses it
for every line. The other chooses separately for each line.
Both assign the same probabilities to a single eligible line.

Keeping the profile for the group did not improve prediction
under the preset rule. Both models also generated lines with
too many words and too little repeat concentration. Voynich
averaged about 7.5 to 8.3 words per line, and the model medians
were about 10.1 to 11.1. The generated repeat concentration
medians were close to zero, compared with about one extra
repeat per 1,000 pairs in the manuscript after vocabulary
adjustment.

This constrains one fixed way to share space propensity. The
training fits use selected lines without selection-aware
refitting, while the final probabilities and sampling condition
on the registered eligibility rule. Too many words could
reflect long generated lines, excess spaces at the same length,
or both. Next screen a fixed-length comparison using the
existing complete-line archives to separate those possibilities
before proposing another production rule. Keep the exact tilt
and profile comparison closed. No intermediate breakthrough,
language or reading was established.

## Frozen evidence

Joint held-out score gains in bits per line, equally weighted
across physical groups, with central 95% group ranges.

| Reading | GROUP minus IID | GROUP minus pooled BASE |
| --- | ---: | ---: |
| ZL | −.097913 [−.195355, −.012026] | −.088455 [−.203591, .024754] |
| IT | −.012666 [−.122397, .094949] | −.023009 [−.180625, .176482] |

All four means were negative. Only ZL GROUP minus IID has a
range wholly below zero. The registered positive conjunction
missed.

Generated values are medians and central 95% cohort ranges.
Concentration is excess exact repeats per 1,000 unordered
tail pairs above the group vocabulary reference.

| Reading and condition | Mean words per line | Concentration |
| --- | ---: | ---: |
| ZL observed | 7.499 | 1.050 |
| ZL GROUP | 10.098 [9.392, 10.984] | −.102 [−.807, .993] |
| ZL IID | 10.135 [9.327, 10.813] | .047 [−.747, 1.172] |
| IT observed | 8.267 | 1.257 |
| IT GROUP | 11.109 [10.630, 12.087] | .080 [−.487, .704] |
| IT IID | 11.026 [10.294, 11.608] | .098 [−.559, .930] |

Both generation models miss the word-count check in both
readings. Only ZL IID meets the concentration range and point
margin. All actual line identities were retained.

## Verification and closure

All 92 focused checks passed. The audit calculated eligibility
mass by iteration and replayed the sampler with a separate
selection calculation. It reproduced 176,046 accepted generated
lines, 50,515 rejected-attempt counts, all 156 cohort hashes and
the scored contrasts. Producer and audit took 22.93 and 59.24
seconds. The two compressed aggregate packets total 909,606
51% used and 49% remaining. The secondary window was unavailable.
