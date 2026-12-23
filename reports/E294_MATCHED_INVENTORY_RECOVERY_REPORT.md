# E294: training sample size and candidate spelling inventories

The independent arithmetic audit PASSes; 3 of five registered research predictions PASS. Old TOP1 learned rates recover 386/500 originals; expanded TOP1 recovers 389/500; expanded TOP3 recovers 381/500. This is an exposed known-language historical control, not an accepted Voynich reading. [Protocol](../experiments/E294_matched_inventory_recovery_protocol.md); [validation](../results/E294/v1/validation.json).

## Question and fixed comparison

Does increasing training from100 to1,000 raw occurrences per fold improve learned abbreviation recovery? Does retaining up to three proposed spellings per unit help beyond the strongest proposal? OLD100 and EXPANDED1000 each use five page-held folds. The original100 observations are the exact prefix of the expanded selection. Training comprises400 versus3,095 unique raw groups, totaling500 versus5,000 occurrences. No occurrence original or annotated action path enters a fit.

The four proposed inventories are frozen E291 outputs: old TOP1 has50 rules, old TOP3 104, expanded TOP1 85 and expanded TOP3 217 across folds. Every eligible rule is retained, including all annotation mismatches. E291's expanded TOP3 annotation-membership prediction remains failed at95/217 (43.8%); annotation correctness selects no model feature. TOP3 is not a declaration that three meanings are correct.

All conditions use the same closed E280 expanded-word dictionaries, count-plus-one-half priors, supplied literal identities/marker units, consumption boundeight, literal weightone and positive wildcard background1/1,000. Each of20 fits starts at zero log weights and performs60 EM updates with ridgeone and the qualified fixed-base Newton update. Sample growth therefore also changes the relative influence of the same ridge penalty; it is part of the declared intervention, not an isolated corpus-size effect. Uniform rates supply a matched control for each inventory; the unchanged E286 background-only vectors are copied exactly.

All20 fits are frozen before loading the427 evaluation queries. All new observation vectors are saved and hashed before loading the500 originals for assessment. Targets are the repeatedly exposed historical development set. They are neither fresh confirmation nor native manuscript data.

## Results

| Model | Exact originals | Exact abbreviated | Exact unchanged | Finite bits/word | Finite equal-page bits/word | Wrong modes at ≥99% |
|---|---|---|---|---|---|---|
| BACKGROUND_ONLY | 368/500 | 115/181 | 253/319 | 13.498276 | 13.571957 | 0 |
| OLD100/TOP1/UNIFORM | 387/500 | 134/181 | 253/319 | 12.788997 | 13.010272 | 3 |
| OLD100/TOP1/LATENT | 386/500 | 133/181 | 253/319 | 12.476891 | 12.690438 | 2 |
| OLD100/TOP3/UNIFORM | 377/500 | 124/181 | 253/319 | 13.011249 | 13.245854 | 1 |
| OLD100/TOP3/LATENT | 376/500 | 123/181 | 253/319 | 12.356724 | 12.557139 | 1 |
| EXPANDED1000/TOP1/UNIFORM | 388/500 | 135/181 | 253/319 | 12.738557 | 12.924228 | 4 |
| EXPANDED1000/TOP1/LATENT | 389/500 | 136/181 | 253/319 | 12.334202 | 12.529392 | 3 |
| EXPANDED1000/TOP3/UNIFORM | 375/500 | 122/181 | 253/319 | 13.413324 | 13.549039 | 1 |
| EXPANDED1000/TOP3/LATENT | 381/500 | 128/181 | 253/319 | 11.919702 | 12.092952 | 0 |

Finite density uses the identical421 observations with positive canonical and RAW evidence. Lower values are better. The RAW reference on those cases is10.450843 bits/word and10.721964 equal-page bits/word. Full canonical loss remains infinite for every condition because79 observations have zero evidence. RAW has its own zero. All83 true originals outside positive candidate sets remain omitted; a supported observation can still exclude its true original. Finite columns must not be interpreted as full-data success.

Paired original-recovery changes:

- SAMPLE_TOP1: 3 corrected originals; 0 lost originals; 386 correct in both; 111 wrong in both.
- INVENTORY_EXPANDED: 2 corrected originals; 10 lost originals; 379 correct in both; 109 wrong in both.

Registered predictions, retained without revised thresholds:

- all20_fits_queries_cases_complete_and_progress: **PASS**.
- expanded_TOP1_latent_exact_gain_ge10: **FAIL**.
- expanded_TOP3_latent_exact400_changed147_gain5: **FAIL**.
- expanded_TOP3_latent_finite_density_beats_uniform_and_E286: **PASS**.
- expanded_TOP3_latent_wrong_ge99pct_le5: **PASS**.

All nine complete uncertainty vectors, competing candidates, ties and wrong modes are retained. A posterior at or above99% is a number inside this supplied model, not empirically calibrated translation confidence. Successful arithmetic and likelihood progress do not establish global optimization or correct spelling meanings.

## Independent verification and operations

The frozen suffix/successful-prefix reference imports no producer probability or optimizer kernel. It qualifies against6,086 exact small cases, then verifies all1,220 trace likelihoods,60 selected M-step gradients,749,632 training candidate bindings and final observation/rule/background moments. It checks 260 checkpoint prefixes and hashes, exact initial agreement with E292, and code/input/runtime bindings. The inverse is checked through 5,093,847 complete target dictionary scans, 134,884 candidate bindings, 1,213,956 model/word probabilities and posteriors, all4,500 case/model truths and27 summary groups. 34,161 prior unique hashes remain intact.

Producer numerical time2353.5s, independent audit time1478.0s including prior hashes. Closed guarded wall times: producer2355.9s and audit1480.8s. Producer peak working set920.2MiB. No storage event or physical-disk failure is recorded. All runs use local CPU and artifacts inside the dedicated folder. No native/protected text, Azure, GPU, downloads, reset, publication or external contact is involved.

## Interpretation and next decision

**Observation:** the exact totals and paired changes above measure this frozen control only. **Inference:** The larger inventory fails its declared recovery threshold. Close this bounded sample/inventory comparison without another rate/restart/threshold grid. The next architectural question is whether a proper open source can handle omitted originals while retaining exact evidence and honest uncertainty. Changing support is a new model requiring source-free qualification before any historical comparison.

The separate planning brief proposes reverse spelling-automaton inference for a stopped order-two source. It is unqualified and has no measured outcome. Its source boundary factors, suffix-dependent denominators, path collisions and aggregation state need exhaustive independent checks. Exact total evidence is distinct from the most probable original word. An open source still supplies a language model and cannot identify unknown Voynich literals, source language, physical glyph units or meanings. Those remain separate decipherment bottlenecks; the Hebrew/Bax clues remain unaccepted hypotheses.

## Plain-language explanation

**Question.** If we give the model more abbreviated examples, and let it consider several possible meanings for an abbreviation, does it recover more original words?

**Approach.** I compare small and ten-times-larger training samples, with either one proposed spelling or up to three per abbreviation. The same dictionary and fallback remain in every version. I check all calculations separately before accepting the results.

**Findings.** Learning weights with one proposal gets386 of500 words right from the small sample and389 from the larger sample. The larger sample with several proposals gets381. The table and prediction list preserve both improvements and failures.

**Limitations.** Ordinary letters and the language are already known in this control. Some true words are absent from the dictionary, and the model can be very confident about a wrong word. We have not obtained a Voynich translation or discovered its language.

**Next step.** Check a method that can assign probability to words beyond the fixed dictionary, first on tiny examples whose answers we can verify exactly. Learning an unknown script and testing meanings will require additional evidence and separate experiments.
