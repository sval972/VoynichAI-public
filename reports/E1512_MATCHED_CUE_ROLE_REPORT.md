# E1512 — neither tested cue transfers usefully within pages

**INDEPENDENT_COMMON_TARGET_PREFERRED, AUDIT_PASS.** Freeze3bd194f8f809bc3bc0b85bd24128259f0bc27471.

## Plain-language explanation

**Question.** Did the earlier first-word cue fail because first words have a
special role, or does this frozen spelling-profile cue fail more generally
within a page?
**Approach.** Compare actual first and second words as cues for exactly the
same later words. Keep the models and cue probabilities matched. For each pair
of lines on a page, compare actual cue-pair allocation with swapping the entire
two-word cues while future strings stay fixed.
**Finding.** Leaving the future's profile independent of both cues predicts
better than either coupling in both transcriptions, passing the frozen rule.
The second cue does not supply the positive control needed to isolate a special
first-word transfer failure. The first-versus-second difference is uncertain.
**Limitations.** This constrains these frozen profile-coupling mechanisms. It
does not prove absence of line structure or establish that all earlier profile
gain comes from pages. Cue shapes and other line-specific factors remain.
**Next.** Park cue/profile variants. Test closed-word-loop orientation, where
reversibility has a parameter-free implication even with arbitrary initial and
ending preferences, subject to a prospective finite-support check.

## Registered contrasts

Equal-group COMPOSITE bits per COMMON future word,95%fixed-fit group ranges:

|Contrast|ZL_EVA|IT_EVA|
|---|---:|---:|
|SECOND − FIRST|.000635 [−.047636,.046220]|.009684 [−.037868,.058130]|
|SECOND − INDEPENDENT|−.040967 [−.075202,−.009312]|−.068652 [−.105946,−.037558]|
|FIRST − INDEPENDENT|−.041602 [−.082518,−.006341]|−.078336 [−.132240,−.034411]|

INDEPENDENT beats both other laws by>.01 with positive reverse lower95% in
BOTH views, satisfying its exact registered winner criterion. Do not call this
equivalence or a universal rejection of initial cues, latent styles or language.

All682/1575lines,4,318/11,101COMMON futurewords (15,419total),43/45groups retained.
Nondegenerate cue-pair assignments4,464/24,373 across42/44groups pass support.
Identical cues, unpaired lines and zero groups remain under original-common-
future denominators. Every actual word0/1 is observed; words2..end are targets.
This is a different target from E1511; its original full/feature result stays
unchanged and is not retroactively accepted or repaired.

## Correctness and exposure

Producer7.47s/auditor6.26s. Independent four-class-pair sums versus products of
separate class sums agree with complete maxdelta4.05e-12 below frozen1e-9.
All three joint cue marginals equalQ(c0)Q(c1), with identical futureword marginals;
full finite joint normalization and both known-role positive controls passed.
Classes integrated before exact1/2assignment normalizer; source digests/identities
and count/role refusal checks passed. Overlapping tasks are composite scores,
not a fullpage likelihood; physicalgroup bootstrap retains their dependence.

Six new E1165TRAIN/owned E1500passes closed, no new model/feature/alpha fitting.
No annotation/protected/raw/image/sourcepage/external access. Same off-fold
common/class count digests, groups and priors. Actual cue exposures and source
versions remain distinct. No prefix-window search, E1138update rerun, E1501start
law reopening or E1511feature/suffix rescue.

Earlier E1157/E1158 shape-calibration lessons are consistent cautions, not the
same word-level test and not retroactive evidence. The present result supplies
no semantic header, writer/topic identification, reading direction, language,
decipherment or certified intermediate breakthrough.
