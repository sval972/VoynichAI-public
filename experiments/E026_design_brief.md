# E026 design brief: restricted default-generator build and repeatability

## Plain-language explanation

Build the original copying algorithm with only its real-manuscript reporting checks disabled, then verify that repeated runs produce the same output. Keep the program's quirks intact. This gives us a reproducible comparator; it does not establish that the output matches the manuscript.

Freeze an execution protocol before adapting/building/running source. Use E024/E025 exact originals, local Java 8 compiler/runtime and no new libraries unless direct compilation demonstrates a genuine requirement. Preserve MIT and StringUtil notices; all third-party source/adaptations stay local and ignored. Record exact patches and all hashes. Remove StatisticHelper's diagnostic checker/counters; label the omitted report. Preserve generated dictionaries and category statistics. Make optional manuscript validity modes fail closed. Bypass JNDI and require a local configuration, with fresh output paths. No embedded dictionaries or main holdout reads.

Candidate bounded design: original shipped 1,200 lines, seeds 19 and 55, with seed 19 replayed in a new process. Use small-seed RNG fixtures including zero-bound semantics; pin runtime/encoding and deterministic collection behavior. At most a few minutes total CPU, fresh directories, process timeouts and size caps. Preserve all failures; no tuning to manuscript statistics. Keep raw comments/text, parse only non-comment generated lines, and mark/exclude initial seed material from future scoring. A published target, if later acquired, needs separate prospective acquisition bounds and mismatch retention.

Test adaptation isolation as well as repeatability: a second restricted diagnostic implementation can exercise different reporting counters without accessing real manuscript data, and compare text/random-stream hashes. Such agreement supports the diagnostic separation for tested configurations; it is not an unmodified-original equivalence proof. Full benchmark scoring and model comparisons belong to a separately frozen next study. Check allowance before starting, and finish verification/report/seal/state/commit before continuing.
