_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2237 — Observed-prefix related-pair calibration

CLOSED / OBSERVED_PREFIX_NEAR_SHORTFALL. Producer/auditor/output reconstruction verified.

## Plain-language account

**Question.** The existing word rules make too few closely related words in
simulation. Is the shortfall already present when forecasting after the real
preceding words, before simulation errors can accumulate?
**Approach.** Before each retained word, sum the existing rules' probabilities
for every one-character alternative to earlier same-length words on that record.
Retain repeated donors and shared alternatives. Compare with the actual word
only afterward, then update the original rules normally. No new parameter or
generated sample is used.
**Findings.** The primary residuals are +8.768182 (POSITIVE) and +6.371647 (POSITIVE) related pairs per1,000original pair opportunities. Both readings retain a local conditional shortfall even with real histories. Accumulated generated-history drift cannot be the sole explanation of this mean discrepancy, though it can still contribute.
**Limits.** This tests conditional expected counts on adaptively reused training
pages, not complete generated text or intended meaning. Typed widths, record/page
layout and omitted manuscript first words remain supplied. Related readings and
fixed fits limit generalization. No certified intermediate breakthrough follows.
**Next.** Review the verified conditional and companion evidence before selecting
the next at-most-three-candidate packet. A new family envelope or transport needs
its own justified frozen purpose; no donor/rate/subgroup/source rescue is automatic.
Continue under the active Goal toward the actual1%allowance stop.

## Frozen predictions and information budget

Protocol experiments/E2237_OBSERVED_PREFIX_NEAR_PROTOCOL.md governs. Primary is
WORD_RESET observed-minus-expected near count divided by each physical group's
original ALLwithin-record word-pair opportunities, then equal-group average,
BOTHviews. Margin.002,guard1e-9,point/all deletions beyondmargin and signed
rangeendpoint beyond0; EQrange/deletions strictlyinside±margin; elseOPEN.
2000PCG64fixed-fit draws,seed2237100+100000viewindex. Support20groups/200records/
50observednear/20samewidthgroups; both pass. This is NOT E1554's stronger robust
innovation-family rule and cannot repair its failed conjunction.

BASE/WORD_RESET/RECORD/PAGE laws, priors, stock, fitting groups, offsets,512address
memory and full-word updates unchanged. Same target width is supplied; target
spelling/edge/class is absent from the expectation. Before scoring, every earlier
same-width donor contributes its full finite26-letter substitution neighborhood.
Overlapping neighborhoods keep multiplicity. A copied word can still be near
another donor; near and exact predicates retain their original separate meanings.
Every observed unordered near pair enters once at its later endpoint.

Contexts reset per record, page rows/memory per page, profile identity on the
original WORD/RECORD/PAGE schedule. Actual full words update all components once
AFTERforecast. Canonical source order is not verified writing chronology. Original
MSword1 remains omitted; retained word1 is normally MSword2. No first-word donor
restoration, query label, target-cell oracle, oldGENbody, newfit or parameter.

## All conditional calibration results

All numbers below are per1,000respective opportunities: all within-record pairs
for NEAR/EXACT, adjacent-record pairs for ADJACENT_EXACT, retained words for
UNFAMILIAR. Equal physical-group means; zero-opportunity groups retain original
forced-zero rates. Ranges are fixed-fit group-resampling sensitivities, omitting
fitting and campaign selection uncertainty. They are not family rejection odds.
Near primary margin2per1,000; exact/adjacent2; unfamiliar20.

|View|Law|Metric|Observed|Predicted|Residual|Group range|Deletion range|Status|
|---|---|---|---:|---:|---:|---|---|---|
|IT_EVA|WORD_RESET|NEAR|17.847283|11.475636|+6.371647|[+3.347075,+10.063938]|[+5.244507,+7.009427]|POSITIVE|
|IT_EVA|WORD_RESET|EXACT|9.842565|8.073667|+1.768898|[-0.011002,+3.696095]|[+1.367398,+2.091889]|OPEN|
|IT_EVA|WORD_RESET|ADJACENT_EXACT|10.380627|7.956462|+2.424166|[+1.067210,+3.897722]|[+2.039957,+2.713528]|POSITIVE|
|IT_EVA|WORD_RESET|UNFAMILIAR|255.195495|285.971636|-30.776140|[-50.057875,-11.515268]|[-34.282774,-27.835157]|NEGATIVE|
|IT_EVA|RECORD|NEAR|17.847283|12.430895|+5.416389|[+2.228686,+9.020504]|[+4.343591,+6.133820]|POSITIVE|
|IT_EVA|RECORD|EXACT|9.842565|9.241969|+0.600596|[-1.284306,+2.496814]|[+0.226170,+0.964744]|OPEN|
|IT_EVA|RECORD|ADJACENT_EXACT|10.380627|8.461189|+1.919438|[+0.527439,+3.326049]|[+1.565841,+2.222754]|OPEN|
|IT_EVA|RECORD|UNFAMILIAR|255.195495|286.828144|-31.632648|[-49.903214,-11.968744]|[-34.948111,-28.605753]|NEGATIVE|
|IT_EVA|PAGE|NEAR|17.847283|12.551567|+5.295716|[+1.987952,+8.771886]|[+4.228970,+6.033722]|POSITIVE|
|IT_EVA|PAGE|EXACT|9.842565|9.374375|+0.468190|[-1.441452,+2.354981]|[+0.091159,+0.829329]|OPEN|
|IT_EVA|PAGE|ADJACENT_EXACT|10.380627|9.196418|+1.184209|[-0.197429,+2.611253]|[+0.831679,+1.499792]|OPEN|
|IT_EVA|PAGE|UNFAMILIAR|255.195495|283.112348|-27.916853|[-45.762394,-9.479366]|[-30.949411,-24.725484]|NEGATIVE|
|IT_EVA|BASE|NEAR|17.847283|11.319525|+6.527758|[+3.226675,+10.224388]|[+5.334159,+7.050566]|POSITIVE|
|IT_EVA|BASE|EXACT|9.842565|8.004768|+1.837797|[-0.164541,+3.932665]|[+1.403435,+2.211347]|OPEN|
|IT_EVA|BASE|ADJACENT_EXACT|10.380627|7.673145|+2.707483|[+1.173412,+4.408197]|[+2.271113,+2.959199]|POSITIVE|
|IT_EVA|BASE|UNFAMILIAR|255.195495|248.495858|+6.699637|[-12.297607,+25.006792]|[+3.346666,+9.392833]|OPEN|
|ZL_EVA|WORD_RESET|NEAR|19.655157|10.886976|+8.768182|[+3.621924,+14.575751]|[+7.205015,+9.487950]|POSITIVE|
|ZL_EVA|WORD_RESET|EXACT|9.275905|6.916098|+2.359807|[-0.177270,+5.078299]|[+1.933443,+2.769909]|OPEN|
|ZL_EVA|WORD_RESET|ADJACENT_EXACT|9.723819|5.713378|+4.010441|[+1.826149,+7.122420]|[+2.895724,+4.229295]|POSITIVE|
|ZL_EVA|WORD_RESET|UNFAMILIAR|331.318956|378.721232|-47.402276|[-82.352317,-12.843003]|[-55.081949,-42.504697]|NEGATIVE|
|ZL_EVA|RECORD|NEAR|19.655157|11.922112|+7.733046|[+2.742731,+13.617633]|[+6.204144,+8.476297]|POSITIVE|
|ZL_EVA|RECORD|EXACT|9.275905|7.917649|+1.358256|[-1.156220,+3.967181]|[+0.907841,+1.766175]|OPEN|
|ZL_EVA|RECORD|ADJACENT_EXACT|9.723819|6.106217|+3.617602|[+1.427205,+6.408454]|[+2.516368,+3.829814]|POSITIVE|
|ZL_EVA|RECORD|UNFAMILIAR|331.318956|380.337345|-49.018389|[-79.337296,-16.859149]|[-56.120504,-43.460093]|NEGATIVE|
|ZL_EVA|PAGE|NEAR|19.655157|12.001454|+7.653704|[+2.633246,+13.857242]|[+6.097056,+8.346870]|POSITIVE|
|ZL_EVA|PAGE|EXACT|9.275905|7.962528|+1.313377|[-1.199561,+3.924598]|[+0.861893,+1.732812]|OPEN|
|ZL_EVA|PAGE|ADJACENT_EXACT|9.723819|6.835265|+2.888554|[+0.713223,+5.807207]|[+1.804567,+3.090993]|OPEN|
|ZL_EVA|PAGE|UNFAMILIAR|331.318956|375.184007|-43.865050|[-71.983727,-13.413642]|[-50.831733,-38.089171]|NEGATIVE|
|ZL_EVA|BASE|NEAR|19.655157|10.999782|+8.655375|[+3.758464,+14.481175]|[+7.062303,+9.336982]|POSITIVE|
|ZL_EVA|BASE|EXACT|9.275905|7.174039|+2.101866|[-0.476512,+4.711641]|[+1.664439,+2.600814]|OPEN|
|ZL_EVA|BASE|ADJACENT_EXACT|9.723819|5.930487|+3.793332|[+1.467714,+6.921241]|[+2.625465,+4.019862]|POSITIVE|
|ZL_EVA|BASE|UNFAMILIAR|331.318956|327.591811|+3.727145|[-30.201920,+37.622542]|[-3.668112,+8.272975]|OPEN|

No row is a simulation envelope or joint-generation pass. Earlier E2235/E2228
generation failures, E2230width/familiarity residual, E2231inventory/association
uncertainty, E2226exactreturn result and E2236mixed unfamiliar-interior primary
remain under their original definitions. No global novelty/pristine claim.

## Verification, resources and source closure

Freeze759fb96af09b3174ecfd6e56edaecd4a0356ad0f,17885bindings4outputhashes verified. Independent reconstruction
rebuilds10Counterprior fits, all17676word expectations/scores,2257records,
allobserved predicates/denominators, inference and verdict. Checker enumerates
each donor occurrence separately; auditor type sums differ from producer weighted
candidate union. Shared qualified hurdle-density/Counter-row/direct-filter/fitting/
inference primitives are explicit; this is not a second manuscript observation.
Maxaudit[7.922551503725117e-13, 'root.original_full_score_maximum_delta'], output[7.922551503725117e-13, 'IT_EVA/f58/forecast.318.scores.2'].
P140.570898s/222838784B;
A219.310800s/253517824B;
V206.195984s/195457024B.
Main17745606uncompressed bytes, package15322111bytes; all1800second/768MiB/
64MiB/256MiBguards hold. Nativefailures/recoveries0. Sixsmall checks and complete
originalvolume inventedP/A/output qualification preceded native access; invented
outcomes establish no nativepower or manuscript evidence.

Four new E2236EMITTED archive admissions and6role-layout decodes consumed/CLOSED;
unused recoveries RETIRED. Frozen admissionPLAN remains unchanged; actualledger
separate. Models repeat earlier bytes, not new independent fits. Wholecomposite
JSON exposure includes unused earlier aggregates. Checker/closure original corpus
archive reads0, class-definition0; raw/protected/VAL/FINAL/providerTEST/images/
external/oldGEN/originalancestor input0. All source identities, original frames,
indices, uncertainty, omissions, separate witnesses, failures/partials/negative
passes and automatic donor/model/threshold/source/subgroup extensions close;
pure helpers remain available for genuinely new frozen purposes.

Numerics/integrity/exposure/closure in data/metadata/E2237_*.json. No adequate
generator, language, historical mechanism, meaning or certified intermediate
breakthrough is established. GoalACTIVE; commit and next justified action, not
a milestone stop. No push/publication/contact/cloud/schedule.
