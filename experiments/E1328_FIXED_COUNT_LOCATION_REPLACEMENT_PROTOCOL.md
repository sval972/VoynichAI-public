# E1328 — Replace training locations while holding line counts and labels fixed

4 November 2026. Cycle 51 block 3. Prospective TRAIN experiment.

E1327 reduced the original fitted-rule difference after matching training
locations. That also reduced fitting size and harmonized one class label.
The next comparison changes just which IT lines enter training, holding
the number of lines on each face and the class membership constant.
If different locations within the same faces can restore the continuation
gain, line identity contributes independently of line count and group mix.
If replacement has a practically negligible effect, this particular
location intervention is insufficient. Total glyph events can still
differ, and unknown general effects of sample size remain open.

E1167 measured a different coverage effect. E1326 varied evaluation
coverage, and E1327 varied training eligibility and size together. More
validation exposure or another role partition would leave this confound
open. Use only the existing original TRAIN frames, E1317 audited labels,
E1151 alphabet and E1327 numeric reference.

## Selection and model

Verify E1327's exact 679 shared locations and 43 groups, consensus labels,
per-group query denominators and identical class priors. Make the replacement
set before reading any model effects. Within each exact `(group,page)` cell
with shared lines, choose as many IT-only lines as possible up to the
original shared count. Rank within IT-only and shared categories by
SHA256 of UTF-8 `E1328|page|locus`, breaking ties by literal page and locus.
If fewer IT-only lines exist, fill the quota with the first ranked shared
lines. Keep line and class counts on each face and in each fold. Preserve
all selected and displaced identities. Require at least 100 substitutions
across at least ten physical groups. No new groups, balancing edits,
replacement from other faces, alternates or further seeds.

Fit only the IT family using the original E1327 estimator, consensus
labels, fixed alphabet and other-fold exclusion. Use the same two
complementary detailed-onset and detailed-continuation laws and the same
shared class priors. Check exact fit-group support and record differences
in fitting word and glyph-event totals. Score both transcriptions of the
original 679 matched held-out locations. The first word remains latent.
Use exact tail word lengths and total word-count normalizers. Verify
per-group identities, line and glyph denominators against E1327.

Primary effects are the new IT-fit continuation-minus-onset gain minus
the common-location IT-fit gain, under ZL and IT observations separately.
Units are bits per line with equal physical-group weight. Paired 2,000
PCG64 group draws, seed 1328000, linear central 95% ranges. Positive requires
both means above .15 and both lower limits above zero. Negative uses the
mirror rule. Both ranges contained within ±.15 means practical equivalence.
Otherwise unresolved. Report pooled gains, negative groups, total glyph
exposure and a descriptive comparison to the original E1326 fit effects.

## Execution and closure

Six known SHA lookups were unknown within index coverage. E1165/E1151 and
the E1317/E1327 closure records establish prior use. One pass per phase
on each of the two E1165 TRAIN frames, E1151 bundle and phase-matched
E1317 and E1327 numeric archives. No new raw, protected, annotation-source,
image or external access. Audit selection, fit margins and scoring
independently. Outputs retain only identities, aggregate counts and scores
and fitted weights. Local CPU, expected two to five minutes per phase,
480-second cap and 32 MiB per phase. Preserve any original failure and
retire unused passes.
