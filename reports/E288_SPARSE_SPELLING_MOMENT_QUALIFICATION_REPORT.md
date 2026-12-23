_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E288: actual spelling counts and a rule-removal intervention

All three arithmetic qualification gates PASS in the corrected independent audit. This is a source-free qualification of consumed-spelling moments, not historical proposal accuracy or Voynich decipherment. The original audit metadata-order failure remains preserved. [Protocol](../experiments/E288_sparse_expansion_count_protocol.md); [validation](../results/E288/v1/validation.json); frozen amendment.

## What is qualified

The E285 sparse writing channel is unchanged. The new counter tracks the actual original substring consumed whenever a marker is emitted, distinguishing rule paths from wildcard-background paths. The forward and reverse recurrences preserve literal/rule/background collisions and normalize with all available actions. Counts are conditional expectations over all paths, rather than one selected segmentation. Distinct source words must retain separate spelling counts even when their writing likelihoods share a signature: aa and bb can have the same likelihood for x but different consumed spellings.

For each of the four E285 source-free cases, qualification includes FULL and a separate version removing rules that emit each unit. Removal keeps all other rule weights, literal identity, units, bound two and positive background unchanged. All31 binary originals of length zero through four are exhaustively checked, including the empty original. These12 scenarios cover372 normalized conditional word models, 18,258 outputs and 41,799 exact labelled paths. 92,254 total/rule/background spelling moments agree within1e-10, and count splits conserve. 12,172 removal outputs have no removed-unit rule-path moment. Twelve scientific tests also cover composite outputs, Unicode, invalid input, literal collisions, source support and underflow rejection.

The independent exact-path reference imports no producer probability or count kernel. It checks output completeness and rational normalization, all saved probabilities/moments, scenario metadata and retained progress equality. 33,886 prior unique hashes remain intact. This verifies computation, not any choice of true spelling or the usefulness of removal.

## Preserved audit failure and operations

The first audit checked all18,258 outputs and92,254 moments, then failed exact equality of normalization-error metadata. Producer and reference summed output probabilities in different orders, producing different last bits in the recorded maximum error. The frozen v2 amendment sorts reference outputs into the producer's declared lexical order and writes a separate progress file. No model, probability, count, tolerance, threshold or historical outcome changes; the original verifier, failure progress and closed log remain.

Producer 5.514s; successful audit 43.715s including prior hashes. Producer and successful audit closed before sealing; failed audit is also closed. No storage events, historical/native corpus reads, new fitting, GPU, Azure, downloads, reset, publication or external contact.

## Next experiment and limits

Register FULL versus REMOVE_UNIT_RULES spelling extraction on all148 existing historical fold/unit entries. Use E286 fitted weights and E280 source priors/raw counts. Remove all rules emitting the unit being guessed, then infer its consumed spellings using the background while other units retain their learned rules. Retain all alternatives and freeze every proposal before annotation assessment. Compare the same pre-existing52 proposal and96 abstention cohorts, including lost matches and abstentions.


## Plain-language explanation

**Question.** Can we count what an abbreviation probably replaces while temporarily removing its guessed meaning?

**Approach.** I built a counter that follows every possible reading and records the letters consumed. I compared it with a separate method that lists every short example exactly.

**Findings.** The probabilities and counts agree. Removing one abbreviation's guessed rules keeps its fallback readings possible and leaves the other rules unchanged.

**Limitations.** This checks the arithmetic, not whether the guessed meanings are true. The first audit's reporting mismatch is preserved and corrected; no historical result was changed.

**Next step.** Use this intervention to test whether historical guesses improve when they cannot reinforce themselves.
