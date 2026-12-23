# E181: Source-free page-allocation count scoring and confounding controls

Register before computing numerical outcomes. The [proposal](E181_design_brief.md) follows E180 without changing its fixed predictor or outcomes. No manuscript archive, image, language corpus or held-out text enters. All words below are invented opaque strings.

## Fixed layout, cases and model

Five cases, each12slots in four pages of three slots. Allfold=0. Cases1–4 have two physical groups, pages0/1 versus2/3; case5 has one page per physical group. Case1 leaf-only: six a then six b. Case2 page-local: aaa, bbb, aaa, bbb. Case3 balanced: aba, bab, aba, bab. Case4 mixed supplied lengths: [a,cc,b], [a,dd,b], [a,cc,b], [a,dd,b]. Case5 uses case1words but four separate single-page physical groups. Base probability1/2 for every word within each supplied length; alpha20 unchanged. For same-length cases vocabularya/b; mixed case length1a/b and length2cc/dd.

Compute page loss from exact word counts using established rising-factor identity. Production scorer precomputes bounded per-word count factors with compensated sums and stable log1p, no fitting, future-count use in a sequential predictor, or change to E179's formula. Count products reconstruct a complete realized sequence's probability; the observed multiset is conditioned on only for the allocation test, not used to fit its base.

## Exact allocation contracts

Two declared scopes: physical-group×literal-length or development-fold×literal-length. Slots retain page, group, fold and length. Every donor index is used exactly once and belongs to the destination's permitted stratum. Repeated identical words yield one unique allocation each, not duplicate-heavy enumeration. Exact binary enumerator is qualification-only, capped10,000allocations; future multiword native shuffles use complete index permutations instead.

All5,062unique allocations are enumerated and saved: global924per same-lengthcase, mixed420; physical1/400/400/144/1respectively. Independently reconstruct assignments from binary word-position combinations, exact rational page products, sequential pre-update histories, page/group/pooled scores and all tails. Score tolerance1e-10. Conditional exact tail is fraction of unique permitted allocations with primary equal-group bits/character<=observed+1e-12; exact rational joint-probability order must agree because group character counts are equal within each generated case. No Monte Carlo p-values in E181.

Additionally enumerate every possible generated token choice on each fixed supplied-length layout (2^12percase,20,480sequences total); exact rational sum must equal1, approximate whole-sequence mass error<=1e-12, and count/sequential loss agreement<=1e-10. No observed count is held fixed for this normalization check.

## Frozen predictions and limitations

All numerical/scientific tests pass. Leaf-only case: broad-fold tail<.05 while within-group tail=1, demonstrating that broad redistribution can detect group differences without a within-group page contrast. Page-local case: within-group tail<.05. Balanced case: within-group tail=1. Single-page-group case: within-group tail=1. No inference about semantic causes, handwriting or historical copying follows even when a generated tail is small.

Eleven scientific fixtures include 2,048-token and rare2^-9000factor consistency, exact normalization, donor conservation, consistency/invalid-scope checks and unchanged inputs. Complete generated slots/allocations/normalization ledger retained; verifier does not import production allocation/scoring code. Re-run E17913fixtures too (24total). Guard every20seconds; expected CPU1–5minutes/under10MB, flush after each case. Notify before launch. No GPU/Azure/publication/contact. Preserve failed cases and all old seals. Report includes plain-language interpretation before a separately registered native TRAIN allocation study.
