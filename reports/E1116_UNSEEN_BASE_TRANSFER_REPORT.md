# E1116 — Positive unseen-base point gains, robust transfer criterion unmet

26October2026. **CRITERION_NOT_MET**; independent source/count/density audit PASS.
No new model fit or probability generation; original E1112 result unchanged.

## Plain-language explanation

**Question.** Does the fixed q/y predictor help on words whose exact spelling
remainder did not appear in its fitting data, or is its benefit confined to
familiar forms?

**Approach.** Classify every saved E1112 prediction using only that fold's fitting
word and remainder vocabularies. Keep four exhaustive classes and all negative
cases. Compare the unchanged compact q/y adjustment with its unchanged word prior.
Check that the class contributions add back to the original complete result.

**Finding.** Unfamiliar remainders have positive average gains in every view,
about .012bits in ZL and .019bits in IT. But every registered whole-group range
crosses zero, so robust transfer is not established. Familiar words have clearer
positive evidence. The results do not establish a difference between those classes
or prove the unfamiliar class has no effect.

**Why it matters.** The predictor's aggregate success does not automatically
establish reliable generalization to new spelling families. This is a specific
remaining uncertainty, rather than another reason to tune the old productive
word model. The old model's failed primary comparison remains failed.

**Limitations.** The gain changes only the initial-q event; the spelling-remainder
density cancels. This is not successful prediction of a new word's body or meaning.
Novelty is relative to fitting targets, with familiar units/substrings and possibly
a familiar predecessor. These are reused TRAIN folds, not fresh confirmation.

**Next step.** Assess a frozen evaluation of this same diagnostic on previously
used VAL groups, with conservative full-TRAIN vocabularies and explicit exposure
limits. Such a new protected aggregate needs its own complete protocol and exact
authorization; E1111's consumed scope does not authorize it. No protected output
has been inspected for this decision.

## Fixed partition and complete primary results

[Protocol](../experiments/E1116_UNSEEN_BASE_TRANSFER_PROTOCOL.md). Union fitting
vocabularies across all roles, so a word/base seen in any fitting role is familiar.
KNOWN_SURFACE takes priority. Otherwise q-alone/qq-leading is NEW_UNSUPPORTED,
supported absent words with a fitting canonical base are NEW_SURFACE_KNOWN_BASE,
and other supported words are NEW_BASE. No fitting vocabulary updates during
evaluation. Exact q-stripping exceptions and EVA/STA conventions unchanged.

Readiness passes:1212NEW_BASEtargets/43groups ZL,2379/45IT. Primary NEW_BASEgain
must be>.01bits/target with lower bootstrap bound>0 in all4views. All point
gains clear .01, but every lower bound is negative; no criterion substitution.

| View | NEW_BASE equal-group gain | TRAIN range | Pooled gain | KNOWN_SURFACE equal-group gain |
| --- | ---: | --- | ---: | ---: |
| ZL EVA | 0.011599 | [-0.018283, 0.042712] | 0.011248 | 0.037567 |
| ZL STA | 0.011600 | [-0.018281, 0.042711] | 0.011250 | 0.037568 |
| IT EVA | 0.019277 | [-0.001839, 0.042796] | 0.011708 | 0.032877 |
| IT STA | 0.019395 | [-0.001799, 0.042909] | 0.011778 | 0.032869 |

These resampling ranges are adaptive TRAIN summaries. Related views are not
independent replications, and near-zero lower bounds are not rounded into passes.

## Other classes and full-score conservation

Class counts per view: ZL3700KNOWN_SURFACE/0NEW_UNSUPPORTED/88NEW_SURFACE_KNOWN_BASE/
1212NEW_BASE; IT10119/0/178/2379. Empty unsupported classes are retained with
zero contribution and undefined conditional gain, never a favorable zero score.
All per-fold vocabulary counts, unique word/base counts, q/y cells, absent
groups, group scores and class contributions remain in the full summary.

NEW_SURFACE_KNOWN_BASE equal-group gains are-.056794/-.056803/.134594/.134699,
all with ranges crossing zero. These smaller classes are descriptive and cannot
replace the frozen primary. KNOWN_SURFACE ranges are positive, but differing
precision does not prove that known and unknown effects differ significantly.

Full RAW_QYoverRAW equal-group gains are .024988/.024988/.031404/.031422;
pooled gains .066392/.066392/.059938/.059954. Each class's signed contribution
uses the original all-target denominator within each physical group, then all
groups equally. Both group- and token-weighted contributions sum back exactly
within1e-12 to the original E1112 RAW-minus-RAW_QY losses. No favorable subset
rescues the failed E1112 LOCAL_QoverRAW_QY comparison or claims decipherment.

## Independent checks, resources and closure

Six scientific fixtures pass: complete class partition/known-unsupported priority,
q/qq/empty handling, union across roles, no held vocabulary mutation, unit
representation separation, support/group and conservation/bootstrap weighting.
Independent audit rebuilds fitting vocabularies directly from E030 TRAIN for
all20fold/view snapshots. It checks35352source identities/classifications,
35352exact RAWdensities and35352exact RAW_QYbinary factors using the qualified
independent word oracle; all24000bootstrap draws and score conservation agree.
No production classifier/summary imports. Shared sources/equations remain.

Production completion/runtime receipt retained; independent audit15.64seconds,
CPU only, within600seconds/32MiB. No protected text, new source/image, fit,
generation, network, installation, cloud, contact, publication or reset. Exact
novelty diagnostic CLOSED; no class/threshold/fold rescue. No intermediate-
breakthrough standard met and no lexical, linguistic or historical family rejected.
