# E1716 — The run-class component fixes generated duration and loses whole-word forecasts

## In plain language

The models now predict every retained word without being told
whether it contains a single internal i run. We kept the
baseline's probability of producing such a word and changed
how it spells words in that class. The replacement produces
more realistic run lengths. It also gives the actual spellings
lower probability in both transcriptions, with larger losses
on unfamiliar words.

Learning a different rate for choosing the class does not
repair that score loss. No model reproduces all the generation
checks. Next isolate the loss by changing the run-length rule
and the rest of the spelling one at a time.

## Frozen evidence

UNRESOLVED_COMPLETE_CLASS, AUDIT_PASS 1.421e−14. All
support gates pass. MATCHED equals BASE on every observed
non-class word at matched class mass and common memory.
The table gives equal-group complete-word bits.

| Witness | Panel | Words | MATCHED − BASE [range] |
| --- | --- | ---: | --- |
| ZL | CLASS | 910 | -1.02069 [-1.76249,-0.19095] |
| ZL | FULL | 5,000 | -0.25844 [-0.39926,-0.13802] |
| ZL | NOVEL | 1,300 | -1.00340 [-1.49451,-0.55863] |
| ZL | NOVEL_CLASS | 253 | -5.25440 [-7.44952,-3.20515] |
| IT | CLASS | 2,297 | -1.02381 [-1.53978,-0.54702] |
| IT | FULL | 12,676 | -0.20395 [-0.30117,-0.10228] |
| IT | NOVEL | 2,557 | -1.02799 [-1.34941,-0.72883] |
| IT | NOVEL_CLASS | 484 | -5.94554 [-7.39357,-4.45398] |

CALIBRATED minus MATCHED on full words is −.00148 in ZL
and +.00053 in IT. Both group ranges cross zero. All
baseline and replacement models generate the class rate within
the declared check. The two replacements also clear S2, S3,
mean width and both adjacency rate checks in both views.
Complete-word unfamiliarity remains outside all finite
generated ranges.

| Witness | Rate | Observed | BASE median | MATCHED median | CALIBRATED median |
| --- | --- | ---: | ---: | ---: | ---: |
| ZL | class_rate | 0.17596 | 0.18187 | 0.17677 | 0.19359 |
| ZL | S2 | 0.71651 | 0.57870 | 0.72320 | 0.72309 |
| ZL | S3 | 0.02934 | 0.07913 | 0.02719 | 0.02634 |
| ZL | novel | 0.29525 | 0.22822 | 0.24242 | 0.24430 |
| IT | class_rate | 0.17738 | 0.17153 | 0.17498 | 0.18505 |
| IT | S2 | 0.73130 | 0.55229 | 0.72825 | 0.72739 |
| IT | S3 | 0.03414 | 0.07977 | 0.03274 | 0.03252 |
| IT | novel | 0.22955 | 0.18636 | 0.19649 | 0.19940 |

The group-balanced class model's absolute duration improvement
and relative spelling loss are separate decisions. The target
class, spelling, width and endpoints are withheld, while
recorded page and roles remain supplied. The comparator uses a
role-specific stopped first-order law plus empirical words.
No physical unit, history, language, meaning or certified
intermediate breakthrough.

Two exact TRAIN passes closed, under 21 seconds and 106 MB.
No raw, images, protected, outside access, older payload or
retry.
[Protocol](../experiments/E1716_UNSUPPLIED_RUN_CLASS_PROTOCOL.md)
and closure.
