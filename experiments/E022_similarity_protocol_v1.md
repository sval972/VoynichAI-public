# E022 protocol v1: neighboring similarity conditional on token edges and length

Frozen 2026-09-19 before computing support, synthetic outcomes or native outcomes. Follows [E021 decision](../reports/E021_EVIDENCE_SYNTHESIS_REPORT.md). Development research; no decipherment, new alphabet or novelty claim.

## Plain-language explanation

We will rearrange existing words while keeping the first symbol, last symbol and length at every position unchanged. Every neighboring ending/beginning pair, the page vocabulary and internal word spelling stay intact. If the original still has unusually similar neighbors, those preserved features alone are insufficient under this particular rearrangement model. A result cannot prove copying or meaning.

## Corpus and representations

Use exactly the six `tools/run_development_models.py:get_views()` native main-training views (IT/ZL crossed with strict, uncertain-join and uncertain-split). No held-out text, new corpus or fitted parameters. Retain source loci and physical folio groups. Include every nonempty token, every locus and only adjacent pairs inside each locus; never join lines. Use original EVA character units and the E008 source-specific fixed canonical STA mapping. STA codes are atomic units. Every conversion must round-trip. Identical IT policies are duplicated sensitivity records, not independent evidence.

## Conditional reference

Flatten positions in returned view/locus/token order. Every position has a role: singleton if its locus has one token, first, last, or interior. Strata keys are `(scope_id, role, exact_unit_length, first_unit, last_unit)` where scope FOLIO uses physical folio group, LOCUS uses `(folio_group,locus_id)`. Sort tuple keys lexicographically. Retain positions in original order inside each stratum.

A stratum is identity-mutable if it contains at least two distinct complete unit sequences. Draw a uniform permutation of donor occurrence indices within each mutable stratum; distinct occurrences of identical tokens remain separate donors. Immutable strata use identity assignments and consume no random draws. No replacement across strata. This preserves every position's endpoints, length and role, every folio's token multiset, all within-token counts and every original last-to-first boundary pair. LOCUS also preserves each locus's token inventory. It does not preserve other contextual or content features.

199 references, numbered 0..198, using Python Random SHA256-first16-byte-big-endian seed from UTF8 joined by `|`: `E022-donors-v1`, corpus fingerprint, scope, reference number. Fingerprint is SHA256 of canonical sorted-key compact JSON (ensure_ascii=False) of prepared record list containing locus_id, folio_group, surface tokens and unit arrays. No configuration-name seed component: identical prepared views share draws. Fisher-Yates via Python shuffle in sorted stratum order. Save all mutable donor indices little-endian uint32, hash each assignment, all group endpoint counts and changed-identity counts.

## Outcome and weighting

On each observed/reference adjacent pair compute Levenshtein edit distance over declared atomic units. Store three mutually linked endpoints: equality (distance 0), one-edit-only (distance exactly 1), near (distance <=1 = equality + one-edit-only). Distances >1 may be represented only as category 2, never as exact distance 2. Transposition is two edits. Primary endpoint is near; equality and one-edit-only are descriptive decomposition.

For every physical folio with at least one scored pair, compute endpoint count / that folio's pair count. Primary aggregate is the unweighted mean across all such folios, including immutable folios; secondary is pooled pair rate. Primary contrast = observed rate minus mean reference rate. Report full reference ranges, sample SD, Monte Carlo SE of reference mean, and `(1 + number(reference >= observed))/200` as a one-sided conditional rank diagnostic, not an automatic population p-value or a test that the manuscript is language. Also retain per-folio contrasts, actual pair/position counts and reference variance. No multiple-comparison significance claims; all 12 view/unit configurations and both scopes remain visible. Compare units/scopes cautiously because mutable support differs.

## Prospective support and stopping

An affected pair is one with at least one endpoint position in an identity-mutable stratum. This is an upper bound on endpoint change, not proof that its edit category can change. Save support before scoring native outcomes: total positions, strata, mutable strata/positions, pairs, affected pairs, and affected-pair counts per folio. A scope/configuration passes if affected pairs >=500 and at least ten folios each have >=20 affected pairs. No widening of keys, role removal, scope replacement or threshold lowering if it fails. Save inventory only for failed configurations. A zero reference variance must be explicitly labeled; no claim of informative negative evidence from immobility.

## Synthetic calibration, before native outcome scoring

32 artificial datasets: modes independent and copy, seeds 0..15 each. Each has eight independent group IDs, eight lines per group, eight positions per line. Eight complete forms `a00z,a01z,a02z,a03z,a10z,a11z,a12z,a13z` are represented as four atomic string units (digits are synthetic units only). All share edges and length. RNG seed SHA rule with `E022-synthetic-v1|mode|seed`. Independent draws are uniform over eight forms. Copy mode: first token uniform; each subsequent token copies previous with probability 0.5, otherwise uniform, reset at each line. Use the same strata/roles/references and outcomes; synthetic support minima do not apply. No source-language meaning implied.

For each scope, mean equal-group residual across 16 independent datasets must have absolute value <=0.02 for near and equality; across 16 copy datasets near mean must exceed +0.02 and equality mean +0.05. Every mode/scope must have at least one nonzero reference variance. These are frozen implementation/calibration checks, not a calibrated test size or general power guarantee. If any fails, retain all synthetic outcomes and native support inventories but do not score native outcomes; diagnose in a new version.

## Verification, runtime and artifacts

Meaningful unit tests cover edit categories against exhaustive short-string dynamic programming, atomic multi-character units, grouping/roles, immutable support, all permutation invariants and deterministic sampling. Independent full replay rebuilds training records with independent STA conversion, reconstructs strata/roles/support, replays donor permutations, verifies per-position/per-folio invariants, computes edit distances using dynamic programming, and regenerates all observed/reference group counts, rates and summaries. Chain all prior seals. Independent replay is separate code, not an independent research team.

Expected short CPU run: minutes, plus minutes of verification, tens to low hundreds of MB. No GPU/Azure/packages or overnight job. Save progress per configuration and all completed outputs; never replace partial or failed v1. If interrupted, preserve and resume only after verified completed-file reconciliation or use a new documented version. Complete report with plain-language explanation, useful figure, hash seal, live-state update and local commit before another experiment. Interpretation remains conditional on exchangeability, source/spacing/representation choices and adaptive development selection.
