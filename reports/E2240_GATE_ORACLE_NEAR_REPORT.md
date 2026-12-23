# E2240 — related-word calibration given true coarse word categories

CLOSED / ORACLE_CATEGORY_NEAR_SHORTFALL; fullproducer/auditor/saved-output reconstruction PASS.

## Plain-language account

**Question.** Does the existing model miss related words because it gives the
wrong chance of familiar/recently seen words, or because it predicts the wrong
spelling even within those categories?
**Approach.** Keep all fitted rules and histories fixed. In addition to the
ordinary past and supplied width, tell a diagnostic forecast only whether the
next word is in its fitted vocabulary and its qualified recent-memory pool.
Compute all category probabilities before selecting the actual category, and
correctly condition the complete mixture. Test all four fitted/observed reading
worlds and retain every word and group.
**Finding.** All four comparisons retain the shortage after supplying the true coarse categories. Wrong category probabilities alone do not remove this conditional mean discrepancy under the fixed laws and histories.
**Why it matters.** This separates a concrete probability-calibration nuisance
from conditional spelling-identity error without fitting a new copying rate or
claiming that the categories were recovered from the manuscript.
**Limits.** The actual categories are extra target information, an ORACLE.
Fitted vocabulary/recent-memory membership is not a historical lexicon or
semantic interpretation. In degenerate pools a category can determine identity;
these cases remain in the denominator. Related adaptive TRAIN, supplied widths/
layout/firstword omissions, uncertain reading units and fixed-fit ranges omitting
fitting/selection uncertainty limit generalization. Four worlds are not an
allmixed-reading/refit enclosure. No ordinary-prediction victory, new generator,
historical cause, language/meaning or certified intermediate breakthrough.
**Next.** Select a complete production-rule comparison or a genuinely different
manuscript constraint at a matched information budget, using this result and
previous joint-generation failures. Do not add another favorable target category,
edge oracle, strength or threshold merely to remove the residual.

## Frozen primary results

Equal43physicalgroup means, related PAIRS per1000original ALLwithin-record word
pairs. Primarymargin2,point/EVERYdeletion>2+guard/lower>0,guard1e-6 displayedunits,
2000PCG64groupdraws shared2240100 acrossallfourcells. Stronger allfourlower>2flag
True is separate, never substituted.
Ordinary points reproduce E2239; its original intervals/verdicts are not regraded.

|Fit__Observation|Observed|Ordinary forecast|Category oracle|Oracle residual|Group range|Deletion range|Status|Negative groups|
|---|---:|---:|---:|---:|---|---|---|---:|
|IT_EVA__IT_EVA|19.530464|10.757787|11.556284|+7.974180|[+3.209627,+13.672073]|[+6.312531,+8.525714]|POSITIVE|16/43|
|IT_EVA__ZL_EVA|19.509094|10.877066|11.847012|+7.662081|[+2.929924,+13.373937]|[+5.993001,+8.206185]|POSITIVE|16/43|
|ZL_EVA__IT_EVA|19.530464|10.613364|11.635826|+7.894637|[+3.169912,+13.533409]|[+6.278242,+8.422788]|POSITIVE|15/43|
|ZL_EVA__ZL_EVA|19.509094|10.736745|11.988325|+7.520769|[+2.854343,+13.171695]|[+5.895472,+8.040018]|POSITIVE|16/43|

The difference between oracle andordinaryforecasts is an information/accounting
contrast, not a causal percentage or estimated historical category mechanism.
All679commonloci43groups/ZL4968IT5023words,19982target-fit-view ledgerentries and
all2257originalrecords17676words/3ZLonly896ITonly dispositions/uncertainties/
indices/longcases/firstwordomissions survive. No agreementfilter or selectedclass.
All10fixedmodels byteidentically copied before predictions and globals unchanged
afterward; no refit/rate/profile/weight/stock/model/hyperparameter changes.
Sourcephysicalquerygroups excludedBOTHfits/reserve, masks verified fromblueprint.
Everyactualfullword updates original component rows/memory/posteriors afterward;
category evidence is not doublecounted in latent-state updates.

## Coarse conditioning and companion results

Umeans fitting-vocabulary unfamiliarity; Rmeans qualified512-address membership,
not ever-seenPAGEhistory. Fourcells2U+R, all zero/forced categories retained.
For each component, classmass=adjusted vocabulary mass times adjusted returnmass.
For mixtures, conditionalmoment=sum pi*classweightedmoment /sum pi*classmass,
not prior-weightedcomponentconditionals. Stablelogmass avoids treating positive
underflow as logicalzero. Actualcategory logmasses finite. Allmasses/moments
precede targetcategoryselection, no direct targetspelling or edge inputs.
Unfamiliaroraclebit is deterministic suppliedinfo and NOTpredictively assessed.

|Fit__Observation|Law|Oracle near|Oracle exact|Oracle adjacent exact|
|---|---|---|---|---|
|IT_EVA__IT_EVA|BASE|POSITIVE|EQUIVALENT|EQUIVALENT|
|IT_EVA__IT_EVA|PAGE|POSITIVE|EQUIVALENT|EQUIVALENT|
|IT_EVA__IT_EVA|RECORD|POSITIVE|EQUIVALENT|EQUIVALENT|
|IT_EVA__IT_EVA|WORD_RESET|POSITIVE|EQUIVALENT|EQUIVALENT|
|IT_EVA__ZL_EVA|BASE|POSITIVE|EQUIVALENT|EQUIVALENT|
|IT_EVA__ZL_EVA|PAGE|POSITIVE|EQUIVALENT|EQUIVALENT|
|IT_EVA__ZL_EVA|RECORD|POSITIVE|EQUIVALENT|EQUIVALENT|
|IT_EVA__ZL_EVA|WORD_RESET|POSITIVE|EQUIVALENT|EQUIVALENT|
|ZL_EVA__IT_EVA|BASE|POSITIVE|EQUIVALENT|EQUIVALENT|
|ZL_EVA__IT_EVA|PAGE|POSITIVE|EQUIVALENT|EQUIVALENT|
|ZL_EVA__IT_EVA|RECORD|POSITIVE|EQUIVALENT|EQUIVALENT|
|ZL_EVA__IT_EVA|WORD_RESET|POSITIVE|EQUIVALENT|EQUIVALENT|
|ZL_EVA__ZL_EVA|BASE|POSITIVE|EQUIVALENT|EQUIVALENT|
|ZL_EVA__ZL_EVA|PAGE|POSITIVE|EQUIVALENT|EQUIVALENT|
|ZL_EVA__ZL_EVA|RECORD|POSITIVE|EQUIVALENT|EQUIVALENT|
|ZL_EVA__ZL_EVA|WORD_RESET|POSITIVE|EQUIVALENT|EQUIVALENT|

All numericvalues/ranges/deletions/categorycounts are inE2240_numeric_summary.json
and savedoutputs. Companions never replace the four-cell primary. Maxordinary
reproduction1.4210854715202004e-14; categorynormalization
1.9984014443252818e-15; wordwise totalexpectation
identity4.440892098500626e-16. These are numerical
implementationchecks, not certified native probabilityenclosures/family odds.

## Verification, source identity and exact closure

Freezef1f3b35e631dafbd2c4a5ad8fc045ea42e8c9b66/17923bindings/fouroutputhashes verified.
P177.273417s/178909184B,A224.745812s/
161153024B,V29.675348s/178544640B.
Maxaudit[2.2737367544323206e-13, 'root.panels.IT_EVA__IT_EVA.f58.ordinary_expected.2.3'], output[5.204170427930421e-18, 'root.IT_EVA__IT_EVA.tests.PAGE.NEAR.range.1'], fixedmodels
[0.0, 'start']. Producer finiteweightedunions versus auditor direct
donorsums, separate Counter/forward histories and classchecks agree. Checker
independently reclassifies actualcategories/events via literaladdressmemory,
sums allsaved numericwordledgers and groupinference. It uses NEWoutputs only:
originalarchives0, NOTthirdoriginaldensity integration or fullwordwise4category
algebra; fullP/A and exhaustivefinite controls qualify those sharedinstruments.

FourNEWEMITTED E2239TRAINarchive admissions+6rolemetadata consumedCLOSED.
WholecompositeJSON/rawTRAINspellings/unusedoldfields/repeatedmodels exposed,
not new independent corpus. Unused nativecorrection/conditionalpasses RETIRED,
nativefailures/recoveries0/allworkersterminal. No oldE2239input/E2238/E2237/
calibrator/ancestor/GENbody/rawtranscription/classannotation/protected/VAL/STA/
FINAL/providerTEST/images/externalinput. Alloriginalsources/versions/checksums,
uncertainties/negativegroups/failedvariants/partials/closedscopes remain.
FullOWNEDqualification preserved2257/17676/fakecommon682/43/ZL5000IT5537/21074
ledgers, bytecopyarchiveJSON0, no oldbuilder9875source or workerreplay. Its outcome
notnativeevidence. No automatic furtheroracle/category/edge/body/thresholdscope.
Latestactual4remaining at2026-11-22 04:07:43 UTC;GoalACTIVEto1%.
Localcommit and nextjustifiedaction, no milestone stop or externalaction.
