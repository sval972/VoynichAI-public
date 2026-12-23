_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E286: inferred spelling rules in a matched historical comparison

The independent arithmetic audit PASSes. Three of five registered research gates PASS; the recovery threshold and required ten-word abbreviation gain FAIL. Learned rules recover 375/500 originals, seven more than matched background-only and one more than uniform rules. This is modest exposed historical development evidence, not Voynich decipherment. [Protocol](../experiments/E286_historical_sparse_rule_protocol.md); [validation](../results/E286/v1/validation.json).

## Fixed comparison and evidence

All three models share the five closed expanded-word dictionaries, count-plus-one-half source priors, known ordinary letter identities and marker units, maximum consumption eight, and positive wildcard weight 1/1000. The background-only model has no spelling rules. Uniform and learned models use all 52 E284 proposals, including all 15 annotation mismatches; 96 abstaining fold/unit entries add no rule. Rates are learned from 400 unpaired raw/count training groups totaling 500 occurrences, with 60 ridge-one updates per fold from zero initialization. No occurrence original, annotated action path or proposal correctness selects a rule or enters fitting.

| Model | Exact originals | Exact abbreviated | Exact unchanged | Finite bits/word | Finite equal-page bits/word | Wrong modes at ≥99% |
|---|---|---|---|---|---|---|
| BACKGROUND_ONLY | 368/500 | 115/181 | 253/319 | 13.498276 | 13.571957 | 0 |
| TOPRULE_UNIFORM | 374/500 | 121/181 | 253/319 | 13.152790 | 13.332780 | 3 |
| TOPRULE_LATENT | 375/500 | 122/181 | 253/319 | 12.731047 | 12.897458 | 2 |

The finite-density columns cover only the same 421 observations with positive model and RAW evidence, across 119 pages. The frozen RAW reference is 10.450843 bits/word and 10.721964 equal-page bits/word on those cases, better than all three canonical models. These conditional columns do not repair full-data losses: 79 unsupported observations keep every full canonical loss infinite, while RAW has its own zero. There are 83 originals outside positive candidate sets, including 66 unchanged and 17 abbreviated originals. A supported observation can still omit its true original.

Learned common-support density improves on background-only and uniform in both registered averages, but exact recovery remains below 378 overall and 125 abbreviated, at 375 and 122. The abbreviated gain is seven rather than the required ten. Two wrong learned modes exceed 99% model posterior; the permissive gate of at most five passes, but there is no calibration or reliable reading claim. All five penalized fitting traces improve at least .001 and are nondecreasing within the declared tolerance. Full uncertainty vectors, competing paths, ties and negative gates remain retained.

E283 changes both wildcard weighting and rule availability relative to this comparison, so its result is not a matched spelling-rule ablation. E278 supplies annotated spelling topology and a different open source prior; its higher recovery is descriptive context, not an isolated effect of spelling discovery.

## Independent checks and operations

The audit reconstructs probabilities and moments with suffix and successful-prefix recurrences, using a separately implemented complete availability signature. It verifies 39 scientific fixtures, 6,086 exact qualification cases, all 305 training likelihoods, 15 selected M-step gradients, 129,788 training candidates and 1,851,350 grouped likelihood evaluations. It separately scans 5,093,847 target dictionary memberships, checks 134,884 complete target candidate bindings and 404,652 model/word probabilities, posteriors and moments. All 427 observation queries, 1,500 case/model truths and nine summary groups are checked. 33,811 prior unique hashes remain intact.


## Interpretation and next decision

**Observation:** proposed spellings help this fixed historical comparison, but fitting their rates adds only one exact original beyond uniform. **Inference:** a broad rate-restart grid has weak justification. It is not yet clear how many errors reflect weight fitting, incorrect/missing spelling rules, fixed source-prior preference or dictionary omissions. **Next diagnostic:** register fixed-prior exclusions for candidates that the model treats identically at every allowed weight setting; compare background, proposal and an explicitly annotated oracle-union rule family. Such an answer-informed ceiling is not a decoder or a tight optimality theorem. It can identify errors another optimizer cannot resolve within this representation.


## Plain-language explanation

**Question.** Do abbreviation meanings inferred from possible words help us recover the originals?

**Approach.** I tested the same historical words three ways: with a fallback that allows many expansions, with the proposed meanings all given equal weight, and with their weights learned from the abbreviated text. All three use the same dictionary and fallback.

**Findings.** The learned version gets 375 words right out of 500. The fallback alone gets 368, and equal proposal weights get 374. The proposals help a little; learning their weights gives very little additional recovery.

**Limitations.** This is a known-language historical control, with ordinary letters already readable. It is much easier than Voynich. Some true words are missing from the dictionary, and two wrong guesses receive very high model confidence. We have no accepted Voynich translation.

**Next step.** Check which errors are impossible to fix merely by changing weights, then test a change aimed at those specific limitations.
