# E028: previous-ending prefix rule is active but applies to a small fraction of prefix visits

Completed 2026-09-20. [Protocol](../experiments/E028_trace_protocol_v1.md), trace manifest, verification.

## Plain-language explanation

We added counters to the copying program without changing its choices. Both complete outputs remained byte-for-byte identical to the earlier runs. The counters show that the special rule using the previous word's ending really does activate, but it accounts for only about 2-3% of calls to the prefix-selection routine in these two runs.

That helps narrow the next question. The rule is not simply absent or inactive. However, these counts concern proposed prefixes: later steps can reject, modify or trim a proposal. We have not yet measured how many become final words, so we cannot say this explains the manuscript mismatch.

## Frozen observation and outcomes

One new counter array and one increment were inserted in SlimGroupMorpher, immediately after the existing choosePrefix random draw. The counter index records first versus later trial, absent/non-dy/dy previous group, and the existing draw 0..99. No additional random draw, generator-map mutation or sorting. A wrapper prints counters after the original constructor finishes. All 30 prior source files were copied; only SlimGroupMorpher changed, plus the new wrapper. Originals, patch and class files remain local/ignored and hashed.

| Seed | Prefix routine visits | First trial with previous dy-ending | Special-q proposals | Proposals / all prefix visits |
|---|---:|---:|---:|---:|
| 19 | 5,559 | 178 | 162 | 2.91% |
| 55 | 5,229 | 117 | 103 | 1.97% |

The special branch applies when the last column of its condition is rand<90. These event denominators are neither all word positions nor all mutation proposals; repeated prefix trials are included in total visits. The dy category is the generator's endsWithDyToken method, not an inferred linguistic class. Do not interpret the registered threshold as a 90% final q-prefix rate.

Both runs use the exact E026 settings and seeds. Each 1,200-line raw file, including metadata, matches its E026 primary counterpart exactly. The one local Java build and two full runs finished within their 60-second limits. No new acquisition, fitting, native statistic, reserved folio, GPU or Azure use.

## Verification and interpretation

Independent checks confirm all original/adapted/artifact hashes, the exact two insertions and their position, all 1,200 printed counter bins, condition-specific sums, configuration bytes, pinned toolchain, process limits and two raw replays. All earlier seals remain intact. No generation or counter-result failure occurred. The initial verifier checked the report link to its own validation file before creating that file; its preserved correction permits only this exact forward reference and asserts existence before sealing. No trace code or output changed.

This is a code-event census for two deterministic outputs, not a statistical hypothesis test. It supports a narrow statement: the explicit context branch executes, but infrequently relative to calls of this prefix routine. It does not establish its contribution to overall edge dependence, final-word survival, historical copying or decipherment. Final-word attribution remains incomplete by design, as specified before execution.

Next: [E029 design brief](../experiments/E029_design_brief.md). Trace proposal acceptance and final emission only with unambiguous event linkage and exact-output replay; preserve the present counts and all E027 mismatches.
