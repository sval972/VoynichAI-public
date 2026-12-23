# E028: observation-only prefix proposal census

Frozen 2026-09-20 before instrumentation. [Design brief](E028_design_brief.md).

## Plain-language explanation

Count visits to the original prefix-choice rule without changing any choice. This first trace measures opportunities and proposals only. It cannot yet tell which proposal survives later mutation, rejection or trimming into a final word.

Reuse E026 primary source/runtime/configuration and seeds 19/55. Copy source into a fresh ignored data/processed/E028/v1 directory. Add only an independent long[600] counter array to SlimGroupMorpher and increment once immediately after choosePrefix's existing rand(100) draw. Index: 300 for j==0 (otherwise 0), plus previous-group state (null=0, non-dy=100, dy=200), plus existing draw 0..99. Do not add RNG calls or mutate generator objects. A new wrapper invokes the original generator once, then prints all 600 counters. Preserve exact patches/hashes. No other generation change.

One direct Java 8u421 build, two 1,200-line runs with seeds19/55, each <=60 seconds, heap256MB, <=20MB local artifacts and <=1MB output per file. Same cleared Java environment variables and fixed locale/encoding/timezone as E026. No downloads, dictionaries, fitting or holdout use. Fresh output directories; failures preserved. Progress manifest written after each process.

Require both complete raw generated files byte-identical to E026 primary outputs before interpreting counts. Independently validate exact source insertion, all unchanged source hashes, counter indexing, 600 nonnegative integer bins, and registered configuration. Sum bins500..599 as first-trial previous-dy opportunities and bins500..589 as special-q proposals; all600 bins are total choosePrefix visits. These are code events, not word counts or a measured 90% final-prefix rate. No significance test, causal claim or manuscript fit added. Final-word linkage remains incomplete by design. Save accessible report and seal if allowance permits; otherwise explicit resume checkpoint and no active jobs.
