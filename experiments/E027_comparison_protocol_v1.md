# E027: fixed-output matched structural benchmark

Frozen 2026-09-20 before scoring. [E026 report](../reports/E026_GENERATOR_BUILD_REPORT.md). User explicitly resumed work despite low allowance; preserve per-configuration checkpoints and resume instructions on interruption.

## Plain-language explanation

Compare the saved copying-program output with manuscript measurements already computed on training pages. Use the same small text budgets and measurements. Test word length, vocabulary reuse, uncertainty inside words and dependence between neighboring word edges together. No settings or seeds will be adjusted to improve a match.

## Sources and representation

Exactly E026 primary seeds 19 and 55, generated_only.txt (1,199 lines each), excluding the displayed seed line only; all 11 internal seed words can still influence output. No warm-up deletion, new generation, acquisition, fitting or holdout computation. Reuse every native E015 saved sample statistic, six views in EVA and source-specific STA. Historical samples are not new comparisons in this study.

For each generated artifact, create three representations: EVA codepoints, E008 IT detailed STA and E008 ZL detailed STA. Require exact mapping/decode coverage for every distinct generated form before scoring that representation; failed mapping is a failed gate, never deletion. All native EVA configurations compare to generated EVA; each native STA configuration compares to its corresponding source map. Representations are sensitivity analyses, not alternative historical alphabets selected for fit.

Create disjoint four-word windows separately within each generated line, discard only incomplete line tails and never join lines. Retain token/window/tail counts. Treat each generated artifact as ONE source group; do not synthesize independent pages. Fingerprint exact segment IDs (line index starting at one in generated-only text), seed-specific group ID, start offsets and words. Reuse E015 sample algorithm/key with that fingerprint: budgets 128/256 windows, samples 0..31, uniformly without replacement within each sample. Samples can overlap. Generator support gate is >=256 candidate windows and complete mapping; E015's native >=10-source-group gate is not asserted for a single deterministic output. This is a descriptive fixed-document comparison, not an inferential study across generator seeds.

## Frozen endpoints and reference

Reuse E015's six endpoints without modifications: mean units/word, distinct-word fraction, unit unigram entropy, within-word first-order conditional entropy, raw neighboring-edge MI, and raw MI minus the mean of 100 within-window right-edge permutations. Each window supplies three edge pairs. Same E015-right-edge-v1 seed keys by budget/sample/reference, references 0..99. No extra reference-scope search; interpret the reference contrast only in this scope given E016/E023 cautions.

Save all token counts, raw edge tables, reference values/table hashes, selected indices and sample statistics. Six generator configurations x64 sample analyses =384, 38,400 references. Compare every compatible native configuration to both fixed seeds at both budgets, preserving all six endpoint mean differences and min/max of index-matched sample differences. The sample-index pairing is bookkeeping, not shared source content or a paired statistical test. Means and sample ranges are descriptive, not population intervals or p-values. Do not rank a winner by an invented composite metric.

## Execution and verification

Use existing local CPU Python and sealed numerical routines; no new model code. Expected a few minutes, <=30 MB new artifacts. Save immutable configuration outputs one at a time plus progress; refuse overwriting completed/partial artifacts. Independent verifier rebuilds windows/sample indices, uses the existing independent E015 token/edge arithmetic and separate E008 unit encoder, checks all 38,400 tables/references, compares native saved results and verifies prior seals. Run existing relevant window/edge/unit scientific tests. Preserve errors and any storage recovery separately. Complete plain-language report, compact figure if useful, seal and commit before another study.

A mismatch describes this pinned adapted generator and selected outputs. A match does not identify meaning, copying or a historical mechanism; rules and seed are already manuscript-informed. No publication novelty or broad-family rejection.
