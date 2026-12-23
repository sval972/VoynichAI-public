# E1996 — Do preceding signs explain the cross-role orientation gap?

## Question

E1992 found that independent spelling odds overstate how strongly
related words favor particular line roles. Its two complete-word
marginals share same-page donors but do not use the actual previous
word on each target line. A missing local spelling cue could explain
the orientation deficit. Test a complete-word model that uses that cue
against the same role-only reference and an established q/y alternative.
E1720 found a leading-q forecast gain from the preceding y. E1931
showed predictive information in the actual earlier ending and both
widths. E1995 used related context with the remaining spelling supplied
and missed joint support. Here the complete spelling and width are
scored in a broader exact cohort.

## Source and frame

Strict derived E008 TRAIN only, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Literal SHA history UNKNOWN_IN_INDEX_COVERAGE. Reconcile E008, E1720,
E1721, E1931, E1972, E1992 and E1995 from authored records. One new
producer and one auditor only. Previous exact scopes remain closed.
No raw, historical, outside, older result body, image or protected read.
Keep both EVA witnesses separate.

Retain the same 183 page rows, 252 parities, 3,732/11,104 known familiar
slots and all original line roles. Each predictor receives the familiar
words from the opposite parity and role and familiarity of the target.
It also receives the actual preceding word's width and last one or two
signs on the same line when available. The model sees those signs as
observed prior context. It receives neither target width nor spelling.
Score every held familiar word, including the first word of its line.
These are teacher-forced conditional word predictions. Simultaneous
generation and probabilities for both mutually observing parities are
outside the scope.

## Complete matched-width probabilities

BASE is the E1971 BOTH_LOCAL factored law from other-fold role and
same-page donor information. QY doubles the candidate leading-q
likelihood after the observed preceding y as in E1720, and normalizes
separately within each candidate width. QY therefore has exactly the
BASE width probabilities. The actual target width is never used to
choose the modifier at prediction time.

PAIR uses E1995's other-fold prior-20 likelihood ratio for the first
two signs of a candidate at its candidate width, the original role,
the predecessor width and those last two signs. Use the conditional
estimate divided by its estimate before learning the predecessor
ending. Normalize within every candidate width while keeping its full
BASE marginal. For missing or short preceding contexts, or a one-sign
candidate with no first pair, use the matching QY adjustment. First
words have no preceding information. All three arms are positive
normalized laws on the same familiar vocabulary. Fit no parameter
using held outcomes. Match exact total probability by width in every
role and context.

## Coherent decisions

Use the exact E1992 different-role different-line pair frame and
relative assignment endpoint. For observed unordered one-edit forms
a,b with distinct recorded roles, compute the probabilities of the
two possible assignments using that arm's conditional products, with
the two actual local predecessor contexts kept fixed for their slots.
Neither context includes the other compared word because the words
are on different lines. Fix the orientation sign from the original
BASE packed role odds, with the same arbitrary edge order and treatment
of ties as E1992. Use it in every arm. Keep both observed edit types
and do not make them alternative primary tests. Baseline packed odds
must reproduce E1992's combined mean within 10^-8 per thousand.
Only the relative orientation within a supplied near pair is checked.
The occurrence probability of the unordered pair is outside this
endpoint. Word forecasts nevertheless pay for the entire familiar
spelling, including width.

A view needs 200 changed-law held slots in 25 groups for PAIR vs both
BASE and QY, 5,000 cross-role opportunities in 25 groups, and 150
observed informative near pairs in 20 groups as in E1992. Use
equal-group scores, 2,000 fixed group draws and all single-group
deletions. Require PAIR gains >.01 bits over both BASE and QY under
the frozen positive rule. Orientation residual adequacy requires
group ranges and deletions within ±1 per thousand. A deficit is
robust under the matching negative rule. Classify repair only if
PAIR improves complete predictions and meets orientation adequacy
in both witnesses. Report any persistent deficits and incomplete
classification at the preregistered scope. If support is insufficient,
do not infer from partial effects.

## Verification and budget

Use independent near-pair enumeration and exact width checks. Pack
the signed orientation terms outward per event to 10^12 units. No
unbounded rational sums are serialized. Include known-answer controls
where roles use opposite contexts and are assigned differently,
plus a native-scale extended spelling-support fixture and two
complete owned phases. Local 600-second and 512 MiB cap per phase,
4 MiB uncompressed outputs, group checkpoints, frozen no-source
dispatch before use. Retain any partial and retire unused passes
on failure. No rerun/backfill. Verify using output and journals only.
