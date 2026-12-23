# E1578 — Transfer remote context across q/y forms

The [decision packet](20261107_CONTEXT_TRANSFER_DECISION.md) selects a new
conditional observable after E1577. A spelling family might have the same
distribution of remote context across its edge decorations. Alternatively the
recorded form might carry its own context, or neither type might help beyond
page, scaffolds and position. No meaning or proposed language is supplied.

## Prediction and data

Use one new pass per phase on each E1165 TRAIN frame and the E1570 frozen
grouped-count rule bundle. Validate exact identities, TRAIN/fold membership and
fixed totals of 682/1,575 lines, 5,000/12,676 tail words and 43/45 groups. Keep
witnesses separate. No raw transcription, protected data, images, network or
source repeat. Each whole-group evaluation fold learns only from other folds.
Omit each recorded first word and use distances of at least two in the tail.

A site has an earlier anchor and a later context target. Its target stratum
contains the exact distance, both first/body/last roles, whether the target
immediately follows a y-ending word, and its four-coordinate scaffold (EVA and
canonical grouped lengths, leading q, trailing y). Candidate sites have the
same stratum and anchor scaffold, the same physical page and different lines.
Keep distinct anchor and target identities. All four possible anchor-target
pairs must differ by more than one character edit and have different exact
stripped cores. This filter is symmetric under target exchange. Define core
as E1575's single leading q and terminal y removal with its decoration round
trip, preserving all other characters.

Select cases greedily without reusing a target position. For each page sort
eligible site pairs by decreasing number of anchors with common donor support,
then by the exact stratum and source/target indices. Never use fitted odds,
observed orientation or its gain to select cases. Preserve disposition counts
and selected identities. Both anchors and the unordered target pair are given.
Predict the observed orientation versus its exact swap. This is a complete
probability on the two assignments, conditional on the supplied inventory,
page and geometry. It cannot evaluate free spelling or line generation.

## Three comparison laws

BASE is uniform over the two orientations. EXACT learns context counts using
the same anchor string. TRANSFER learns from other legal q/y decorations of
the same anchor core, omitting the identical spelling. Both use only donor
sites in the same positional stratum and with the same exclusion of near
anchor-target spellings. Within each contributing fitting physical group,
reweight the two pools to their smaller total, preserving exact frequencies
within each pool. Empty groups contribute zero to both. Thus fit group, role,
distance, target scaffold and effective donor mass match. No learned hyperparameter.

For each anchor and law, add eight observations from the same empirical
off-fold context-target distribution in the stratum. That distribution gives
one pseudocount to a single unseen-word category. Both unfamiliar targets
occupy the same category and the case is immobile. The denominator is empirical
stratum mass plus one. With no common donor mass the two anchored distributions
reduce to the same background. Multiply the two anchor-specific predictive
masses for each possible orientation and divide by their sum. Compute exact
rational odds. Same-page target inventory is fixed, so unconditioned word
frequency or additional anchor data do not improve the BASE assignment odds.

## Gate and interpretation

Before evaluating any effect, both views require complete observed mapping,
at least 60 selected assessable cases with a nonuniform law in at least 15
physical groups, and at least 40 cases in 12 groups where EXACT and TRANSFER
differ. Calculate these with target words lexically ordered, independent of
observed orientation. Preserve both views' identities and coverage on a refusal,
without retaining assignment odds or aggregating effects. Never widen a gate
after manuscript input.

Primary predictive contrast is TRANSFER over BASE. Use all assessable selected
cases, including zero-difference ones, and equal-group paired mean bits per
case. Central 95% intervals use 2000 fixed-score paired group draws, seeds
1578000/1678000. Transfer requires a mean above .01 and lower endpoint above
zero against BASE and a lower endpoint above −.01 against EXACT in both views.
Preference for EXACT requires the same positive rule against BASE and a mean
above .01 with positive lower endpoint over TRANSFER in both views. Report all
three contrasts irrespective of verdict. Otherwise unresolved. The hypotheses
allow nonsemantic causes, including persistent topical or graphic conventions.
The witnesses are related and heavily reused TRAIN. Equal-score bounds omit
refitting and design selection. No claim of complete mechanism or physical truth.

## Qualification and limits

Owned normalization, known-answer shared and specific contexts, no common
group, and direct orthographic signal exclusion passed. The full pipeline
checks a refused and an admitted invented selection and both output finalizers.
Audit independently groups sites by sorted identity instead of hash buckets,
reconstructs weighted donor mass per occurrence, uses the audit grouped-count
encoder and resamples separately. The selector policy and exclusion primitives
are shared. Require exact nonfloat agreement and 1e-10 absolute float tolerance.

Local CPU expected under two minutes per phase. Hard 180 seconds and 512 MiB.
Up to 8 MiB retained result per phase plus 4 MiB progress, with exclusive start
and source journals and per-witness support checkpoints. Both phases under the
same commit. Preserve failures. No native retry or change to tolerance or
support. One verification-only serialization correction may inspect retained
complete outputs, without new payload. Close all passes after this study.
