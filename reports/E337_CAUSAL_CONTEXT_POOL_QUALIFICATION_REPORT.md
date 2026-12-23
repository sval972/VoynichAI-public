# E337: proper previous-word context reference qualified

All four registered mathematical gates PASS. The comparison is ready for bounded mechanism controls; no manuscript pairs or copying evidence have been measured. [Protocol](../experiments/E337_context_pool_qualification_protocol.md); [validation](../results/E337/v1/validation.json).

## Question and calculation

Does the actual preceding word provide predictive information beyond its length, last character and the frequency of training words with those properties? LOCAL mixes three quarters of the E336 ending-based predictor with one quarter of the edit predictor using the actual preceding word. POOL uses the same ending predictor and weight, but averages edit predictions over the training previous words of the same length and ending, weighted by occurrence frequency. Both generate complete target words, including their stopping probability; neither receives target length. A parent and mixture component are selected once per word.

The pool retains repeated occurrences and the actual previous word if present. It does not exclude a parent according to the query or target. If a previous word's length/ending has no pool support, **both LOCAL and POOL equal ENDING**. All target rows remain in the analysis. This prevents an unsupported context from producing a gain by comparing predictors conditioned on different lengths/endings. Support depends only on training parents and the observed previous word. Known versus novel previous words, pool types, occurrences and exact frequencies are recorded.

Six fixed model/pool combinations use the three E336 artificial fits, each with its original training parents and a separately declared frequency-weighted toy pool. The latter is a generic mathematical input; future manuscript pools must use exactly the permitted fitting-pair parents. Across 15 previous words and 31 target words, all 2,790 support records, 8,370 complete-word probabilities and 8,370 prefix probabilities agree with a direct independent calculation from the preserved E336 kernels. All 270 complete-word-through-length-three plus surviving-length-four prefix identities sum to exactly one. There are 35 supported and 55 fallback contexts, each with all 31 target words. Frequency rows normalize exactly.

Fourteen scientific fixtures pass: frequency weighting, actual-parent retention, empty parents, common fallback, mixture endpoints, singleton identity when the actual parent matches, novel parents in supported strata, invalid models/weights/pools/queries, empty-prefix probability, total probability and input retention. The auditor imports no pool/edit/ending probability implementation. It checks the new pool calculation using the independently qualified, unchanged E336 probability archive; this is independent arithmetic, not a second software proof of E336.

Producer 1.536s / peak 22.98MiB; independent numerical work 0.329s / total 49.098s. 36,653 earlier hash bindings remain intact. Guards are closed without physical storage faults. No protected or new native text, GPU, Azure, publication, contact or reset.

## Interpretation and next step

This is a proper predictive reference, not a permutation test, causal identification or proof of copying. Grammar, morphology, topic or finite-pool estimation can also make the full preceding word informative. A singleton pool gives equality only when its parent is the actual preceding word; a novel parent can still differ. Shared fallback deliberately provides no information about unsupported strata.

Next freeze positive full-word-edit controls, independent-word negatives and ending-only negatives. Preserve any failed sensitivity or specificity gate without adjusting weights, strata, sample sizes or thresholds. Add source-faithful natural-language controls before a limited TRAIN-only pilot, with the E333/E334 audit, paper and documentary exclusion gates still respected. The old E022/E023 conditional-null mobility failures and historical context-grid results remain closed.

## Plain-language explanation

**Question.** Does knowing the exact previous word help more than knowing its size, ending and commonness?

**Approach.** Compare prediction using the actual word with prediction using a weighted pool of other training words of the same size and ending. When that pool is missing, give both predictors the same fallback.

**Findings.** All small probability checks agree. Missing contexts are retained and cannot create an artificial advantage.

**Limitations.** This establishes a fair calculation, not useful detection. Ordinary language can also depend on the previous word.

**Next step.** Test deliberately generated copying and non-copying controls, then ordinary-language controls, before making any manuscript claim.
