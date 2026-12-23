_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E313: historical source-bound exact-word search resources

Independent certificate audit PASS, but practical readiness **FAIL**:1/4queriescomplete,3expansion-limited; 3/5registered gates PASS. Both longer-query completion predictions fail. [Frozen protocol](../experiments/E313_historical_word_search_protocol.md); [validation](../results/E313/v1/validation.json). Correctness of a method and completion under the fixed budget are separate conclusions.

## Observations


| Query | Result | Expanded prefixes | Saved frontier | Seconds |
|---|---|---:|---:|---:|
| EMPTY | COMPLETE | 0 | 0 | 8.921 |
| SHORTEST_MARKER | EXPANSION_LIMIT | 500 | 1503 | 10.058 |
| DOUBLE_SHORTEST_MARKER | EXPANSION_LIMIT | 500 | 10046 | 18.084 |
| FIRST_ACTUAL_TRAIN_RAW_BY_SHA | EXPANSION_LIMIT | 500 | 8658 | 55.147 |


The independent auditor reconstructs all sourceprobabilities and continuation maximums from original wordcounts without producer source/maximum/search imports. Full prefix-tree cover, every saved bound/strictcut, exact forward labelled-path masses and all incomplete lower/upper intervals pass. Empty and one-marker certified/interval results agree with E311's exact reference. All17031sourcecontext identities/1441row-plus-second-symbol groups/all130characters retained. Audit numeric 52.440s; 35,132 earlier hashes intact. Closed actualPID guards 96.794/94.724s/no events.

Registered gates:

- all_four_historical_word_searches_complete: **FAIL**.
- both_longer_queries_complete: **FAIL**.
- all_complete_partial_certificates_and_E311_comparisons_valid: **PASS**.
- source_preserved_and_all_limits_honest: **PASS**.
- operational_900seconds_peak1GiB: **PASS**.

## Inference and next decision

The source-only q<=1 bound leaves too many candidates within this500expansion budget. This is a resource observation about the fixed queries, not a proof that all exact longer-word search is impractical, and not a reason to reinterpret a partial answer as a mode. Earlier E311 specialized exact one-marker success and E312 small exhaustive correctness remain valid; E313 failure is retained without changing its caps or method.

Separately register E314 source-free qualification of a first-writing-action upperbound proposed before this audit. Any complete output must begin with a matching action. Known prefix rules, compatible unresolved matching rules, literal and background collisions and remaining wordlength must all enter a proved conservative bound; confirmed nonmatching rules stay in denominator. Test exact upperbounds against every small sourceword/path and retain ties/fullcover before historical adoption. No source/count/normalization change is needed; stronger mathematical pruning must be separately qualified. No GPU/Azure/download/fitting/publication/contact/reset.

## Plain-language explanation

**Question.** Does the verified word-search method finish on the full historical source with a modest search budget?

**Approach.** Try four fixed queries, keep every source character, and independently check both completed and unfinished searches.

**Findings.** Only the empty query finishes. The other three reach their500expansion limit; their complete saved search records pass the correctness audit.

**Limitations.** The method's current bounds are too loose for these queries at this budget. We have not recovered a verified word from the unfinished searches, and this does not tell us the Voynich language or meaning.

**Next step.** Test a stronger bound based on which writing actions could produce the beginning of the observed text, then compare under exactly the same historical budget.
