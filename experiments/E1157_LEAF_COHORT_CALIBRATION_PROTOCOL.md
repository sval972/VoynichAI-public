# E1157 — Leaf-specific shape information versus a shared cohort calibration

31 October 2026, cycle12block5. Registered before new class-log aggregation or
cohort scores. Output-only TRAIN study; no source retrieval or page reading.

## Plain-language question and bounded candidate decision

Does the positive GROUP-versus-IID word-shape score require different profile
choices for different leaves, or could one globally preferable profile explain
it within an evaluation batch? A shared class can beat redraws even on data
from one common prototype. The old positive statistic alone does not settle
that interpretation.

Candidates (three): SELECT this calibration control; park STA measurement
transfer until this ambiguity is checked; rank a first-glyph-preserving local
edit mechanism as a later primary candidate needing its own completed-work
check. Do not enlarge E1154's closed search or start a source-acquisition chain.

Use the SAME frozen length component laws and class priors. GROUP draws class
per original physical group. COHORT draws class ONCE for all groups in a heldout
fold. They match each ENTIRE LEAF marginal, not just individual lines. GROUP
wins on heterogeneous cohorts; COHORT can win when one prototype suffices.
No parameter, class label, reset rate, concentration or source unit is tuned.

Prior work: E1142 full-spelling GROUP/IID and E1147 page/leaf coherence are
closed. E1155/E1156 length-only GROUP/IID are positive but do not include this
global-calibration control. This new rival diagnoses the interpretation of the
new length signal, rather than tuning the old within-leaf reset/lifetime grid.
All old statistics/reports and scope closures remain unchanged. If the control
suffices, limit earlier inferences in a new report, never alter their numbers.
No writer/topic/language/meaning, physical-unit or breakthrough claim follows.

## Fixed conditional cohort experiment and leakage boundary

For each witness and original fold f, all evaluated groups share frozen models
fitted ONLY on the OTHER folds. COHORT may share class only INSIDE that heldout
cohort. Do NOT pool all five folds under one class: their models were fitted on
each other's queries, and such cross-query calibration would invalidate the
claimed exclusion. Original target class labels remain unobserved.

For each leaf g use old E1155 class shape sums a_g/b_g and common charged
Gamma WORD count log mass c_g. Whole firstwords and all glyph spellings were
already marginalized by audited E1155 r0/ORIGINAL P(totalK). No new DP/refit.

GROUP_f = product_g exp(c_g) * [pi_f exp(a_g)+(1-pi_f) exp(b_g)].
COHORT_f = product_g exp(c_g) * [pi_f exp(sum_g a_g)+(1-pi_f) exp(sum_g b_g)].

Both are normalized CONDITIONAL predictive densities for that heldout cohort,
same entire-leaf marginals/count-vector law. Sum their log-score contrasts over
five folds as a cross-validation score. This is NOT a Bayes factor/posterior for
one jointly fitted entire manuscript; fits overlap across folds. Same-model
leaf marginal identity and singleton/equal-component cohort identities checked.

## Inputs, source identity and exposure

Only named E1155 TRAIN prediction/group files with parent manifest SHA
10359440982b80f0f62c981bcbffd790bd90957dded9c404a63083645625ced0;
E1150 frozen kernel/prior packets, E1155 fold-isolation metadata and split.
Read source class probabilities/identity/word counts; decoded old length
vectors/other fields unused. No raw corpus, original teacher/metadata frames,
glyph strings, images, STA, E1134frames, E1117partial, VAL/FINAL/providerTEST or
protected-output reanalysis. No retrieval/page-read history experiment is being
registered: these are already-audited statistical outputs, with per-file SHA
verification and manual E1155/E1156/E1142/E1147 provenance review. No first-use
or independent-source claim. Adaptive follow-up; original exposures retained.

Keep ALL2257lines/88groups in their original folds/views, no target group/word
selection. Readiness >=3groups in EACH of5folds and>=100lines EACH view before
new cohort effects; otherwise UNASSESSABLE/no lower gate/single-view rescue.
Query group absent from original fit_groups for its fold; validate every source
identity, role, class density, source index/word total and old GROUP density.
New minimal records store scalar class sums/identities, not word shapes/text.
One producer and auditor query-file read per phase; preserve original sources.

## Primary, uncertainty, outcomes

Point T = sum_f log2(GROUP_f/COHORT_f) divided by TOTAL observed noninitial words
over all original groups. Pooled weighting follows the joint cohort density,
not E1155's equal-group mean. Do not compare magnitudes as causal components.
Meaningful margin .01bits/word.2000paired cluster resamples per view: sample
physical groups with replacement WITHIN each original fold, retaining each
fold's group count/models/priors. Recompute the complete cohort statistic and
word denominator for each draw. PCG64seeds1157000/1157001, linear2.5/97.5percentiles.
Duplicated clusters are bootstrap instances, not fresh independent manuscripts.
Ranges condition on fixed fits/fold structure; not independent-fold inference.

Both T>.01 and lower>0 => LEAF_SPECIFIC_SHAPE_INFORMATION_BEYOND_COHORT.
Both T<.01 and upper<.01 => COHORT_CALIBRATION_SUFFICIENT_AT_MARGIN.
Otherwise UNRESOLVED_LEAF_VS_COHORT_SHAPE. Sufficiency is relative to this
comparison/margin, not acceptance of a true common historical process. Retain
all point/negative-fold outcomes and4000draws. No fold/cohort order, weights,
priors, units, support gates or margin rescue. No new VAL projection or fitting.

## Verification, compute, closure

Source-free exact binary-observation enumeration checks joint normalization and
whole-leaf marginal equality, homogeneous/heterogeneous contrasting cases,
singleton/equal-component identities, per-fold isolation, common-count mass
invariance, stratified resampling with repeated clusters, frozen decisions and
source-path/role guards. Independent native auditor sums class logs separately,
uses alternate log-mixture arithmetic, verifies all original GROUP marginals,
all10cohort scores and4000stratified resamples. Existing E1155 source/shape audits
reused, not rerun or claimed independent physical evidence.

Invented50leaf/fivefold2000draw arithmetic timing only; source-free forecast<240s
each phase before native. Expected<1minute each, local CPU; hard300s/32MiB,
checkpoint per view. No cloud/new installation. Failure preserves original
partial, no rerun/optimization/cap/source rescue. Close exact comparator/
cohort/fold/statistic/margin grid; report/exposure/state/session/seal/commit.
Cycle12block6 strategy review follows, then continue the next justified cycle.
