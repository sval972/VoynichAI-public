# E1438 — Can an internal gallows forecast the next word beyond the junction?

Cycle 73 block 3. Select a cross-word prediction. A word-local
model with the supplied junction and placement cues predicts no
increment from the internal gallows form. A state or lexical
dependence spanning the boundary can leave an increment. E1387
tested Currier transfer of endpoint interactions. E1416 tested a
remote opening cue for next-word q. E1434–E1437 scored neighbors
inside the same word. None tests this internal-form cue for the
next word's first literal sign. Park further cross-letter forecasts.

Use E1431's parser and whole-line exclusion. Admit a word followed
by another word on the same line, with exactly one parsed gallows
in the source word and at least two parsed units after it. The
two literal suffix characters are then downstream of the gallows.
Predict the next word's first literal character over the sealed
frame alphabet. Supply both models the source's last two literal
characters, its parsed length capped at five, whether the gallows
is the first parsed unit, the exact gallows identity, whether the
next word is last, and next literal length capped at four.
Length is supplied as a control, so this is a conditional
forecast rather than a full next-word generation test.

Use off-fold frequencies with half-count smoothing for the
global distribution. Shrink the distribution given the last
literal character and next-last role to global with eight
pseudo-observations. Shrink the full pooled cell to that
distribution with eight pseudo-observations for BASE. FORM
supplies plain versus wrapped and shrinks that exact cell to BASE
with eight pseudo-observations. Keep all target identities and
donor counts. Score exact cells with at least three off-fold
examples of each form. Require at least 60 retained opportunities
across 12 physical groups, including at least 20 opportunities
in eight groups per form in each witness. If one witness fails,
report UNASSESSABLE_SUPPORT and summarize any passing witness.

Compare FORM minus BASE, equal-group bits per target, paired
2,000 resamples, seeds 1438000 and 1438001 and the E1416 near-zero
rule. Also report descriptive separate form means. In both
witnesses require a mean greater than .01 and positive lower
endpoint for CROSS_WORD_GAIN, a mean below −.01 and negative
upper endpoint for BASE_GAIN, or intervals inside [−.02,.02]
for SMALL_GAP. Otherwise UNRESOLVED. A gain shows dependence
beyond the supplied controls but can still reflect word identity,
line state or topic. A small gap applies only on common support.
A support failure closes the exact design without a new grid.

Four exact E1165 TRAIN-derived passes, E1404/E1431 history
retained. No raw, images, new sources, annotations, protected
data or historical runner. Alternate parsers and direct versus
subtracted fold counts, rational and float scoring, separate
bootstrap paths. Owned checks cover two downstream units,
word boundaries, normalized distributions, held-fold exclusion
and exact shrinkage fallback. 90 seconds and 4 MiB per archive.
Preserve any failed original and retire unused passes.
