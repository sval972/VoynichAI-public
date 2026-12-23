# E1329 — Add all eligible IT fitting lines from the same faces

4 November 2026. Cycle 51 block 4. Prospective TRAIN experiment.

E1327 found attenuation after matching fitting locations. E1328 replaced
611 common fitting lines with IT-only lines at fixed face counts and did
not resolve an increase or equivalence. Test whether retaining the common
lines and adding all eligible IT-only lines from the same faces restores
continuation gain. A positive result would show that new faces and
changed labels are unnecessary for a gain under this intervention. A
clear null at the frozen margin would favor a role for other changes,
including additional faces, groups or their weighting. This does not
separate volume from which additional signs were observed. No additional
replacement seed, amount ladder or validation access.

## Frozen design

Use the exact E1328 inputs and E1327 reference. Revalidate both TRAIN
frames, the 679 shared locations in 43 groups, consensus labels and exact
class priors. For fitting only, select every IT line with a literal
`(group,page)` identity represented in the shared set. This includes
all shared IT lines and excludes every other face or group. Require
at least 100 additional lines across at least ten groups before fitting
or reading the numeric reference. Preserve admitted, additional and
other-face line identities separately. Each fit uses only other folds.

Keep the E1327 IT estimator, original alphabet, consensus label handling,
and the complementary detailed-onset and detailed-continuation laws.
Score the same matched held-out locations for each observed transcription,
with exact tail lengths, original total K, and first word fully latent.
The E1327 matched IT-fit scores are the common-location reference.
Check matched group denominators and folds. Record per-fold lines,
words, glyphs and events and how much eligible IT fitting material remains
outside the selected faces. No new label, prior or scoring policy.

Primary effect is the enlarged IT-fit continuation-minus-onset gain minus
the common IT-fit gain, separately for each transcription. Equal group
weight, 2,000 paired PCG64 draws with seed 1329000, central 95% linear
intervals. Both means above .15 bits per line with lower bounds above
zero indicates an increase. Use the mirror rule for a decrease. Both
intervals inside ±.15 indicates practical equivalence. Otherwise unresolved.
Report pooled effects and negative groups. Compare to E1328 and the
native E1326 fitted differences descriptively.

## Exposure and limits

Six exact SHA history lookups found unknown within index coverage. E1165,
E1151, E1317, E1327 and E1328 establish prior identities and closed scopes.
Each phase may read the two E1165 TRAIN frames, E1151 bundle and matching
E1317 and E1327 numeric archives once. No original label source, raw or
protected material, image, external request or historical verifier.
Independently audit selection, fit margins and scores. Run source-free
checks before new passes. Local CPU, two to five minutes expected per
phase, 480-second and 32 MiB caps, with exclusive markers and preserved
failures. Store only identity metadata, aggregate numeric scores and weights.
