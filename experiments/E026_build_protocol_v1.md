_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E026: restricted default-generator build and deterministic replay

Frozen 2026-09-20 before adaptations/build/execution. [E025 findings](../reports/E025_HELPER_DEPENDENCY_REPORT.md).

## Plain-language explanation

Run the author's original generator after explicitly disabling manuscript-membership reports and optional manuscript-dictionary modes. Check that the same seed repeats exactly, that another seed changes output, and that an artificial reporting-only calculation leaves generated text unchanged. These are engineering prerequisites, not tests of manuscript fit.

## Frozen design


Primary adaptation: remove StatisticHelper's embedded checker initialization/import, make countGlyphGroup a no-op and return an explicit disabled diagnostic label. Retain all generated-word/category data and original RNG implementation. Config static loading must require local conf.properties and bypass JNDI/classpath fallback. Replace optional VoynichCanFollow/StatisticCanFollow with constructor-failing classes matching the necessary type API; omit dictionary/matrix/graph-source utilities. No generative algorithm repair, parameter tuning, sorting or new seed source.

Diagnostic sensitivity variant changes only countGlyphGroup to increment synthetic counters according to word-length parity and emits an explicit artificial label; no dictionary or RNG use. Its seed-19 text must equal the primary's. This is bounded evidence about those adaptations, not proof of equivalence to an unmodified binary whose dictionary initialization is unaudited.

Runs: primary seed 19, primary seed 55, primary seed 19 replay in a fresh JVM, diagnostic variant seed 19. Each has 1,200 total configured lines, including original initialization; all other shipped generation settings unchanged. Only output path and numeric seed change. Fixed UTF-8, English/US and UTC Java settings; isolated cwd and cleared JAVA_TOOL_OPTIONS/_JAVA_OPTIONS/JDK_JAVA_OPTIONS/CLASSPATH. Maximum 60 seconds per compile/run, at most two successful builds and four successful full generation runs; all failures retained and require a documented amendment before another full run. Fixture processes up to four, 15 seconds each. Java heap maximum 256 MB. Working tree budget 20 MB, each generated output/console <=1 MB, check after each bounded process. Expected total CPU minutes, no GPU/Azure.

## Checks and decision gates

Use the unmodified PseudoRandomNumberGenerator in a Java fixture: seeds 19/55, 16 cycles of bounds [0,1,2,3,7,100,2147483647,1073741825], independently reproduce every draw with the Java 48-bit recurrence including bounded rejection and zero-bound non-consumption. Test both optional validity constructors throw; test full-match numeric parsing for auto, 19, +19, -1, whitespace. No signed-large-number generation fixture.

Retain raw comments/output, independently parse non-comment nonempty lines, and preserve full text plus generated-only text excluding the first seed line. Check 1,200 lines, replay byte equality, seed differentiation and diagnostic-variant text equality. Preserve exact patches; compiler exit zero and printed saved messages alone are insufficient. Derive the expected initial displayed line from the original trim loop and do not equate it with the entire internal seed vocabulary.

On a gate failure, report failure without tuning or native comparison. On success, declare only restricted comparator readiness for a separately frozen benchmark. Recheck older seals; independently verify all hashes, parsed outputs, RNG draws, adaptation scope and gates. Complete an accessible report/seal/state/commit before another study.
