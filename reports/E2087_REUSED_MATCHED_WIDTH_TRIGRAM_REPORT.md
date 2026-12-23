# E2087 — The whole-word spelling advantage carries to the reused EVA roster

## In plain language

We fit the three earlier models on eligible training
groups, then tested them on the 17 previously used
validation groups covered by the standing permission.
Every model gives the same probabilities to word lengths.
The model that looks back two signs gives the recorded
words better scores in both transcriptions, including
words absent from the fitting sample. It also puts the
right overall amount of probability on unfamiliar
spellings in both readings under the stated tolerance.

The independent repeat predictions still fall short of
the acceptance rule. These pages have been evaluated
before. Agreement across them extends the tested
spelling result without supplying a fresh confirmation
or a reading. The next training study, selected before
any of these evaluation records were opened, asks whether
the longer context helps choose a next sign or when to
stop a word.

## Frozen spelling comparisons

**REUSED_MATCHED_WIDTH_TRIGRAM_ADVANTAGE**, with
**VAL_EXPOSED_NEVER_TRAIN_DESIGN**. Separate word
scores use the same role-by-width laws, all eligible
TRAIN fitted before the first reused read and equal
physical-group weights. Ranges use 2,000 group
resamples and every comparison below passes the
.02-bit practical margin and deletion requirements.

| Witness and cohort | Words/groups | Trigram − bigram [range] | Trigram − CAL_CLOCK [range] |
| --- | ---: | ---: | ---: |
| ZL all | 2,022/17 | +1.01363 [+0.88127, +1.14481] POSITIVE | +0.54027 [+0.36435, +0.73013] POSITIVE |
| IT all | 5,130/17 | +1.03347 [+0.87498, +1.18979] POSITIVE | +0.36386 [+0.15366, +0.56062] POSITIVE |
| ZL unfamiliar | 536/17 | +0.67859 [+0.42376, +0.94120] POSITIVE | +1.58999 [+1.36200, +1.82910] POSITIVE |
| IT unfamiliar | 980/17 | +0.77294 [+0.37429, +1.20645] POSITIVE | +1.71325 [+1.35929, +2.06341] POSITIVE |

CAL_CLOCK gains +.47336/+.66961 bits over bigram
on all words, while losing −.91140/−.94031 bits on
the unfamiliar subset. The unfamiliar scores use the
same complete word probabilities as the full cohort.

## Absolute checks

The observed unfamiliar rates are 30.803% and
22.395%. The observed same-role exact-repeat rates
are .733% and .912% on 1,927 and 5,032 opportunities
in original literal page/source order. The table
gives observed minus expected percentage points.

| Witness and event | Bigram | Trigram | CAL_CLOCK |
| --- | ---: | ---: | ---: |
| ZL unfamiliar | −13.09268 [−17.08773, −8.89245] NEGATIVE | +0.24469 [−3.88669, +4.56202] EQUIVALENT | +3.53778 [−0.69527, +7.80472] OPEN |
| IT unfamiliar | −13.56462 [−16.50802, −10.77145] NEGATIVE | −1.73975 [−4.62312, +1.12654] EQUIVALENT | +1.89259 [−1.24499, +4.79690] EQUIVALENT |
| ZL exact repeat | +0.53007 [+0.10343, +1.07732] OPEN | +0.44003 [+0.01187, +0.95577] OPEN | +0.44172 [+0.02299, +0.94928] OPEN |
| IT exact repeat | +0.67402 [+0.31714, +1.06254] POSITIVE | +0.58669 [+0.22352, +0.98550] OPEN | +0.55913 [+0.19002, +0.93882] OPEN |

Trigram reaches unfamiliar-mass equivalence in both
views. The other comparisons are as shown. All six
exact-repeat ranges point toward underprediction,
but only IT bigram crosses all parts of the positive
decision rule at the .5-point margin. None reaches
the required repeat equivalence. The joint result
concerns independent complete-word spelling on a
stated typed representation at equal widths.
There is no historical process, translation, or
certified intermediate breakthrough.

## Verification and closure

Freeze `9aaf472c7f1179093360c8794e904fb2e0e9c3e7`. Producer SHA256
`25d4bbcbec2f0f24262b26f89446f73746b4ca16aa21f6806fdd4c829469a49e`. Two fit seals precede the
reused projection in each phase. Current-only output
verification reconciles the authorized groups and
original tail counts, head/source journals, separate
spellings by hash, interval and deletion summaries,
and complete width arrays. The producer and auditor
agree within 1.421e−14. Their CPU wall times are
4.160 and 4.753 s with peaks under 102 MiB.
Decoded result is 2,183,698 bytes.

Two exact strict TRAIN and four exact E1111 reused
passes close. The boundary is the original 17 groups
and 34 allowed pages, excluding f57. The first word
stays outside the projection. Custody preserves the
original whole-file hashes, the scope-before-spelling
projection and the evaluation-only result designation.
No other VAL, FINAL, provider TEST, STA, raw, image
or outside data entered.

[Protocol](../experiments/E2087_REUSED_MATCHED_WIDTH_TRIGRAM_PROTOCOL.md) |
Closure |
[Preselected TRAIN question](../experiments/20261117_POST_E2087_PRESELECTED_TRAIN.md)
