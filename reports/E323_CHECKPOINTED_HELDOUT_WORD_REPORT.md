# E323: checkpointed hidden-key heldout predictions and original-word ambiguity

Independent exhaustive rawword/path/mixture/jointprediction audit PASS; 4/4registered gates PASS. Resume33exact E321wordmixtures and complete remaining3under a separate300s/512MiBworker budget. OriginalE321300stimefailure is retained; combinedwork is **not an unchanged-budget algorithmicrescue**. [Frozen continuation design](../experiments/E323_checkpointed_heldout_completion_design.md); [original evaluation protocol](../experiments/E321_hidden_key_heldout_word_protocol.md); validation.

## Exactword and predictive observations

Same8supplied source/key hypotheses,36frozen trainingposteriors/15outputbins/B2/unitsx,y/epsilon1/5/noR/ownfiniteoutputnormalizers. No model/posterior/seed/source/prior/key refit after partialheldout exposure. Independent rawsource/path arithmetic checks9240candidatewordterms and all36*15mixtures. Everywordposterior sums1; everyfiniteoutput profile sums1; all33resumed records equal the originalcheckpoint exactly. Actualsourceword lengths remain output-derived, no originalwordlength or dictionary supplied.

All504nonempty-output wordmixtures retain EXACTequal probabilities for eachword and its coherently letter-swapped partner. Maximumsingle-word posterior<=1/2, with exactmode lexicalties explicitlysaved. Emptyoutput uniquelyimplies emptyword. Wordpair probabilities can exceed individualword probabilities but do not assign lettermeanings. No originalwordtargets exist, so no decodedwordaccuracy/semanticconfidence is reported.

768reserved artificialoutputs are evaluated afterprotocolfreeze with unchanged trainingweights. Correct hierarchical jointprediction is sum_h posterior_h*product_j p_h(output_j), compared with uniform8prior jointprediction. Product of frozen single-word mixtures is separatelysaved as a differentforecast; it is not silently substituted for hierarchicaljoint probability. Oracletrue-profile scores are grader-only.

| Training outputs | Worlds with better heldoutjoint prediction thanuniform |
|---:|---:|
| 1 | 10/12 |
| 8 | 9/12 |
| 64 | 12/12 |

Exact trainedjoint/uniformjoint ratio<=4 in everycase:fourpairedaliasclasses under uniformprior limit this reweightinggain to2bits across the ENTIREheldoutdataset, independentof datasetlength. This bound applies to thissame finitecandidatefamily; it is not a generaldecipherment informationlimit. Exactratio comparisons decidegates; no global floatingerror certificate or arbitrarylanguage confidence claim.

Registered gates:

- all120_candidate_kernels_540_mixtures_exact_and_normalized: **PASS**.
- all504_nonempty_alias_word_caps_empty_unique_joint_gain_bound_valid: **PASS**.
- at_least10of12_n64_joint_forecasts_improve_uniform: **PASS**.
- operational_300seconds_peak512MiB: **PASS**.

Continuationproducer90.726s/peak437.04MiB; independent math79.348s/total120.304s;35,397previous hashes intact. ClosedactualPID guards92.987/123.741s/no physicalevents. Originalpartialcheckpoint310.529s pluscontinuation exceeds the original300s allowance; no originalFAILrewriting. CPUonly/no GPU/Azure/native/protectedtext/download/publication/contact/reset.

## Inference and nextresearch

Good observablekeyclass recovery helps predict reservedtext in this suppliedtinyfamily. Coherentsource/key relabelsymmetry still prevents uniqueletterlabels or a unique nonemptyoriginalword interpretation. Backgrounderasures can create additionalambiguity. No Voynichlanguage/cipher/key/meaning is established. Next expandalphabet/source/writingfamily uncertainty with separatelyregistered trueoutsidefamily/refusal controls, retaining aliases and exactdensity conventions. Update internalmethodspaper with these auditedresults and originalresourcefailure before newnativework.

## Plain-language explanation

**Question.** Does the recovered pattern predict reservedtext, and can it uniquelytell us individualwords?

**Approach.** Keep trainingweights fixed, sum allpossible words/writingpaths and check the reserved artificialoutputs independently.

**Findings.** All36analyses nowfinish from the savedcheckpoint. Predictions improve in12of12worlds after64trainingoutputs. Every nonemptyword retains an equallylikely renamed alternative.

**Limitations.** This is a tiny suppliedfamily with no originalwordanswers. It took extra time beyond the failedoriginalbudget; accurate probabilities are not Voynichtranslations.

**Next step.** Broaden hiddenkey/source controls and preserve ambiguities before testing nativeTRAINtext.
