# E015: matched-window structural benchmark, v1

Frozen 2026-09-19 after E014 commit ff0624b, before window-support counts or cross-source outcomes. Existing E010–E014 findings are known; this is exploratory follow-up, not fresh confirmation. The draft remains unchanged.

## Plain-language explanation

Compare equally sized collections of short word windows from the Voynich training transcription and the verified historical abbreviation control. Count uncertainty, repetition and neighboring word edges the same way. Repeat under reversible choices about what counts as a written unit. This can show whether a measured difference survives these controls; it cannot identify a language or prove a historical cause.

## Frozen inputs and unit views

Native inputs: exactly the existing six ZL/IT strict/split/join main-train views from E005–E011, with unchanged eligibility and physical-folio grouping. No validation/test text computation. Native units: original EVA codepoints and E008 source-specific canonical detailed STA units, preserving source-specific conversion and exact round trips. Three identical IT policy inputs must give identical samples/results.

Historical input: exactly E013's 59,158 accepted paired words in 11,347 conservative runs. Two paired levels, abbreviated facs and expanded dipl, with no new exclusions. Historical units: (C) exact Unicode codepoints; (M) a simple reversible grouping that starts a new unit at every codepoint whose Unicode general category does not begin M, appends each category-M codepoint to the preceding unit, and creates a first unit if a word begins with marks. Consecutive leading marks form one unit. Preserve exact strings, case and codepoint order. No Unicode normalization. Record Python/unicodedata version. M is a deliberately simple mark-grouping sensitivity, not a full Unicode grapheme algorithm or established historical glyph alphabet. All four historical level/unit combinations remain, regardless of outcomes.

## Windows, support and common budgets

Within each native locus or historical conservative run, partition source-ordered words into disjoint blocks of exactly four, starting at token index 0, then 4, 8, etc. Discard only the remaining 0–3 tail words from this window pool, with full inventory. No block crosses a source locus/run, page or line-event boundary. These are fixed short windows, not claims about whole manuscript line positions. The left-aligned partition can weight source-run positions and long runs differently; report that limitation.

Native source-group identifiers remain physical folios; historical groups are page-event occurrences, not equivalent independent folios. Gate each sampling family on at least 256 candidate windows across at least 10 source groups. If failed, report failure and omit its comparisons without changing size or threshold. Historical levels/units share a family and support. Native unit views share their original-view family. IT identical policies share fingerprint-based random draws, not independent evidence.

Budgets: 128 and 256 windows, hence exactly 512/1,024 token occurrences and 384/768 adjacent word pairs. For each family and budget draw 32 samples of windows without replacement within each sample. Reuse can occur across samples. RNG seeded('E015-sample-v1', family fingerprint, budget, sample index 0..31); use Python sample over the candidate index list, sort selected indices for source-order accumulation. Fingerprint is SHA-256 of canonical compact JSON containing each candidate's source segment ID, group ID, start token offset and original token strings (native) or E013 record IDs (historical). Exclude view labels/representations so identical source inputs yield identical draws. Pin exact serialization in code before running.

Shared family samples have exactly the same source word occurrences at all paired levels/units. Across manuscripts the samples share nominal counts only, not content, alphabet size, genre, selection criteria, true glyph counts or independent information. No equal historical representativeness or causal matching claim.

## Registered diagnostics and reference

For every sample/representation save total/mean units per word, distinct whole-token fraction, unigram unit entropy, and conditional entropy of within-token adjacent units using their actual predecessor marginal. Preserve sufficient counts; whole-token identity uses original source spelling and must be invariant under reversible unit conversion. No artificial within-token pairs across words.

Also save raw MI between final unit of a word and initial unit of the next, using only the three boundaries inside each selected four-word window. For each sample make 100 references by shuffling the right endpoint column separately within every selected window, with the same index permutations across every source/level/unit at that budget/sample: seeded('E015-right-edge-v1', budget, sample index, reference index 0..99). Corrected MI is raw minus mean reference MI. Record every raw/reference table or its canonical hash plus sufficient replay inputs, all MI values, reference SD and mean MC SE. No p-values or population confidence intervals. This reference disrupts some within-window positional/length association, and differing alphabets retain finite-sample limitations after correction.

Summarize each fixed configuration/budget over 32 samples by mean, minimum, maximum and linearly interpolated 2.5/97.5 percentiles. Save per-sample paired unit changes and paired historical expansion changes. For each native configuration versus each historical configuration, report native-minus-historical differences at matched budget/sample indices for corrected edge MI, within-token conditional entropy and distinct fraction. These indexed differences pair nominal designs, not matched linguistic content. Preserve all comparisons and directions, with no selected winner or multiplicity inference.

## Verification and decision

Scientific tests cover four-word partitioning, excluded tails/no-cross-run joins, missing support, reversible mark grouping including leading marks/combining-private-use cases, unit-versus-codepoint counting, correct pair-marginal entropy, deterministic/shared sampling, relabeling and token-identity invariance. Independently reconstruct family pools/samples/unit sequences, sufficient counts, all references and contrasts; verify source hashes and old seals. Alternative native conversion uses the E008 independent reference rules. No old result overwritten.

The result may show persistent differences, sensitivity or insufficient support. None rejects a language or abbreviation family. Use it to decide which joint structural mismatch deserves a constrained next experiment; do not add model flexibility simply because one measure differs. Publication requires a separate novelty/generalization assessment.

Expected local CPU several minutes plus independent replay, under roughly 150 MB outputs including compact table hashes/source references. Complete and checkpoint each configuration, with immutable partial outputs if interrupted. No GPU/Azure or new package/source download. Notify before running; finish report, inspected figure, seal, state and local commit before another study or budget stop.
