_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Condition 3 | Capacity plan and three invented cases

**Ready to request a decision about the full invented rehearsal. Condition 3 remains open.** No 72-offer run or historical access occurred. The [harness](../tools/seneca_stress_prep.py) is external to the frozen program. Small pilot measurements were taken with the pinned executable, no production streams, at most 55 monitored CPU seconds and less than 60 CPU seconds overall. A separate micro-test of the audit observer accepted exact return bytes and detected a deliberately altered case. The full orchestration remains untested.

## Independent maximum

Take one view, one vertex per handle, and join handles when their counts on forecast positions sum to at least 29. Any both-view eligible edge must be present here. With counts divided by 29 and clipped at one, vertex weights x cover all edges and cost at most 134/29.

For t uniform on (0,½), give weight zero below t, one at or above 1−t, and ½ otherwise. Every edge remains covered because a zero endpoint forces a unit endpoint at the other end. A vertex with x≤½ receives ½ with probability 2x. For x>½ it receives one with probability 2x−1 and ½ otherwise. Thus the expected total cost is unchanged. There is a half-integral cover of cost at most 4½. If it has p unit and q half vertices, all edges touch a unit vertex or lie within the q half vertices. Direct enumeration of the allowed integer counts and of all unordered vertex pairs gives the same maximum as 25p−p(p−1)/2+q(q−1)/2. For p from zero through four the maxima are 36, 46, 59, 75 and **94**.

Four identities with 29 forecasts apiece and 18 residual singletons attain 94. The constructed stream assigns the same identity to duplicated and clipped positions, preserving all counts in IT. The program found 94 eligible pairs in both views. The frozen looser safety bound of 115 stays in effect.

## Measured costs

All three synthetic cases admitted the same profile L in both views. Timing excludes waiting. Grade replay includes new fits and admissions, exact batch and record comparisons and decision arithmetic. Both views produced the same bank sizes in the table.

| Synthetic case | Pairs | Unseen per view | F / L keys per view | Max completions | Fit CPU s | Admit | Forecast | Replay |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Maximum list | 94 | 0 | 1,304 / 326 | 1 | 0.125 | 0.094 | 4.203 | 4.438 |
| Two unseen | 1 | 2 | 1,300 / 325 | 2 | 0.172 | 0.156 | 0.750 | 1.047 |
| Three unseen | 1 | 3 | 1,292 / 323 | 6 | 0.156 | 0.172 | 0.750 | 1.000 |

The constant synthetic F reference produces tied optima. It exercised near-maximum banks in fitting, admission and the other-reference likelihood. Pair comparisons used the **smaller admitted L bank**. This pilot does not establish timing for a 1,304-key winner facing 94 rivals and many completions simultaneously. The earlier [pressure check](SENECA_INVENTED_INTEGRATION.md) shows why real support can be costlier or incomplete. No change in the score, likelihood kernel, cap or pass rule is proposed.

The pilot took 13.5625 CPU seconds, peak working set 71,020,544 bytes and private bytes 435,019,776 at measurement. Simple scaling to 72 using the three-case mean gives 10.875/10.125/136.875/155.625 CPU seconds for fit/admit/forecast/audit. Scaling each stage's **largest** case to every offer gives 12.375/12.375/302.625/319.5 seconds, about 11 CPU minutes combined before overhead. These are projections. Allow roughly 15–25 minutes elapsed on an otherwise available local CPU, with room for disk flushing, one-shot checks and audit. Use actual CPU limits throughout. The largest pilot serialized bank and comparison sizes scaled to 72 are 19,246,392 and 1,004,688 bytes. Allow at least 300 MiB free for the separate 32 MiB bank and 216 MiB comparison caps, plus custody, seals, summaries and filesystem overhead. The 512 MiB process limit applies to peak working set. No bound on historical likelihood cost follows.


Use the same interpreter as the [manifest](SENECA_GATE_RUNTIME_EVIDENCE.md). First verify the manifest, confirm no earlier test area and announce the estimate, checkpoints and limits. The first proposed command from project root is

```powershell
```

Only on a verified exit and matching seal, use the same command with the final argument changed successively to `fit`, `admit`, `forecast`, `audit`, each in a new process. The test-only directory `tmp/artificial-seneca-pressure-v1` is exclusive. Preserve every failure. Never run the historical entry point as part of this test.

The plan constructs twelve patterned strings with deliberately repeated structures and twelve reversed variants. Use the frozen six-arm construction under the isolated test domain. Each phase uses a fresh unmodified copy of the submitted scripts. Actual pipeline.execute loops receive the invented files, layout and references. No fit, score or replay caching. The stage limits are 60/450/180/3,150/3,360 CPU seconds, at most 7,200 total and 90 per case. The monitor checks at 100 ms intervals and per case. The offer clock for fit/admit begins at the previous completion and includes initial setup on the first offer. For forecast/audit it starts at the pipeline case callback. Each process records CPU, working-set peak and file usage, with per-case rows in opaque tag order. Audit observes all 216 actual per-offer returns and requires byte equality with producer files in addition to the frozen checks. Inventory records both views' key counts, unseen handles, maximum completions, joint calls, eligible lists, serialized bank and comparison sizes. Check the live weekly balance before and during the run and between stages. Use the recorded baseline and at-most-eight-pair batches as progress evidence only. An interrupted stage cannot count as complete.

