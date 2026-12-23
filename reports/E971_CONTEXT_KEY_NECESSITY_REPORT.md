_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E971 — Known namespace context permits complete literal-key reuse

21October2026. P0PASS_SCOPED_PROVENANCE;
P1COMPLETE_KEY_REUSE_COUNTEREXAMPLE/predictionTrue.271closed/21originalpartials.

## Plain-language explanation

**Question.** Must two sections use different keys to avoid ambiguous lookup,
even when the section is independently known?

**Approach.** Construct two fictional namespaces containing the same two keys,
with four distinct invented entities and eight events. Compare lookup with true
context, no context, disjoint keys, and wrong context. Two independent programs
use dictionary indexing versus exhaustive relation scans.

**Findings.** True context plus fully reused keys gives8/8unique correct answers.
Without context each event has two candidates. Disjoint keys also give8/8correct
answers without context. Wrong context gives8/8unique WRONGanswers. Thus shared
keys can work perfectly, and uniqueness alone does not establish correctness.

**Limitations.** All labels, identities and contexts are invented known truth.
We have not identified native namespaces, measured vocabulary overlap, tested
human search efficiency or established independent context in the manuscript.
This counterexample refutes only a proposed logical necessity under stated
assumptions. It neither validates nor refutes reference systems or decipherment.

**Next step.** Stop this fixed source-free countermodel; no larger arbitrary grid.
Review completed TRAIN-only section-overlap evidence and its role/exposure logs
before considering any new manuscript measurement. No source reread, closedtail,
native feature design, public-example admission or automatic article method run.

## Frozen problem and exact results

Owned data/metadata/E971_problem.json: namespacesA/B, local keysk0/k1 in BOTH,
entityIDs0..3 assigned in Cartesian order, two repeats per entity. These are
DEVELOPMENT fiction, not translations or sampled manuscript strings. Event order
is namespace declaration, key declaration, repetition. All actual counts fixed
before code; no seed, fitted parameter, corpus selection or empirical threshold.

|Condition|Unique events|Correct events|Unique wrong|Distinct address collisions|
|---|---:|---:|---:|---:|
|Shared keys, true context|8|8|0|0|
|Shared keys, context erased|0|0|0|2|
|Disjoint keys, context erased|8|8|0|0|
|Shared keys, cyclically wrong context|8|0|8|0|

Shared cross-namespace vocabulary intersection/union2/2 (Jaccard1); disjoint0/4
(Jaccard0). Context-erased candidate count exactly2for each of8events. Collision
counts pairs of distinct entityIDs sharing an address, not repeated occurrences
of the same entity. Correctness uses known constructed IDs, not decoder confidence.
Both full projections agree, including every candidate set and event order.

## General argument and limits of the implication

Let namespaces n range0..N-1 and local keys k range0..M-1, for finite N>=2,M>=1.
Assign entityID=n*M+k, and address it with ordered pair(n,k). Equality of two
addresses entails equality of both coordinates and hence of IDs. All namespaces
may use the SAME Mlocal keys while the complete addresses remain injective.
Erase n: for each k, the Ndistinct IDs n*M+k become compatible. This proves that
disjoint literal vocabularies are not logically necessary GIVEN true context.
Disjoint keys are another sufficient design, not a universal requirement.

This is an explicit mathematical construction; the finite run alone is not a
universal proof. It assumes correct context is supplied. E970's visible window
assigns context-switch roles to illustrations while arguing that namespace
partitioning requires vocabulary disjointness. The countermodel isolates that
necessity implication. It does not establish what actual illustrations mean,
whether a human could retrieve reliably, how historical scribes worked, or
whether source assertions about native section overlap are accurate. E970's
quarantine, unsupported complete method, closed9736scalar tail and broader H002/
H004 uncertainty remain. No structural model supplies a translation here.

## Scientific correctness and process evidence

36owned correctness/schema cases pass: exact8/0/8/0control counts; general integer
collision formula on bounded owned test dimensions; N1negative premise edge,
one key, unequal dimensions/repeats, reversed row order/noncanonical entityIDs,
missing/extra/type/bool/range/label/duplicate/incomplete/nonfunctional/noninjective
refusals. Qualification variants are software controls, not an expanded actual
experiment or native-fit grid. Four fresh fullouterflows, six real both-position
failed/missing/deadline controls, standalone actualworker, four strictJSON cases,
duplicate-final refusal, four exactouterentries/five failures all passed before
freeze. Independent A/B algorithms share JSON/hash/controller/OS machinery and

Initial registrationv1failed because its template list named a nonexistent
E966_control_worker.py. It created only the owned problem, no preregistration or
index updates. Original guard/log/script remain; registrationv2reused the exact
problem and removed only that absent template BEFORE implementation/evaluation.
No source result or criterion informed that correction. This is a retained
registration preparation failure, not a fabricated successful original guard or
a scientific source pipeline partial.

Qualified immutable problem/config/code/manifest/runtime release committed
before actual evaluation; exact launch terminal awaited. Two actual science
actors and final outer/controller returned0/ended, with config/input-before-
after/hash/PIDparent/rawstdio/terminal/strict-reread checks. No source request,
article/body/tail/native image/transcription/feature/statistic/calibration or
split-role change. All new statistics are owned-problem counts only. E967/E968
original partials/absences preserved; E970publicuncertainty not erased. All raw/
checksums/uncertainty/witnesses/frozennegative/closedbudgets/exposure-splits/
native47TRAIN28VAL26FINAL/exclusions/closedholdouts/21originalpartials/LFS/map
unchanged. All artifacts projectlocal/localCPU; no push/publish/contact/cloud/
provision/reset. GoalACTIVEtoabout1%remaining/latest8%, finish reserve. No
language/key/sound/meaning/decipherment established.
