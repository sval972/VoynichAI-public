# E031 protocol v1: support for a final-r/final-m context comparison

Prospectively frozen 2026-09-20, before any new base/context table. Based on the sealed E031 design brief and E030 result. This is a training-only readiness audit for H009, not an allography effect test, fitted decoder, language test, or independent confirmation. The r/m pair was selected from public literature before E030.

## Fixed observations

Reuse all 16 E030 view/cohort memberships and the exact six-view record ledger, hashes, source-specific E008 unit maps, and frozen physical-folio/development-fold metadata. No main validation/test text is opened for analysis; no new source or normalization. The E030 restriction to complete eligible prose loci with >=3 tokens remains. Witnesses and overlapping cohorts are not independent samples.

Candidate occurrences are original policy-EVA tokens whose literal last codepoint is r or m. Save every such occurrence with full token, source/view/locus/token coordinate, physical folio, fold, line role, paragraph marker, original STA units/spans. Define the surface base as the complete token minus that one final codepoint. It is not a linguistic stem. Empty bases (single-codepoint tokens) and first-token positions remain separately counted and preserved, but the primary comparison uses nonempty bases in **interior versus last-token positions**. No additional prefix deletion or other pair search.

## Representation readiness, not a symbol merge

For each source and observed base, mechanically construct base+r and base+m as **hypothetical spellings**, encode both using the pinned source-specific UnitMap, and verify exact decoding and span partition. These are transformation fixtures, not claims that both forms occur. An encoding failure stops interpretation; do not discard difficult forms.

Record each variant's terminal canonical unit, spelling and start offset. Define `standalone_compatible` only if both terminal units consist exactly of the final r or m codepoint and the preceding canonical unit lists agree. Analyze two predeclared panels: `ALL_EVA` (all comparison candidates) and `STA_STANDALONE` (only that compatible subset). The latter is a representation-support sensitivity, not an independently sampled corpus or proof of glyph identity. Preserve exclusions and every incompatible base.

## Conditioning scopes and support cells

Use four fixed scopes: BASE; BASE_FOLIO; BASE_PARAGRAPH; BASE_FOLIO_PARAGRAPH. Paragraph has exactly two values, explicitly marked end or unmarked/unknown, as in E030. Do not infer true paragraph interior or sense. Exact base fixes EVA length, so adding length would duplicate the same partition. Do not condition on the line-position outcome itself.

For each configuration (16 view/cohorts x2 panels x4 scopes =128), preserve all occupied strata and all four integer cell counts: interior-r, interior-m, last-r, last-m, including zeros. Record physical-folio/fold/base/type support and concentration. The same base can be distributed differently across folios; BASE_FOLIO therefore asks a narrower question than BASE.

Let nI and nL be position margins, nM and nR ending margins. Under fixed margins, possible last-m counts run from max(0,nM-nI) through min(nM,nL), inclusive. Save lower/upper bounds and the number of feasible tables; this is exact combinatorial support, not a fitted null or p-value. A stratum is `variable` iff upper>lower (both ending and position margins positive). Report separately whether all four observed cells are positive. Separation into opposite corners can have variable support even when two observed cells are zero; do not confuse complete-cell overlap with permutation mobility.

Summary denominators: all comparison candidates; panel-selected candidates; candidates in variable strata; each ending and each position within variable strata; number of variable strata, distinct bases, physical folios and represented development folds. Report fractions relative to panel and ALL_EVA candidate denominators. Include maximum contributing base, folio and stratum fractions among variable-stratum occurrences. Zero denominators produce null fractions. All strata, even failing gates, are retained.

## Frozen readiness gates

For each configuration, a practical development gate requires all of:

- >=100 occurrences in variable strata;
- >=5 distinct nonempty bases in those strata;
- >=10 physical folios represented there;
- >=20 occurrences of each ending and >=20 occurrences of each position there;
- >=3 of the five existing development folds individually having both endings and both positions among variable-stratum occurrences;
- no single base or physical folio contributing more than 50% of those occurrences.

These are conservative feasibility floors, not power calculations or significance thresholds. Print every component and raw support. Selecting strata using observed labels makes any later restricted comparison exploratory; future fitting/evaluation rules must be separately frozen and cannot use evaluation outcomes to select pairs/strata.

**Primary readiness decision:** BASE_FOLIO must pass in both ZL and IT strict witness-matched cohorts for ALL_EVA. A canonical standalone-unit model additionally requires both corresponding STA_STANDALONE gates. Other scopes/views diagnose sensitivity and cannot replace a failed primary gate after the fact. Passing authorizes designing a bounded subsequent model; it does not confirm r/m identity. Failing means insufficient support under this design, not no effect.

## Verification and preservation

Before native execution, synthetic fixtures must distinguish matching only across folios from within-folio support, opposite-corner separation from no possible variation, all-four-cell overlap, empty bases/first positions, repeated bases versus true base diversity, unknown paragraph markers, and compatibility changes under canonical unit encoding. Enumerate small fixed-margin tables independently to check bounds. Check gate boundaries and reject nontraining or malformed records.

Runner writes a fresh `results/E031/v1/` and saves protocol/code/input hashes before computation, full candidate and transformation ledgers, strata/membership ledgers and all128 summaries. No overwriting completed or partial runs. Independent verifier reconstructs candidates from E030 records with separate code, checks E030 r/m totals, transformation spans/round trips, all context cells and exact support, gates and decisions. Test logs/validation preserved on repeats. Verify prior seals without rerunning mutation-prone old verifiers.

Report all failures and exclusions, an accessible explanation and a useful figure if needed. No new model, conditional-effect estimate, significance test, image adjudication, mapping/sound assignment, or main-holdout computation. All exploratory conclusions remain conditional on the selected training subset and external clue.

## Runtime and next decision

Expected CPU seconds to a few minutes, target <25 MB; no GPU, new package or Azure. Notify before any unexpected long-running extension. If primary support passes, write a separately registered normalized original-string prediction design with equally flexible alternatives and protected model-selection rules. If it fails, preserve failure and decide between source/image adjudication and the deferred E029 question; no gate relaxation or broader pair search in E031.
