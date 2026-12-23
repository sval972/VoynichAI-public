_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E904 — Decisions when the correct plant label is missing

20 October 2026. CLOSED. P0 PASS_SCOPED_PROVENANCE;
P1 UNCHANGED_RULE_ACCEPTS_MISSING_TRUTH_IN_CONTROL; registered prediction True.
Prediction true would establish a finite rejection failure, not recognition success.

## Plain-language explanation

**Question.** Does the previous acceptance rule know when the right plant name
is not among its choices?

**Approach.** We reused the existing scores for four printed illustrations.
We removed one name from the four-name menu at a time, without changing any
remaining score or the original acceptance rule. The program then had to decide
among three names. Sometimes the picture's source-assigned name was still
present; sometimes it had deliberately been removed. Two independently written
programs checked every case. No model was rerun and no manuscript was examined.

**Finding.** The unchanged rule accepts at least one wrong source assignment when the true source label is absent. Its earlier supplied-label success therefore does not qualify unknown-class rejection. The exact counts are below. Each original model role
contains24known-menu and8missing-truth conditions, repeatedly using the SAME
four images. They are not32independent plants. The primary prediction required
at least one missing-truth acceptance in each original role; result
True.

**Why it matters.** A real manuscript plant might be absent from a proposed
list. Choosing the closest offered name, even with a unique lead over the
others, does not establish that any offered name is correct. This control tests
that specific reader limitation before guesses can become proposed word meanings.

**Limitations.** These are already exposed same-book illustrations with historical
source assignments, not independently certified modern species or new test
images. Copying, source cues and model-pretraining overlap remain unknown.
Menu omission is a controlled missing-answer condition, not an unseen physical
plant. The scalar-gap calculations describe these observations only. They are
not calibrated confidence, a posterior probability, native botany or translation.

**Next step.** Preserve the original supplied-label success and this separate
intervention result. Do not tune the threshold, choose another confidence metric
or add labels to repair this closed case. Any future rejection procedure needs
a separately frozen protocol with genuinely separate development/evaluation
source roles, correct and absent-label controls, abstention, and independent
source/label grounding. No native image or juniper crib is admitted here.

## Counts under the unchanged F64 rule

Acceptance is a unique winner AND top1-minus-second>1e-7. UNKNOWN means the
source-assigned truth is absent from that particular menu, not a new holdout.
Old model-role indices remain separate. No pooled biological sample size.

| Original model role | Known correct /24 | Known wrong /24 | Known rejected /24 | Unknown accepted /8 | Unknown rejected /8 |
|---|---:|---:|---:|---:|---:|
| 0 | 24 | 0 | 0 | 8 | 0 |
| 1 | 24 | 0 | 0 | 8 | 0 |

Every accepted UNKNOWN assignment is necessarily wrong relative to the supplied
source identity. The original full four-label baseline is rederived as correct
and accepted for all8primary rows in each role before column withdrawal.
RAW/MASKED remain two conditions on each original image, not extra sources.

## Secondary finite scalar-only separability

These fields ask whether strict accept(confidence>threshold), by that scalar
alone, can retain ALL24KNOWN observations and reject ALL8UNKNOWN observations
in each role. Condition exactly maxUNKNOWN<minKNOWN; equality fails. This does
not establish impossibility for arbitrary joint/other rejection mechanisms.
No threshold value was fitted, adopted or evaluated on new images.

| Original role | Scalar | minKNOWN | maxUNKNOWN | Difference | Such scalar cutoff exists |
|---|---|---:|---:|---:|---|
| 0 | max_cosine | 0.19799583610212831 | 0.12552697904629434 | 0.072468857055833974 | True |
| 0 | margin | 0.072468857055833974 | 0.14899486185810562 | -0.076526004802271647 | False |
| 1 | max_cosine | 0.19799583610212831 | 0.12552697904629434 | 0.072468857055833974 | True |
| 1 | margin | 0.072468857055833974 | 0.14899486185810562 | -0.076526004802271647 | False |

All tied extreme case IDs remain in the exact derivative records. Positive
separation, if present, is development-only compatibility; negative separation
is a finite limitation of that scalar-only rule, not universal impossibility.
F64 here means arithmetic on stored control scores originally derived from
F32model outputs. It is not new float64 model inference.

## Scientific correctness, source fidelity and scope

The pre-source qualification passes 24owned rank/boundary/
permutation/refusal cases, 81exhaustive
four-observation grids for each of two confidence fields, three malformed-source
controller success/failure/timeout cases. Source-free fixtures use synthetic
scores only. Tied missing-truth controls are correctly rejected, proving the
pipeline does not mechanically assume the primary prediction must pass.

A pure final auditor rejects 16owned
countercorruptions and accepts valid positive and negative controls. In the
actual final it reconstructs all64case identities, source columns, remaining
F64value hex identities, ranking/acceptance/truth membership/counts and both
confidence extrema/gaps. The independent reference additionally enumerates
finite observed thresholds to check the separability condition. It imports no
external peer review or independent botanical expertise.

Qualified code, exact source/configuration hashes, completed release guard and
isolated/no-site/no-bytecode with empty project-local source cache prefixes.
No Torch/NumPy/Pillow/OpenCLIP import or new model inference. Source hashes
match before/after; no old score, label, prompt, image or result was rewritten.
Only first8PRIMARY F64 rows of each old model role enter the intervention;
F32/secondary/text/blank tables are not alternative primary results. Full case
outputs are retained; one original bounded counts/gaps summary read COMPLETE.
No raw score matrix/per-case score table manually displayed, no rerender.

## Preservation and research limits

E893 original NOT_READY, E895 original supplied-label PASS and E900 exact
feature replay remain unchanged. E901 technical NOT_READY and all16original
P0partials/old missing stages remain; E902 unavailable/E903empty query closed.
Marginalia proposal stays declined under existing roles/exclusions. No network,
download, weight, source image, native/corpus/transcription body, feature design,
training/calibration or holdout evaluation. All artifacts/cache/TEMP remain
project-local, scope resource snapshot includes index archives/reserve, no
new environment. No source/historical/biological certainty from score agreement.
Preserve raw/checksums/separate witnesses/uncertainty/frozen protocols/results/
split-exposure/holdout/LFS/commitmap rules. No push/publication/contact/cloud/
reset redemption. No language/key/cipher family/meaning/translation established.
Continue authorized goal toward about1%remaining with finish/checkpoint reserve.

Protocol experiments/E904_WITHDRAWN_CLASS_REJECTION_PROTOCOL.md.
Final results/E904/v1/independent_audit.json.
Exposure data/metadata/E904_exposure_log.json.
