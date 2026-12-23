# E1465 — Shared versus distinct continuation after ch and sh

Cycle 78 block 5. E008 demonstrates representation
sensitivity, and E1197 tests whether compound-specific
rules suffice for an interior prediction effect. Here a
single shared continuation state for literal `ch` and `sh`
predicts equal next-sign distributions after supplying the
same local position and previous sign. A distinct-state
rule predicts a gain from preserving their identities in
the model. These are literal transcription patterns, with
the physical units and sound values open.

Use the separate exact E1165 TRAIN frames. Take all literal
occurrences of `ch` or `sh` inside one word with a following
literal sign in that word. Retain terminal occurrences as
unscored and keep all line identities. Other spellings and
compound patterns remain literal and unchanged. Define the
shared cell by first/interior/last word role, the sign just
before the pair or START, the zero-based offset of the pair
capped at three, and the number of signs after the pair
capped at four. Predict the immediately following sign over
the full frozen literal alphabet.

Fit each held group's cell on the other physical folds.
Require at least four fitting events for each bench identity
in that cell. Give each identity effective mass equal to
the smaller fitting count by rescaling its entire histogram.
The common prior is the off-fold continuation distribution
across both identities, with half counts across the literal
alphabet. DISTINCT adds eight common prior observations
to each rescaled row. SHARED is the mean of the two rows,
so the rivals have identical class-averaged predictions
in a balanced context. Score both on exactly the same slots.

Require 150 supported targets across 15 physical groups
and at least 25 supported targets of each identity per
witness. Primary mean is equal-group bits per supported
target, with 2,000 group draws, seeds 1465000/1465001.
DISTINCT_GAIN requires both means >.01 and lower bounds >0.
SHARED_GAIN mirrors it. SMALL_GAP requires both ranges inside
±.01. Otherwise UNRESOLVED, or UNASSESSABLE_SUPPORT at a failed
joint gate. A separate robustness summary uses exact whole
words absent in the fitting folds, only if each witness has
40 such targets across 10 groups and at least 10 of each
identity. Report its coverage either way. This subset is
descriptive and cannot rescue a primary miss. A gain rejects
this shared forecast on the scored support, with lexical
selection and allography still possible explanations.

Four exact derived TRAIN passes. No old archive model,
original sources, protected data, images or external access.
Use alternate literal traversal, subtractive fitting,
rational weighting, and alternate group bootstrap. Owned
checks verify word boundaries, balance, equal pooled
marginals and the output envelope. 90 seconds and 4 MiB per
phase. Preserve original failures and retire unused passes.
