# E336: proper conditional token-edit probabilities independently qualified

All four registered gates PASS on artificial examples. No manuscript pair counts, new native text or empirical copying evidence is produced. This independent mathematical preparation runs alongside the E333/E334refusal audits; it does not bypass later control/data gates. [Protocol](../experiments/E336_causal_token_edit_qualification_protocol.md); [validation](../results/E336/v1/validation.json).

## Model, fitting and exact observations

The input is an observed previous surface token, not hidden plaintext. At an interior position, COPY consumes/emits its character; DELETE consumes without emission; SUBSTITUTE consumes/emits a smoothed alphabet character; INSERT emits without consuming; STOP ends the output without consuming the remaining input. At input end, INSERT/STOP remain. Both action rows are normalized with alpha1/2; INSERT/SUBSTITUTE character rows use alpha1/10. Positive stopping ensures eventual termination and insertion provides unseen-word support. The query limit is operational, not a truncated word-language normalization.

Whole-word density sums every complete labelled path, including equal-character copy/substitution collisions, early STOP and deletion tails. It includes word-ending probability and does not condition on target length. The producer uses an input/output DAG; the independent auditor explicitly enumerates paths. A separate first-emission construction eliminates finite deletion chains and tracks states immediately after each emission, avoiding double-counted prefix closures.

Fitting uses a minimum-Levenshtein alignment with fixed COPY/DELETE/INSERT/SUBSTITUTE priority among optimal paths, forcing complete input/output consumption before its final STOP. This is a heuristic parameter estimator, not a physical alignment or hidden-path maximum-likelihood estimate. All13toy pair alignments, their optimal-tie counts and fitted tables agree against124explicit alignment paths. Three fixed pair collections include mixed changes, copy-only examples and empty-input insertion.

Compare EDIT with RAW proper E328backoff/EOS, ENDING(first emission conditioned on the last previous character and smoothed at strength20toward RAWOTHER/BOS), and a fixed three-quarterENDING/one-quarterEDIT word mixture. Other characters/EOS use the unchanged RAWsource. A mixture component is selected once per word; it is not a per-character mixture. This differs intentionally from a single mechanism shared across an entire stream in E331.

For15previous words/31targets/3fits, all1,395cases and5,580whole-word probabilities agree exactly. Independent enumeration sums160,827complete edit paths. All5,580prefix probabilities,147effective next-emission rows and180complete-word-through3plus-surviving4-prefix mass identities agree; each total is exactlyone. Conservative positiveSTOPbounds hold. Thirty-two fixtures pass, including empty words/inputs, collision paths, fit once, normalization, underflow, input retention, invalid parameters/pairs, typed cell limits, ending fallback/EOS and mixture endpoints.

Producer 4.529s /peak 23.51MiB; independent arithmetic 12.007s /total 56.359s. 36,612prior bindings intact. Bothguards closed without physical disk events. CPUonly; no native text/image or paircount, GPU, Azure, publication, researchercontact or reset. No old sealed module/source/version was changed.

## Scientific limits and next question

This is a generic edit-channel/predictive calculation, with no novelty or physical-writing attribution claim. Correct probabilities do not show that the estimator learns useful parameters, that neighboring words were copied, or that the script has no meaning. Natural morphology and grammar can also make neighboring words similar. E005/E006/E011generation limits, E022/E023score-mobility limits, E180exchangeable cache and E274historical context failure remain unchanged.

Before a native pilot, qualify a proper context-pool reference that retains previous-word length and ending plus training-word frequency while averaging over alternative previous words. Comparing the actual previous token with that reference can distinguish full-word information from generic length/ending/inventory effects; it is a prospective predictor comparison, not another permutation/null grid or a copying verdict. A bounded positive/negative source-faithful mechanism control is required before new native counts. Maintain four-group TRAINonly/exclusion gates and pending paper/control-stage requirements.

## Plain-language explanation

**Question.** Can a model predict a new word by copying or changing the previous word while counting probabilities correctly?

**Approach.** Let the model copy, add, remove or change characters and decide when to stop. Check every possible small example with an independent calculation, including different ways to make the same word.

**Findings.** All probability and stopping checks agree. The model is ready for controlled tests of whether this extra information actually helps.

**Limitations.** This is mathematical preparation. Similar neighboring words can occur in ordinary language; nothing here proves copying or reads the manuscript.

**Next step.** Separate the actual previous word from its length, ending and general frequency, then test positive and negative mechanisms before a limited manuscript pilot.
