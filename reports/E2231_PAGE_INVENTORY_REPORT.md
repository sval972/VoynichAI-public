# E2231 page inventories and record association

## Plain-language account

**Question.** The stronger recent models still produce too few closely related words in the same record. Does that shortfall arise from the words available on each page, or from which words share a record?

**Approach.** For both transcriptions, compare the actual text and all saved simulations with an exact reference that redistributes each page's complete collection of words among slots of the same word length. Keep repeated words, physical pages, record sizes and all original simulations. This supplies the actual page vocabulary, including the words being assessed.

**Findings.** For the primary H_FRESH model, the page-inventory contribution averages 6.875 and 4.512 missing related pairs per 1,000 opportunities in ZL and IT. Both satisfy the frozen positive-component rule. The remaining record-association contributions average 1.568 and 1.131. Their uncertainty ranges cross zero. The primary test comparing the two contributions is unresolved in both transcriptions. Page inventories therefore explain a measurable component of this model discrepancy. The study leaves their dominance and an additional record-association deficit uncertain.

**Limitations.** The complete page word collection is supplied to an optimistic conditional reference. An executable generator must learn or produce its word collections. Record association includes position preferences, familiarity clustering and lexical co-occurrence. The test measures unordered word pairs and supplies no causal writing process or word-sequence conclusion. Extensively reused training pages and related transcriptions limit generalization.

**Next step.** Check earlier mechanism results, then compare complete generators that share one-word information and differ in how long a vocabulary state persists. Include proper word prediction and the established joint generation checks in one package.

## Frozen method and scope

Protocol experiments/E2231_PAGE_INVENTORY_PROTOCOL.md and decision experiments/20261120_PAGE_BAG_DECISION.md govern. Freeze HEAD 9455cfed4fb55879e70b45836d480a5f52e3f6e8 with 531 unchanged bindings. One new producer and one auditor admission to the exact E2230 producer archive a76fca1e69c987348516f0c0b14790ffd6fa4aea0a8979f12eac465034cb5f5c consumed and closed. No original parent bodies, protected text, raw transcription, images or external source bodies were opened.

All 682 ZL and 1,575 IT retained records, 5,000/12,676 words, 43/45 physical groups, original source indices, omissions, uncertainty, folds and all 19 cohorts of BASE, HURDLE_FRESH and HURDLE_SUBSTITUTION_IDENTITY remain. There are 5,016 group/model/cohort entries. No new fitting, generation, word classes, units, seed selection or subgroup selection.

For each retained page and width, the exact expected near count is S*T/choose(N,2), where N counts occurrences, T counts distinct-spelling one-codepoint-related occurrence pairs in the complete page bag, and S counts same-width slot pairs sharing a record. Singleton and deterministic bins remain. Page and physical split-group scopes remain distinct. Nontrivial-bin counts are diagnostics and supply no full allocation-fiber mobility certificate.

For each group and model, O is observed related-pair count divided by the original all-pair denominator, G is the 19-cohort mean, EA and EG are the respective exact page-bag references. Inventory I=EA-EG, association A=(O-EA)-(G-EG), and raw gap D=O-G=I+A exactly with rational arithmetic. The primary is I-A for H_FRESH in both witnesses. This decomposes the original raw gap. E2230's class-standardized residual and all old E2228 adequacy verdicts retain their own definitions.

The new .002 practical margin, every fixed-fit group deletion above that margin, and positive lower endpoint of a 2,000-draw fixed-cohort group range are all required for POSITIVE. Negative and practical-equivalence branches are frozen symmetrically. PCG64 seeds 2231100 and 2331100 share draws across models and components. Support passes in all 43/45 groups, with 288/729 observed near-pair instances and 35/44 nontrivial groups. The ranges omit model fitting, cohort simulation and adaptive selection uncertainty. Component range endpoints need not add, while each exact group accounting identity does.

## Numerical results

All numbers below are per 1,000 original all-pair opportunities. Every law and component is included.

| View | Model | Component | Mean | Fixed-cohort group range | Group-deletion extrema | Frozen outcome |
|---|---|---|---|---|---|---|
| ZL_EVA | BASE | inventory | 6.054897 | [1.036799, 12.207751] | [4.277591, 6.982269] | POSITIVE |
| ZL_EVA | BASE | association | 1.414786 | [-0.813626, 3.982485] | [0.654557, 1.949724] | OPEN |
| ZL_EVA | BASE | dominance | 4.640111 | [-1.463881, 11.862499] | [2.327867, 5.547432] | OPEN |
| ZL_EVA | BASE | gap | 7.469682 | [2.538478, 13.310698] | [6.227315, 8.430740] | POSITIVE |
| ZL_EVA | HURDLE_FRESH | inventory | 6.874560 | [1.660015, 13.562581] | [5.088923, 7.821448] | POSITIVE |
| ZL_EVA | HURDLE_FRESH | association | 1.568405 | [-0.868154, 4.235413] | [0.788779, 2.218390] | OPEN |
| ZL_EVA | HURDLE_FRESH | dominance | 5.306156 | [-0.901370, 13.067810] | [2.870532, 6.302107] | OPEN |
| ZL_EVA | HURDLE_FRESH | gap | 8.442965 | [3.122310, 14.596299] | [6.821249, 9.427196] | POSITIVE |
| ZL_EVA | HURDLE_SUBSTITUTION_IDENTITY | inventory | 5.270842 | [0.179593, 11.631887] | [3.586258, 6.153439] | POSITIVE |
| ZL_EVA | HURDLE_SUBSTITUTION_IDENTITY | association | 0.992638 | [-1.229502, 3.400716] | [0.253203, 1.489678] | OPEN |
| ZL_EVA | HURDLE_SUBSTITUTION_IDENTITY | dominance | 4.278205 | [-1.944037, 11.855873] | [2.096580, 5.424344] | OPEN |
| ZL_EVA | HURDLE_SUBSTITUTION_IDENTITY | gap | 6.263480 | [1.183036, 12.067458] | [4.703793, 6.882535] | POSITIVE |
| IT_EVA | BASE | inventory | 4.709159 | [2.118779, 8.457926] | [3.301034, 4.976270] | POSITIVE |
| IT_EVA | BASE | association | 1.311488 | [-0.831580, 3.269222] | [0.973999, 1.826509] | OPEN |
| IT_EVA | BASE | dominance | 3.397671 | [-0.208994, 8.517976] | [1.481270, 3.832465] | OPEN |
| IT_EVA | BASE | gap | 6.020648 | [3.246889, 9.264559] | [5.120798, 6.585469] | POSITIVE |
| IT_EVA | HURDLE_FRESH | inventory | 4.512222 | [1.668607, 8.717309] | [2.940131, 4.755500] | POSITIVE |
| IT_EVA | HURDLE_FRESH | association | 1.131186 | [-1.184373, 3.110456] | [0.763228, 1.715109] | OPEN |
| IT_EVA | HURDLE_FRESH | dominance | 3.381036 | [-0.526035, 8.983388] | [1.225022, 3.875048] | OPEN |
| IT_EVA | HURDLE_FRESH | gap | 5.643408 | [2.774308, 9.016734] | [4.655240, 6.155759] | POSITIVE |
| IT_EVA | HURDLE_SUBSTITUTION_IDENTITY | inventory | 3.126071 | [0.457268, 6.953714] | [1.655385, 3.445168] | OPEN |
| IT_EVA | HURDLE_SUBSTITUTION_IDENTITY | association | 1.139388 | [-1.067099, 3.130559] | [0.835499, 1.668157] | OPEN |
| IT_EVA | HURDLE_SUBSTITUTION_IDENTITY | dominance | 1.986682 | [-1.759260, 7.234495] | [0.064795, 2.373018] | OPEN |
| IT_EVA | HURDLE_SUBSTITUTION_IDENTITY | gap | 4.265459 | [1.429388, 7.602412] | [3.245974, 4.801364] | POSITIVE |

H_FRESH dominance ranges are [-0.901370, 13.067810] ZL and [-0.526035, 8.983388] IT. Both cross zero. IT's minimum deletion is also below the 2-per-1,000 margin. Every law/view dominance result is OPEN. Root outcome **OPEN_OR_MIXED_PAGE_INVENTORY**.

All raw-gap companions remain POSITIVE at the new component criterion. Inventory is POSITIVE for BASE and H_FRESH in both views and H_SUB in ZL. H_SUB IT inventory is OPEN because its minimum deletion falls below the practical margin. All association companions are OPEN. OPEN supplies no equivalence conclusion.

The central H_FRESH inventory contributions are descriptively about 81% and 80% of the raw gap. The primary result leaves dominance unresolved. No language, meaning, complete production mechanism or certified intermediate breakthrough is established.

## Verification, resources and closure

Producer 17.042673 seconds, sampled peak 135,049,216 bytes. Auditor 77.071900 seconds, sampled peak 140,058,624 bytes. Maximum audit difference 3.469446951953614e-18. Independent reconstruction from new outputs passed in 22.634123 seconds, sampled peak 143,134,720 bytes, all 2,257 records, 17,676 words, 5,016 cohorts and 10,431 generated page entries. It uses a separate weighted-type graph and exact fractions, with the qualified linear group-inference primitive reused. Original source admissions during this reconstruction are zero.

The bound full-volume invented rehearsal, exhaustive allocation challenges, opposite planted worlds, degenerate cases, dispatcher checks and 84 regressions all passed before native registration. Native and full-owned failures zero, engineering revisions zero. The per-phase 1,200-second/384-MiB limits hold.

Producer e82f703deab22914131546f247c0edc7c6e8ff7e1a8ab58edb93bfed333b3cea, auditor 344072c936f11e9c274279f618c5906251dd702406ddbc148b6fb22c4db4db52, shared projection 821d77783ef100675261f137375d340a6febfa6bbe2d0b31c3265c644cf00a99.

All two actual source admissions are consumed and CLOSED. Unused technical/output recoveries retire. Current native/rehearsal/verifier entrypoints and automatic scope, reference, model, seed or cohort extensions close. Pure helpers can support genuinely new separately frozen purposes under applicable authority. Failed and negative historical results retain original scope.

Machine-readable numeric summary, closure, exposure and binding/source checks are under data/metadata/E2231_*.json. Cycle12 block4 completes the second substantive attribution package. Strategy proceeds to a bounded complete-mechanism decision check, with the physical route's concrete localization gap preserved. Goal ACTIVE. Latest measured weekly core 79% used and 21% remaining, five-hour core unavailable.
