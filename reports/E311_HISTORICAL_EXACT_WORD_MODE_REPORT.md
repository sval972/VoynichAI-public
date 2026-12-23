_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E311: historical exact one-marker original-word selection


## Observation and scope

The unchanged E301 fold0 source has 130 original Unicode codepoints, 12675 word types and proper order-two EOS alpha1/10. All 30 supplied emitted units,10 OLD100 TOP1 rules including false rules, weights1, epsilon1/1000 and bound8 retained. Query order empty/shortest marker unchanged. No alphabet folding, dictionary conditioning, changed tokenization, hidden target/source information or native/protected input. This historical source is globally exposed development material, not independent confirmation.

- Query ``: model word ``, 1 complete-cover candidates; exact winning mass retained in the result.
- Query `.`: model word `er`, 73 complete-cover candidates; exact winning mass retained in the result.

Each word result maximizes exact sourceprior times the **sum** of all its background/rule/literal writing paths. No total evidence, posterior or calibrated confidence is returned. The source language, literal alphabet and rule family are supplied, so these are model word choices in a control, not Voynich readings. Empty query uniquely selects the empty original even though it is absent from the training-word vocabulary.

## Complete certificate and independent evidence

All 17,031 required context identities and 2,231,061 full transition bindings are checked against independently reconstructed exact word-count probabilities. 1031 distinct probability rows are retained; computation shares only row-plus-second-context-symbol, giving 1441 groups. Thus E302's 1031 row count alone is insufficient for this recurrence. All proper EOS seeds and all 1,498,640 letter choices across8continuation stages are checked exactly, including lexicographic suffix ties. Bellman inequalities certify every allowed continuation without enumerating130^8words.

Independent string-set prefix cylinders cover every prefix EOS stop and every first divergence followed by a certified best continuation. All 72 complete(length,prefix-rule-mask) sourceword maxima and 12,521 cylinder alternatives are checked. Every group mode, wholeword rule exception and literal exception is included, then rescored through the independent forward fixed-word writing DP. 74 final candidate masses checked exactly; no maximum/trie/source producer helper imported by the certificate auditor.

The new certificate checker is qualified first on all64 E310 artificial examples:462 fully enumerated original terms/128 labelled paths. Four scientific fixtures verify a valid certificate and reject changed source rows, wrong optimal tails, omitted groups and changed final jointmass. These source-free comparisons guard against a certificate accepting its own producer's error.

Registered gates:

- all64_tiny_certificates_and_four_tamper_fixtures_pass: **PASS**.
- both_historical_exact_word_modes_complete_supported: **PASS**.
- all_source_contexts_and_complete_prefix_groups_retained: **PASS**.
- operational_300seconds_512MiB: **PASS**.

Independent numerical audit 11.481s; closed actualPID guard walltimes 10.980/54.008s, no physical storage event. 35,071 prior hashes intact. Resource cap is an observed elapsed/peak gate, not asynchronous interruption inside exact arithmetic; finite bounded loops and saved kernel/query checkpoints are explicit in the protocol. CPU only/no GPU/Azure/download/fitting/publication/contact/reset.

## Interpretation and next decision

This completes a narrow exact original-word selection capability on the historical source, distinct from the approximate probability-sum capability in E309. Old exact evidence resource failures E301/E304 and recovery failures E294 remain unchanged; changing from a sum over words to a maximum over words is a separate mathematical task, not a rescue of those experiments.

The next registered qualification should handle longer observations. Their probability combines several writing actions, so the one-marker constant-group proof cannot be assumed. A complete exact search with proved bounds and explicit incomplete results is a candidate; qualification must retain all word-path sums and independently check exhaustive small examples. Unknown source language, unknown writing rules and independent semantic validation remain unresolved.

## Plain-language explanation

**Question.** Can we efficiently select the most likely original word on a real historical source and prove that no other eligible word is better?

**Approach.** Keep every source character and all writing rules, save intermediate calculations, and independently verify the complete proof of the answer. Small exhaustive examples check the proof checker itself.


**Limitations.** We supply the language and writing rules, and the query has only one symbol. This is useful decoding machinery, not a decipherment of Voynich or a confidence claim about its meaning.

**Next step.** Extend verified word selection to observations containing several symbols before attempting broader recovery.
