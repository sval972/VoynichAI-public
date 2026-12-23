# E2108 — Continuation and which sign follows at exact word ends

## Fixed question

E2105 finds that a two-sign history improves interior
spelling given both exact outer pairs. Can the model
improve by using that additional sign when it chooses
to continue, by using it when selecting the next sign,
or by using it for both? The last stop and initial pair
cancel because they have the same value for every
candidate in the same cell. Continuation before the
supplied final pair can still depend on varying contexts.
This refines E2088's whole-word shared width experiment,
which found gains from both components, on the exact
E2105 matched middle and vocabulary partition. The
question and contrasts were selected from strict evidence
before the E2107 reused files were opened. No E2107
scores are consulted for any choice in this definition.

## Frozen models and outcome

Use literal E2089 conditional tables as in E2105.
For context (a,b), let S_H(a,b) be the chance of
ending under history H, and T_C(a,b,j) the joint
chance of continuing and emitting j under history C.
Use T_{H,C}(a,b,j) = (1-S_H)*T_C(a,b,j)/(1-S_C).
The ending term is S_H. H and C independently take
values 1 and 2. This construction preserves both
nominated factors and yields normalized positive
rows. BASE and BOTH use the literal original
1/1 and 2/2 arrays exactly. SURVIVAL has 2/1,
CHOICE has 1/2. Fit no additional parameter.

All four predict the actual full middle given exact
literal width >=5, first/last two signs, noninitial
role and exact fit-stock membership. Use the same
finite familiar sum, complementary unfamiliar sum,
singleton accounting and first free sign versus
remainder from E2105. Report those three score
components in each panel. Give each physical
group equal weight. Use 2,000 paired physical-group
resamples, every group deletion and the 10^-9 guard
with a .02-bit practical margin. For the complete
middle co-primaries are ADD_CHOICE = BOTH−SURVIVAL
and ADD_CONTINUATION = BOTH−CHOICE. Support requires
300 words and 20 groups in each view. All other
panels keep 150 words and 15 groups. Companion
contrasts are CHOICE−BASE, SURVIVAL−BASE, BOTH−BASE.
Seeds are 2108000 plus 1000 per view, 100 per panel
in E2105 order, 10 per component and the contrast
index in the above co-primary and companion order.

Positive additions in both views for both factors
favor BOTH_CONTRIBUTE. A positive addition in both
views for one factor accompanied by equivalence of
the other in both supports only that addition on
this roster. Joint equivalence supports practical
parity. Insufficient primary support is UNASSESSABLE.
Any other pattern is OPEN_OR_MIXED, with negative
directions reported. No companion rescues a primary.
This is an intervention on fitted scoring laws.

## Source scope and verification

Use the exact E008 strict derived converted archive,
E005 frozen development groups, 4 fitting folds and
1 held, all five rotations separately for each view.
One producer and one auditor pass in this new study.
The literal SHA lookup is unknown in bounded index
coverage. Exact identity, eligibility and scoped shared
TRAIN use were verified against E008, E2088 and E2105.
Older passes are closed. No external, raw, image or
protected source. Do not use other experiments' body
outputs to fit.

Qualify factor-row swaps with independent hazard and
choice arithmetic, exact endpoint arrays, finite
exhaustive known and unfamiliar support, whole/first/rest
normalization and full invented source runs. Record
current output verification and prior population support.
A 240-second and 768-MiB cap per phase, 1 MiB progress,
8 MiB encoded result. Checkpoint by group. Preserve
original native failure artifacts and retire any
unopened pass on a failure.
