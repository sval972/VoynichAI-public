# E726 — Most changed-form misses are choice failures, with distinct support limits

16 October 2026. Retrospective diagnosis of frozen E725failures; no new forecast.

## Plain-language explanation

**Question.** Did the rewrite forecaster fail because it had never seen the
needed alternatives, or because it chose the wrong option?

**Approach.** Keep every fitted model and prediction unchanged. Use the known
answers afterward to check which correct outputs were structurally allowed,
which were present in the model's learned alternatives, and which were chosen.

**Finding.** For the context model's32changed targets,20correct forms were
available but not selected. Five lacked selected emission support, six could
not fit the protected-core rule, and one short input was forced to stay unchanged.
Missing training alternatives therefore do not explain every error.

**Why it matters.** Merely allowing a possible answer is different from
knowing when to choose it. Adding more training data is not automatically the
answer to a wrong decision rule, and structural permission is not a translation.

**Limits.** This analysis uses the known target to inspect alternatives after
the event. It does not improve the model's score. The original forecasts remain
324/356for identity/global and320/356for context, with no correct changed form.
All supplied-word, source-group, QA and editorial-source limitations remain.

**Next step.** Close this diagnostic and preserve the failed forecaster.
Investigate an independently specified word-junction rule system and its source
semantics before considering a genuinely different predictive control. Do not
retune the context threshold, output length or source sample after these errors.

## Complete frozen scope and mutually exclusive error buckets

The [protocol](../experiments/E726_FROZEN_FORECAST_ATTRIBUTION_PROTOCOL.md)
was registered after E725and before new support counts. All356targets×3models
and six fits are retained. No source, fitting count, prediction or failed gate
changes. “Available” means at least one permitted prefix/suffix emission pair
would produce the known target around the unchanged core, not that the model
selected it or knew which was correct.

| Model | Correct frozen | ID policy miss | Short policy miss | No core decomposition | Missing selected emissions | Available but not chosen |
|---|---:|---:|---:|---:|---:|---:|
| ID | 324 | 32 | 0 | 0 | 0 | 0 |
| END_GLOBAL | 324 | 0 | 1 | 6 | 3 | 22 |
| END_CONTEXT | 320 | 0 | 1 | 6 | 5 | 24 |

Every row sums to356. Of END_CONTEXT's24available-but-unchosen cases,20are
changed targets and four are unchanged forms spoiled by a wrong rewrite.
The original five wrong rewrites and four identity losses remain unchanged.
The32changed errors partition20+5+6+1; a single missing-emission explanation
is therefore contradicted for this finite model/source control.

Global emission support contains346known target forms; the operational
context-selected supports contain344. These are REFERENCE-AWARE ORACLE
support ceilings, not achieved accuracy or estimates of future decoding
performance. Two changed targets lose support when an active context cell
narrows the global alternatives. Thirteen total targets have their desired
emissions in raw context cells below the frozen support threshold, including
one changed target; no lower-threshold counterfactual forecast was run.

All actual target decompositions are unambiguous under this exact policy.
That does not imply every fitting source or general word has an unambiguous
analysis. Training disposition histories and the E724minimum-path ambiguities
are separate objects and remain retained. Source words, cuts and quality
metadata are still supplied oracle information, not outputs of decipherment.

The complete summary preserves all
changed/unchanged, seen/unseen and source-group cells. Each diagnostic record
retains exact target-decomposition requirements, global/raw-context/selected
supports and frozen output. Correct cases have priority over diagnostic error
labels; no target was removed to simplify the explanation.

## Verification and decision

Twelve correctness fixtures cover repeated cores, empty emissions, explicit
output-product membership, short/identity policies, cutoff/backoff, narrowing,
bucket priority and immutability. The [independent audit](../results/E726/v1/independent_audit.json)
does not import the new diagnostic module. It constructs explicit prefix×suffix
output products from the original fits, verifies every reference membership,
all1,068records and diagnostic strata, and conserves all target denominators.
All original E725bindings are rechecked, so the diagnosis cannot quietly
substitute a revised model or prediction file.

The next mechanism control should have a source-backed account of which
change is licensed in which context. The present learned majority forecaster
is not promoted merely because an oracle could select more correct candidates.
Nor does failure reject Sanskrit, contextual writing or all phonological
transformations. No native language or encoding is established.

Both guards closed without physical disk events. No fitting, new forecast,
source acquisition, native/protected text, image, language/key score, prior
change, GPU/Azure, installation, reset, external contact or publication occurred.
This diagnostic scope and the earlier forecast/locality grids are CLOSED.
