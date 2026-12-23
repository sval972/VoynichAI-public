# E030 protocol v1: positional support inventory

Frozen prospectively on 2026-09-20 after the user's return to High. Design basis: `experiments/E030_design_brief.md`; hypothesis H009. No new E030 native positional table has been inspected before this protocol. Main training data and previous literature/results have been heavily explored; this is descriptive development research, not independent confirmation.

## Question and predictions

Do symbol distributions justify a subsequent positional-allography study? The externally selected EVA r/m candidate is reported without assigning a sound or fitting a merge. A genuine word-final convention should remain visible away from line ends; line-ending embellishment can instead concentrate at the last token. Neither pattern alone proves that two signs encode one letter. No language, botanical, semantic, statistical-significance or causal claim is tested.

## Sources and frozen eligibility

Use the six existing ZL/IT x strict-v1/uncertain-split-v1/uncertain-join-v1 views, exactly `apply_policy` and E008's sealed converted-locus ledger. Join layout metadata only from training records in `data/processed/loci.jsonl`; validate `folio_split.json`, physical grouping and unique source/locus keys. Reconstruct each eligible token list and require exact equality to E008 records and reversible units/spans. Fail rather than silently drop a conversion error. No main validation/test summaries or feature calculations.

Existing policies require complete eligible P0/P1 prose loci with at least three tokens; retain that requirement. It excludes single-/two-token lines and uncertain/unreadable/linked/drawing-interrupted records according to the existing flags. Report all training eligibility decisions and reasons, including unknown readings. Do not remove an uncertain token and relabel the remaining ends. A locus endpoint is a transcription-supported line proxy, not new image verification. Single-unit **tokens** remain included and distinct from excluded single-token **lines**.

Use both EVA codepoints and E008 source-specific detailed STA units. STA's two-character identifiers count as one unit. Save every scoped map code even when unobserved; EVA inventory is the parser's 25 lowercase allowed characters (`abcdefghijklmnopqrstuvxyz`). Zero support yields null ratios, not zero probability. No additional glyph/unit normalization.

## Cohorts and complete output family

For each applicable view and both representations:

1. `native`: all existing eligible loci (six views).
2. `witness_matched`: ZL/IT intersection of locus IDs separately for each identical spacing policy (six views). Check physical-group equality. Differences combine readings/annotations, not independent witnesses.
3. `spacing_matched`: within each witness, intersection of uncertain-split and uncertain-join locus IDs (four views). This retains uncertain-space material eligible under both policies. Strict is not included in this cohort; its eligibility intentionally excludes uncertain gaps.

Total 16 view/cohort combinations x2 representations =32 configurations, even if some coincide. No outcome-selected subset. Preserve membership/exclusion counts and the exact source records needed to reconstruct every exception. Duplicate cohorts/IT policies are sensitivity views, never independent replicates.

## Positions, denominators and support

Word-unit roles partition occurrences into initial, interior, final, singleton. Final-event counts combine final+singleton, with non-singleton sensitivity separately available from cells. Token line roles are first, interior, last, only; only is structurally absent under the fixed native eligibility, but retained/tested in the schema. Paragraph cells are `marked_end` if the original explicit end flag exists, otherwise `unmarked_unknown`. Never infer a true paragraph interior or sense boundary.

For every configuration and inventory unit, output complete 4 x4 x2 role cells including zeros, occurrence counts, distinct surface-token types and physical folios. Types are exact original policy-EVA spellings in both representations, so support is comparable; unit position is representation-specific. Save per-unit/per-folio counts and all source sequences/coordinates to reconstruct nonfinal cases. Exclusions remain explicit rather than treated as absence.

Aggregate endpoints:

- Total occurrences N; final+singleton occurrences F; nonfinal N-F; P(final | unit)=F/N.
- P(unit | final)=F/T, where T is number of tokens in that configuration; background final fraction T/U, U total unit occurrences; enrichment (F/N)/(T/U).
- Final occurrences on last/only tokens L; P(line-final token | unit final)=L/F; background final-token opportunity fraction number of loci/T; ratio to that opportunity. This is descriptive concentration, not a causal estimate.
- Distinct surface types, final-support types, nonfinal-support types; total/final/nonfinal folio counts; maximum fraction of that unit's occurrences on one folio.
- Separate line-role summaries give the same final counts/proportions without pooling line ends. Complete paragraph/word-role cells support singleton and marked-end sensitivity; report these limitations.

Predeclared descriptive support: N>=50 occurrences, >=10 surface types, >=5 physical folios. These are practical reporting floors, not a power calculation or proof of a rule. Classify zero/low support as `insufficient_support`; otherwise nonfinal=0 as `no_observed_nonfinal`; otherwise F/N>=0.95 as `strong_final_preference`; otherwise F/N>background as `end_enriched`; remaining as `not_end_enriched`. Preserve all numerical rows regardless of classification. No p-values, confidence intervals, optimal cutoffs, pair search or multiple-testing discovery claims.

The preselected r/m summary for EVA reports occurrence and final-event counts by line role and paragraph-marker status, including singletons, and the m fraction within {r,m} final events. It is a descriptive candidate inventory, not phonetic/allographic validation. No Hebrew control corpus or H011 language ranking in E030.

## Correctness and preservation

Before native execution, meaningful synthetic fixtures must distinguish word-final from line-final, singleton from initial/final double counting, repeated-type from occurrence support, missing paragraph markers, absent units, an end-specific convention and a line-only convention. Test support thresholds and reject invalid inputs. Use already verified parsers/maps without modifying them.

Independent verification must reconstruct all aggregate counts from saved sequences using separate counting logic, check denominator/partition identities and all cohort memberships, replay eligibility against train-only source records, and cross-check E008 units/spans and physical group metadata. Verify prior report seals including LR001 without rerunning old mutation-prone verifiers. Save original tests/validation once; repeats do not overwrite them.

Run writes a fresh `results/E030/v1/` only, preserving partial failures and code/protocol hashes. No automatic rerun over existing data. Save a complete results table, source/eligibility/cohort ledgers, independent validation, accessible report and a useful static figure if warranted. Preserve the sealed E030 design brief and E029; new follow-up design gets a new file.

## Runtime and decision

Expected local CPU seconds to a few minutes, target <50 MB; no new packages, GPU or Azure. No long machine-bound training. If unexpected resource/time expansion is needed, stop and notify with revised bounds.

Stable, well-supported positional effects justify a separately frozen pair/context-support design. A line/spacing-only or sparse result changes that design or returns priority to E029; no relaxed thresholds to rescue a favorite symbol. E030 alone cannot establish allography, Hebrew, a plant name, exclusive use throughout the manuscript, or novelty. A later model must score normalized original strings, compete with alternatives and preserve development/confirmation distinctions.
