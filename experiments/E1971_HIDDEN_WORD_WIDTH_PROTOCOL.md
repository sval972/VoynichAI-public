# E1971 - Full familiar spellings without supplied target word width

## Question

E1962 predicts complete familiar spellings using same-page lines,
with the target's actual width and role supplied. E1970 finds the
pair-matched higher-order alternatives unresolved. The information
budget still makes the target width free. Can other lines on a
page improve prediction of that width as well as spelling within
it? Does any equally informed complete-word law reproduce repeats
when it must choose widths itself? This compares page-specific
width and word preferences against equally weighted other-group
references. It does not infer physical width from typed codes.

## Source and frozen scope

Allow one producer and one auditor pass on the established E008
strict typed TRAIN archive with SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Literal lookup UNKNOWN_IN_INDEX_COVERAGE, manually reconciled with
E008, E1962, E1963 and E1970. Keep prior exact passes closed.
Use no prior aggregate payload, compiled grammar, raw material,
image, historical source, external source or protected input.
Use the original whole-line pages and parity frame from E1962
with opposite-parity donor lines and other physical folds for
fitting. Retain literal geometry, actual indexed word role and
true other-fold familiarity. Word width, any half of the word
and the exact identity are withheld. Width here means codepoint
length in the individual witness. Witnesses stay separate.

## Four complete probabilities

Factor the normalized probability of a familiar word into
its predicted width in the declared role and its conditional
spelling at that candidate width. The latter two factors are
the E1962 OTHER and LOCAL complete familiar laws. Fitting
and actual local donor counts use the same widths, roles and
strength 20. This fit evaluates every candidate width at a
target role without reading the actual held width.

For the width factor use the off-fold familiar token counts at
the original role, backing off to pooled roles only when empty.
Add one total unit of uniform mass over the known width support
to define its positive reference law. Let n be the total donor
count at that role across every width. Mix the same reference
with other-fold empirical widths or same-page donor widths,
using n/(20+n) in either arm. Combine the two binary choices
to obtain BOTH_BROAD, WIDTH_LOCAL, SPELLING_LOCAL and BOTH_LOCAL.
Every complete law sums to one and has the same support.
The two score components add exactly to the complete-word
log score, making clear what is inherited from E1962 and
what follows from a new width prediction.

For recurrence, consider only different-line pairs on the same
held parity. Reveal their original roles, withhold both true
widths, and independently predict their entire familiar words.
For each candidate width sum the appropriate same-word product
over all compatible words in the two roles. Multiply by both
predicted width probabilities and sum over candidate widths.
The model assigns positive repeat probability to real pairs
of different actual widths. Use all eligible pair opportunities
and the observed exact complete match count.

## Decision

Require 200 familiar slots in 25 groups per witness where the
width laws differ and independently where the spelling laws
differ at an observed width. The latter support check reveals
no spelling identity among candidates. Score all familiar
slots. At each component require local over broad by more than
.02 bits per word at the equal-group mean and all deletions,
with a positive fixed lower 95% endpoint in both witnesses.
Also report both-local minus both-broad complete-word scores.
Use 2,000 fixed group resamples, seed 1971000 plus 100 per
witness and fixed endpoint offsets.

Require BOTH_LOCAL observed minus expected repeats within ±1
per thousand at the point, deletions and ranges in both views.
Report JOINT if both component and rate criteria pass.
Report BOTH_SCORE_COMPONENTS, WIDTH_SCORE or SPELLING_SCORE
when the corresponding score criteria pass without the joint
conjunction. Otherwise report OPEN or UNASSESSABLE. Report
the other independent rate laws and failures. Correct word
role, observed familiarity, real same-page donors and count
geometry are still supplied. A component win does not establish
a historical writing law, translation or physical length.

## Qualification and resources

Before native access require both complete invented workflows
to recover planted page-specific widths, independently check
role-only pair opportunities and validate normalized width and
word factors. Cap each phase at 600 seconds, 512 MiB, 4 MiB
canonical result and 1 MiB progress. Checkpoint per group.
Preserve original partials and close unused passes if a phase
fails. No retry or backfill.
