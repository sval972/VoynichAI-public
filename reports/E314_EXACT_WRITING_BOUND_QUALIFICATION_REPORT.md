# E314: exact first-writing-action bounds for complete word search

Independent exhaustive inequality/path/word and prefix-certificate audit PASS; 4/4registered gates PASS. All692word modes/support/winningmasses match frozen E312 results exactly.70048 proofrows/8312 labelledpaths/415,604 original-prefix jointbounds verified. [Protocol and proof](../experiments/E314_writing_bound_qualification_protocol.md); [validation](../results/E314/v1/validation.json). Source-free known-source controls; no historical performance or native reading.

## Safe writing-aware pruning

Every full observed output must begin with an action emitting a matching unit/literal. For each known sourceprefix and possible total wordlength, all confirmed starting rules remain denominator; matching ones also numerator. Possible unresolved rules must extend that prefix and fit that length. Including all possible matching weights in numerator AND denominator increases a normalized ratio; omitting unresolved nonmatching weights only in this upperbound also increases it. Mutually incompatible possible matching rules may be included together conservatively. Background consumption count and literal/background/rule collisions retained; the actual fixed-word q and all its nonmatching denominators remain unchanged.

Pair the first-action upperbound with the exact source continuation maximum at the **same** total length, then maximize over all lengths up to B*outputlength. Root retains the old source-only bound. For lengths>=B, producer uses a proved stabilized writingfactor and cached sourcemaximum over the matching lengthrange; auditor instead considers every remaining length and independently maximizes across all matching-rule subsets. No optimistic length is combined with a restrictive factor for another length.

Every new bound is<=the old source-only bound, but is still>=every descendant word's jointmass. Search still sums all complete writing paths for each word and cuts only strict lower-than-incumbent bounds, retaining exact ties and all sourcecharacters. Search certificates explicitly call these **word-joint-mass upperbounds**; they are not source-only probabilities, evidence/posteriors or calibrated confidence. The E312 original method and every previous result remain unchanged.

## Independent qualification

All70048 explicit original/prefix proofrows retain exact sourceprior, full writingq, firstmatching-event probability, oldsource/newwritingbounds and jointmass. For every nonempty prefix of every nonempty word: q<=actualfirstmatchingevent<=possible-prefixfirstupper and jointmass<=savedprefixbound. Allnewbounds<=oldbounds, including exactzero branches with an impossible first output. Full prefix-tree cover, strict cuts, exact scoredword/path masses and every completed or deliberately incomplete certificate are independently checked; 8,456 saved searchbounds verified.

Twenty-four scientific fixtures include the12inherited core controls applied to the NEW class and12bound/proof cases:confirmed/nonmatching/unresolved rules, length restrictions, incompatible potential masks, multiunit output, collisions, zero impossible literal and falsebound/missingchild/wrongmass refusal. Unicode, exact positive displayunderflow, sourceisolation and wholeword-versus-bestpath controls remain valid. Two one-expansion limits return honest frontier/lower+upperintervals with no verified mode or false zero support.

Registered gates:

- all692_exact_global_modes_match_frozen_E312: **PASS**.
- all70048_proofs_prefix_inequalities_bounds_and_certificates_valid: **PASS**.
- all24_fixtures_and_two_limit_frontiers_pass: **PASS**.
- operational_300seconds_1GiB: **PASS**.

Producer29.108s/peak142.50MiB; independent math26.152s. ActualPID guards31.398/68.350s closed/no physical storage events;35,164 priorhashes intact. CPUonly/no GPU/Azure/download/fit/native/protectedtext/publication/contact/reset.

## Next decision and limits

Register E315 identical-budget historical comparison: same four fixed E313queries/fullsource/rules/coldmodels/500expansion/180seconds/512MiB, changing only the bound class. A stronger bound does not by itself guarantee fewer actual expansions or less walltime because ordering/overhead differs. E3131/4complete/3limited practical failure remains preserved. Any historical rescue must be independently verified; longer-output ambiguity and unknown source/writing rules/semantic validation remain unresolved.

## Plain-language explanation

**Question.** Can we safely discard more candidate words by checking how the observed text could begin?

**Approach.** Calculate a generous upperbound for all compatible first writing actions, combine it with sourceword bounds, and compare with every small word and path.

**Findings.** All692 word answers stay exactly the same. More than415000 word-prefix checks confirm that the stronger bound never discards a word that could beat the answer in these controls.

**Limitations.** These examples supply the language and writing rules. The improvement still needs a historical resource test and does not give a Voynich translation or confidence about its meaning.

**Next step.** Repeat the four historical searches under the unchanged budget to measure whether more finish.
