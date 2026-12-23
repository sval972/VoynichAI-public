_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1158 — Leaf-specific shapes versus a shared calibration rank

31 October 2026. Cycle13block1 packet/qualification, block2 native execution.
Freeze and commit the complete packet before protected checksum or body I/O.

## Plain-language decision packet

Does keeping separate profile preferences for leaves predict word shapes better
than one common calibration preference? E1155/E1156 GROUP-versus-line-redraw gains
are real, but E1157's stronger TRAIN control found no useful leaf-specific gain
beyond a cohort-wide preference. Choose its precisely matched VAL counterpart.
Two alternatives rank lower: STA length transfer cannot resolve this calibration
ambiguity; a new recurrence-production mechanism needs its own completed-work
check and should follow this short interpretation decision. No search for a
larger alphabet, different prior, threshold or reset scope is proposed.

Positive evidence would support a bounded leaf-specific shape constraint beyond
this control; sufficiency would narrow the earlier interpretation. Unresolved
or unassessable outcomes remain such. Neither can establish language, meaning,
physical word units, a true universal style, or a certified breakthrough.

## History, boundaries and existing authority

Before registration, known-SHA lookups E1158_ZL_history.json and
E1158_IT_history.json returned UNKNOWN_IN_INDEX_COVERAGE. Manual review of
E1117's original partial, E1135, E1151 and E1156 completed scopes establishes
reuse/exposure/closure. Index misses do not establish novelty or independence.
E128/E1111 and later studies already evaluated these groups. E1117's STA N1
partial is preserved, never repaired. All old budgets remain zero/CLOSED.

Apply the actual standing reply "Authorize this test and matching routine tests
within this boundary" (call_828326b94a45486ca6bc6be23a564925/0). The new application
records APPLIED_EXISTING_STANDING_HUMAN_AUTHORITY, binding original grant, this
protocol, code, model freeze and scope. It is NOT a fresh human reply. No repeat
question is required within the granted boundary.

Only original E1111 derived EVA occurrence ledgers:

- results/E1111/v1/ZL_EVA/occurrences.jsonl.gz SHA
  fda116b2ac67af490709a4e680f21df49155b84402c3c3eff3323a57a5efd284
- results/E1111/v1/IT_EVA/occurrences.jsonl.gz SHA
  2ebc5680faae9a0834111eb98b223b2bca95f065ac75fd9d0a0f449163963a8b

Exactly17groups f107,f112,f113,f114,f13,f17,f19,f21,f30,f44,f49,f51,f52,f79,
One producer and one auditor pass per file: four NEW passes per study. Exclusive
markers precede single compressed reads/SHA from those bytes/one decompression.
Inherited caps16MiBcompressed/64MiBdecompressed/1MiBrecord; no third checksum.
Guard checks frozen application before any protected I/O or native directory.
Both actual entries must refuse a missing application despite the standing file.

No raw transcription, image, STA, otherVAL, FINAL, providerTEST, original teacher,
old protected output body or E1117 partial access. Do not read E1156 predictions
as new inputs. New independent passes on the two original ledgers only.
Old parser admits identities before full JSON. Full decoding includes unused
y/role and transient base+q spellings, immediately erased to lengths before
scoring/storage. Retain q-only words; actual glyphs/entire firstword absent from
score. Unknown/schema/index/K>64 failure is unassessable, not dropped or repaired.
Readiness BOTH views>=100lines,>=10multiline and all17nonempty before effects.
New observations remain VAL, reused not pristine; no feature fitting from them.

## Exact rivals and matched distributions

Reuse frozen five TRAIN fits, priors pi_j, shared Gamma count law mu_j and
audited firstword-integrated forward/backward word-shape DP. No new fit/label.
For leaf g and fit j define a_gj = charged Gamma_j(K_vector_g) + sum line
log phi_jA(lengths|totalK); define b_gj similarly. Every spelling and the whole
firstword are summed out using UNNORMALIZED r0 and ORIGINAL P(totalK).

GROUP: each leaf independently draws J uniformly among five fits and then class
A with pi_J. Its whole-cohort density is product_g mean_j[pi_j exp(a_gj) +
(1-pi_j)exp(b_gj)]. Count mass stays INSIDE J.

COHORT_U: draw U~Uniform[0,1] ONCE across the cohort; J is still independent
uniform PER LEAF. Class A iff U<pi_J. For fixed U, q_g(U)=mean_j exp(a_gj if
U<pi_j else b_gj). Density integral_0^1 product_g q_g(U)dU is evaluated exactly
on rational intervals between0,all fixed pi_j,1 (at most6positive-width cells).
This is a shared calibration rank, not literally one class if priors differ.

Entire-leaf marginals agree by integrating U first. Summing all shape outcomes
sets each phi to1; q_g(counts|U)=mean_j Gamma_j(counts), independent U. Therefore
the ENTIRE count-vector law agrees, including independent J across leaves.
Sharing J globally would change that law and is expressly excluded. Equal A/B
shape laws imply GROUP=COHORT_U exactly for any priors. Equal pi reduces to one
common class. All fits excluded all VAL; no crossfold TRAIN leakage.

## Frozen endpoint and uncertainty

Primary pooled (log2 GROUP - log2 COHORT_U) / ALL noninitial words across17groups.
Both point>.01 and lower>0 => LEAF_SPECIFIC_SHAPE_INFORMATION_BEYOND_COHORT.
Both point<.01 and upper<.01 => COHORT_CALIBRATION_SUFFICIENT_AT_MARGIN.
Otherwise UNRESOLVED_LEAF_VS_COHORT_SHAPE. Threshold equality does not pass.
Do not substitute the earlier equal-group G/I statistic or select favored leaves.

2000 paired physical-group bootstrap draws per view, PCG64 seeds1158000/1,
17resampled leaves/draw, recompute the nonlinear whole-cohort score and word
denominator; linear2.5/97.5percentiles. Duplicates are bootstrap instances, not
independent manuscripts. Store all indices/draws and original leaf components.
Conditional fixed-model ranges omit fit uncertainty; witnesses are related,
scope repeatedly exposed. No posterior odds for historical mechanisms claimed.

## Checks, cost and closure

Reuse E1155's qualified shape DP/20arrays, same385330known metadata step
forecast and500000hard cap. Expected2–3minutes per phase plus a bounded scalar
bootstrap, hard900seconds/128MiB outputs. Before freezing, source-free17leaf
bootstrap timing must fit added120seconds allowance per phase; no VAL pilot.
Eight new checks cover exact finite normalization, entire-leaf and FULLcount
marginals, global-J counterexample, singleton/equal-profile/equal-prior identities,
homogeneous/heterogeneous predictions, independent oracle and count-inside-J.
Reuse14original DP/projection/authority tests. No generic toy enlargement.

Local CPU only; notify before native. Checkpoint projections and every fold line.
Auditor gets its own single source pass, alternate parser/backward shape DP,
independent Gamma and scalar contraction/quantile. Shared old libraries disclosed.
Any failure preserves the ORIGINAL partial, retires ALL unused new passes and
closes this route without rerun/backfill, source/gate/cap/prior/unit rescue.
Finish/audit/interpret, exposure ledger/report/state/session/seal/local commit;
then continue a genuinely distinct production-mechanism question. Exact shared-U
control/ensemble/prior/projection/margin/statistic grid closes after this study.
