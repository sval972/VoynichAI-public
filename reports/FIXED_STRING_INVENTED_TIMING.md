# Preliminary rehearsal timing record

16 December 2026. No live operation or private input. At 56% weekly the first invented-only batch version passed all 1,928 direct deletion checks, injected faults and budget boundary tests in 0.66 CPU seconds. The command `python -I -B tools/fixed_string_bound/synthetic.py pilot` on 140 invented tokens completed dense input at 1.75 cumulative CPU seconds (1.125 producer, 0.438 audit, 189,812 bytes of unretained proof material, 22,183,936 bytes peak working set). It then exited nonzero with no further completion or traceback in the rare-sign case. The process had a 45 CPU-second, 90 elapsed-second and 256 MiB guard. There is no final meter identifying which guard or other failure ended it. Keep that attempt incomplete. No full-size measurement inferred.

The original fast path required both halves to prove all literals and full rank. A single occurrence of one sign prevents that shortcut. Repeated full evaluation can be prohibitively expensive. Test logically certified subset bounds and restriction of complete full-sample witnesses before further resource estimates. No score or closure is affected.

### Revised local rehearsal

The incomplete version remains at 83c5ed39c1. A common-subset proof now covers only the individual omissions it certifies, with direct fallback. The first revised pilot completed all three 140-token cases in 34.05 CPU seconds. The checker then removed exactly zero and duplicate columns before its rank test, both rank-preserving operations. The repeated exhaustive suite gave the same counts. All 2,006 omission checks passed including duplicate, vanished, vacuous and block cases, threshold checks at 19–25, removed and duplicated certificates and corrupt summaries. The toy SQLite rehearsal tested bad splits, excluded addresses, wrong versions, malformed tokens, gaps, flags, missing and duplicate records. Malformed reserved and other-reading payloads remained outside the projection. No actual manuscript connector or release check was run.

The final 140-token dense, rare and compound examples took 5.84 cumulative CPU seconds and 23,613,440 peak working-set bytes. The dense case forced the 25 literals. The rare case allowed an equally large compound book. The planted two-output-sign expansion had rank and exact optimum 24 on 25 written signs. These are invented truths only.

| Invented scale | Producer incl. serialization CPU s | Checker CPU s | Process CPU / elapsed s | Peak working set bytes | Private proof JSON bytes, streamed | Summary bytes |
|---|---:|---:|---:|---:|---:|---:|
| IT |18.922|9.484|28.547 / 28.431|45,514,752|1,146,526|361|
| ZL |3.703|1.234|5.078 / 4.947|26,382,336|474,224|359|
| IT 1/A/H |5.531|2.188|7.859 / 7.731|30,650,368|547,116|359|
| ZL 1/A/H |1.094|0.484|1.750 / 1.595|22,183,936|196,415|359|

The shape fixtures use published totals of lines, tokens and sheets only. They use one toy schema, invented distributions, a deterministic seed and dense random 25-sign writing. They neither model the actual vocabulary nor constrain its rank. Reproduce from project root with the system Python 3.13.15 x64 (SHA-256 85b71d8c6ec1905935f74be0c9869aae198d00e98f39df699ec66f9c5a84cecd, SQLite 3.50.4), `python -I -B tools/fixed_string_bound/synthetic.py` followed by one of `test`, `pilot`, `IT`, `ZL`, `IT-herbal`, `ZL-herbal`. Guards per synthetic process are 45 CPU seconds, 90 elapsed seconds, 256 MiB peak working set. All proof bytes were counted in memory. Only aggregates were printed.

**Future resource proposal for review.** The four dense cases took 43.23 CPU seconds together. A direct fallback doing about 1,154 separate large word omissions at the average cost of an IT sheet deletion could alone take about 1,100 seconds and tens of MiB of streamed proofs. This is a planning scenario, not a runtime guarantee. Deficient ranks, long words or repeated borderline cases can cost more. Proposed all-scope caps are 60 CPU seconds custody, 1,800 producer, 1,800 independent audit, 7,200 seconds total elapsed, 512 MiB working set per process, 512 MiB total private storage and 1 MiB aggregate output. Reserve 1 GiB free first. Require separate stage and scope seals, progress checks during individual omissions, and prior launch notice. Allow no cap extension on live inputs. No execution authorized by these estimates.
