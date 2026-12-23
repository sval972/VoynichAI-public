_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1714 — Does generating new scaffolds need a calibrated rate or lexical pieces?

## Bounded decision

1. Select a complete fresh-spelling comparison. E1713 RIGID
   misses only off-fold novelty in its four generation panels.
   One explanation is that the model chooses unfamiliar
   scaffolds too rarely. A different explanation concerns
   which new scaffold is written. Separate those components
   at equal membership probabilities. E1688 did so for word
   familiarity at supplied shapes. E1670 compares within-width
   splices. This test withholds both width and outside spelling.
2. Park further memory tuning. Use E1713 RIGID unchanged for
   duration, memory opportunity and exact-copy probability.
3. Park protected and new external sources.

## Complete conditional laws

Use one pinned E008 derived TRAIN pass per phase. SHA history
UNKNOWN, reconciled with E008, E1628, E1670, E1688, E1712
and E1713. Same strict separate views, conditional class,
position roles, first-word exclusions and recorded page
history as E1713. No actual query width, shape, knownness,
word identity or target flanks supplied.

BASE reimplements E1713's original RIGID fresh distribution.
OPEN and PARTS divide each role's fresh draw into scaffolds
seen in that fitting role and unseen ones. Seen draws use
the same group-balanced empirical table in both models.
Use identical calibrated unseen probabilities. For each
role, estimate them in nested held-group TRAIN folds by
equating equal-group expected and observed unseen-scaffold
rates under the fixed copy probability. Account for the
observed earlier donors' membership. Clip the solution to
[.02,.98] and retain all clipping. An empty stock gives
unseen probability one. The outer fit has more data than
its inner stocks, and that coverage mismatch is retained.

On the unseen branch OPEN draws two stopped-unigram flanks
as in E1713, conditioned on the pair being unseen. PARTS
draws the two complete flanks independently from the role's
empirical marginals, each with twelve pseudo-events from the
same open law, and conditions on the same unseen set.
Charge the exact finite seen-mass sum in each normalization.
Reject seen draws when sampling. Cap each rejection sequence
at 10,000 and preserve failure. Both complete laws give
positive probability to every legal word.

## Frozen decisions

Keep identical CLOCK and RIGID settings for all laws. Fit
no parameter on a target group. In simulation share memory
decisions, donor indices, widths and OPEN/PARTS membership
choices. No simulated output uses the actual target words.
Retain all full and novel word scores and the role-unseen
scaffold panel. Support full 200/20, novel and novel-scaffold
80/15. Directional composition gain needs >.03 bits per
word with positive paired lower endpoint over the other
calibrated law in both novel-scaffold panels and positive
full mean in both views. Report each calibrated law versus
BASE separately. Use 2,000 fixed-score group draws.

Keep E1713's six absolute generation criteria and 39
replicates. Also report observed and predicted role-unseen
scaffold rates with the same .05 margin and finite draw
range. That diagnostic does not replace the absolute
full-word panel. Analyze i primary and e separately.
The observed single-run class and layout remain supplied.
No physical unit, chronology, language or meaning.

Qualify finite complement normalization, paired membership
draws, nested scope, source loader and invented prediction
and generation audits. Expected under two minutes per phase.
Hard 180 s, 512 MiB, 16 MiB final and 4 MiB progress.
No raw, images, protected, outside data, prior payloads,
