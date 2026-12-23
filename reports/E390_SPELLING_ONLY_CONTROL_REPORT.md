# E390 — Unique spelling support with explicit boundary uncertainty

S1–S5 PASS within the registered finite control scope. This new target is a unique **supported supplied-identity sequence**, not correct/unique physical glyph boundaries or translation. E387's strict34/69boundary gateFAIL and memory-targetoverrun remain unchanged. [Protocol](../experiments/E390_SPELLING_ONLY_CONTROL_PROTOCOL.md); frozen92-case omission design.

## Decision and results

The decision refuses incomplete searches, no-path graphs, empty-only emissions and multiple spellings. A complete graph with exactlyone nonempty spelling can support that spelling while retaining every competing partition and an explicit graph_partition_unique flag. No expected word, desired letter count, score-maximizing boundary or dictionary chooses the output. Same-source baselines were already exposed; their reuse is not fresh confirmation.

| Query cutoff | Cases | Correct supported spelling | Wrong supported spelling | Refused | Supported with multiple graph partitions |
|---|---:|---:|---:|---:|---:|
|100diagnostic|69|61|0|8|30|
|130primary|69|69|0|0|35|
|160diagnostic|69|69|0|0|34|

All23original alias controls and one blank refuse. None of69cyclic wrong-key graphs supports the original supplied sequence. Such a key change can still support a different spelling: shape support alone does not discover the key.

For each primary known string, each distinct required template identity was removed once:23single omissions,23repeat omissions,46adjacent-pair omissions, **92total**. Allremaining22template scores are unchanged; removing a competitor changes which best/second-best scores enter the existing local decision. Every original interval is retained. All92omission graphs have **NO_PATH**, zero supported wrong spellings. This qualifies this finite incomplete-key control; it is not a native error rate, universal unknown-letter guarantee or rejection of other cipher families. Shared shapes/cases are dependent, not92independent trials.

## Mathematical and source verification

All63,145E386graphs agree with independent emission-set reconstruction:10,848unique supported nonblank spellings,49,402multiple spellings,2,640no paths and255blank-only graphs. The difference from E386's10,294unique nonblank routes includes554same-spelling partition ambiguities;47other partition ambiguities emit only blanks and remain refused. These counts describe enumerated synthetic graphs, not manuscript probabilities.

Thirty-four fixtures pass, including censored single-spelling prefixes and multiple blank paths. The auditor imports no new spelling helper, production local decider or production graph solver. It checks all207base decisions, all92derived key-removal cases,115,591omission-pattern rows containing2,543,002remaining rational score entries, complete graph counts/routes, aliases and wrong-key decisions. It independently uses sorted exact fractions, forward counts/heap paths and emitted sequence sets. [Validation](../results/E390/v1/independent_validation.json); full scores, graphs, rejected cases and source references remain preserved.

Producer PID6396 exited0 in51.928guarded seconds; auditor PID19652 exited0 in27.456guarded seconds; storage guards clean. Numeric runtime/output caps passed. Memory was a planning estimate, not a measured or enforced hard cap in this experiment. Selective original-pattern reading and per-key cleanup avoid recreating E387's full retained pattern table. Zero new views/downloads/native/protected text/GPU/Azure.

## Meaning and next decision

The conditional known-print spelling target passes while the stronger boundary target stays failed. No physical-unit truth, new alphabet, sound, language or Voynich decipherment follows. A single accepted graph route would also remain an operational result, not independent paleography. E389's wrong-boundary score preferences remain evidence against treating scores as boundary certificates.

Next preregister a source-specific trial on the already exposed Paris facsimile first-word crop and its supplied `quia` reference, using its preserved ALL_INK mask. Keep the printed reference, interval policy, local gates, route cap and spelling-only decision unchanged. Require independent score/path replay; retain failure, mismatching outputs or refusal. No expected word/count or crop repair may enter decoding. Historical-source matching is a control; native decoding remains separate and unestablished.

## Plain-language explanation

**Question.** Can we support one spelling while openly admitting that some ink boundaries are uncertain—and refuse when a required alphabet letter is missing?

**Approach.** Keep every possible split from the earlier test. Support a spelling only when a complete search gives exactlyone nonempty letter sequence. Then remove required reference letters in92fixed negative controls.

**Findings.** All69primary printed strings have the correct supported spelling, including35with uncertain boundaries. All92missing-template cases refuse. A separate implementation agrees with every new decision and score check.

**Limitations.** These are constructed images from a known supplied alphabet. A passing control does not reveal Voynich letters, establish a language or make a translation trustworthy. The failed stronger boundary test remains failed.

**Next step.** Try the unchanged method on one already preserved historical word, without using its expected answer to choose boundaries or spelling.
