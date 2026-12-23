# Separate return propensity and conditional spelling identity

## Status and question

Qualification draft, no actual admissions or registration yet. The one candidate and recipe were fixed before E2227protected access in experiments/20261120_POST_RECALL_TRANSPORT_PRESELECTED_TRAIN.md. Decision and prior-answer reconciliation are in experiments/20261120_RETURN_HURDLE_DECISION.md. Exact statistical branches are in experiments/20261120_RETURN_HURDLE_ENDPOINTS.md. Validation words, counts and outcomes supply no feature or parameter selection.

Can an independently calibrated binary return decision improve unfamiliar-word forecasts while retaining useful spelling identities and jointly reproducing conditional recurrence? Positive mixtures raise BASE return propensity whenever donors exist. The proposed log-odds gate can raise or lower it. E2225/E2226TRAIN motivate the change. E1533depletion and E2220stock-membership offsets test different events. E2221automatic mixture extensions remain parked. This is a newly documented conditional factorization, with the old priors, stocks, class offsets and mixture weights fixed.

## Sources and preserved custody

New source purposes under existing routine TRAIN authority, one producer and one auditor each after the new freeze.

- results/E2225/producer.json.gz SHA e34ff8be5e1be621e0097e9e6b0e6377a7fe8a9b8ddb30b83ed29d100dd7d4b4, native TRAIN frames, fitting metadata, class calibration and old mixture definitions.
- results/E2225/producer_model_tables.json.gz SHA39e8d2850d559d0633f7eaf8efc545074baaf97c1d4db67aeea9619b47115faf, native prior and fitting-stock definitions.

Preserve original native block SHA213d738fcb1f77a44bde84b0ce99f66daaaa08c7219c1b7675ba66613c42efa2, source aliases and native frame/stock/model hashes. The historical blocks of the composite containers are excluded from analysis. Original source bodies, dictionaries, generation sidecars, raw transcription, images, external sources and all protected data receive zero new admissions. All completed exact E2225/E2226/E2227passes and their closures stay unchanged. This protocol covers new uses of current derived TRAIN outputs.

Literal histories20261120_RETURN_HURDLE_META_source_history.json and20261120_RETURN_HURDLE_TABLE_source_history.json are UNKNOWN. Manual source ancestry, old purpose and closure reconciliation is recorded in20261120_RETURN_HURDLE_HISTORY_REVIEW_NOTE.json. Index absence establishes no first use or independence. Retain43ZL/45ITphysical groups,682/1575records,5000/12676retained tail words, all original characters, uncertainty, source word indices, folds, first-word omissions and separate witnesses. Static split/fold metadata are frozen. Original full TRAIN is extensively adapted.

## Complete laws and information budget

Use original three-fold P2/EOS priors and stocks, next reserve fold and held fold. Reconstruct and compare original priors and training input hashes. Preserve original vocabulary-class offset and EXACT/SUBSTITUTION mixture weights. Every law has the same supplied EVAalphabet, widths/counts/layout and fitting-stock information. Rows have strength20, reset context per record and update after the accepted whole word plus EOS. All retained actual words update prediction state. Each generator has its own generated rows and512-retained-address complete-word memory, with within-record separators and page resets.

Given width L and stock class C, B is the unique same-width words in earlier retained memory within C. Compute pre-target BASE probability q of B conditional on C and L. Fit one fixed-slope log-odds intercept per class/fold/view,20new values. Adjusted return probability is logistic(logit(q)+d). Forced0/1events retain their branch. Draw C with the original calibrated BASE class mass. Draw return/new with the adjusted event mass. Draw a spelling within that event from either BASE or original SUBSTITUTION. Complete probability is the product of those three terms.

BASE,EXACT,SUBSTITUTION,HURDLE_FRESH,HURDLE_SUBSTITUTION_IDENTITY receive complete observed-word forecasts. The two new laws share their return decision. HURDLE_FRESHat d0equals BASE. HURDLE_SUBat d0shares BASE return propensity and retains SUBconditional identity. The original conditional densities are preserved exactly within each event. Class masses and shared event probabilities are equal at a shared pre-target history. Independent generated histories can change their later marginal class and return frequencies, so joint generation remains necessary. Parameters reflect computational stock classes and supply no recovered writer's lexicon.

## Reserve fitting and numerical rules

Use only the original next reserve fold. Each actual event has weight1/all retained words in its physical reserve group, following E2220finite-offset calibration. Add two fixed weight1pseudo-events at q.5with opposed0/1labels for each class. Preserve their scale. The old mixture MAP weights used1000/group and remain unchanged. Record actual informative, deterministic and return counts and total class weights.

Reuse the finite-offset solver with expanding symmetric brackets up to20doublings and80bisection steps. Global reserve support200words/6groups. Pseudo-events ensure a finite symmetric prior even in a class with zero informative actual events, which is reported explicitly. Unidentified/unbracketed fits or failed support yield UNASSESSABLE. No query fitting, alternate slope, pseudo-event strength, rate/window/edit-radius or threshold grid.

Handle zero log masses with null serialization. Use stable log-sum/complement algebra. Unknown-class positive complements reuse the qualified excluded-stock recursion. Familiar-class complements can be positively summed over the finite stock. Conditional SUBsampling chooses channels by their posterior mass in the selected event. After128rejected conditional proposals, switch to an exact positive-complement or finite-edge sampler, retaining duplicate edge multiplicity. Rejected proposals never update rows or memory. No rare-event clipping or absorbing rejection failure.

Producer uses factored/backward spelling rows. Auditor uses Counter updates and forward masses with LiteralMemory. Fitting matrices, stock and old densities are checked against source definitions, including every inherited unfamiliar BASE and relative EXACT/SUBscore. All reserve fits are sealed before held-word forecasts. Auditor compares that seal before held analysis. Global arrays and fitted packet are checked unchanged after generation.

## Endpoints and interpretation

The primary contrast is HURDLE_SUBminus SUBSTITUTION on UNFAMILIAR word log forecasts. Both witnesses must be POSITIVE under .02bits/word,95%fixed-fit physical-group bootstrap ranges and all deletions. Predictive retention also requires HURDLE_SUBminus BASE on FULL to be POSITIVE under .01bits/word in both. FULLagainst original SUBSTITUTION remains visible, with no FULLdominance inference from an unfamiliar-only gain.

Five fixed contrasts and all three forecast panels follow the endpoint document. Each panel needs150words/20groups. Use original equal-group estimates and2000bootstrap draws, seed2228100+100000*view_index+100*panel_index+contrast_index, panelsFULL/UNFAMILIAR/FAMILIAR and contrasts in code order. Companions supply no favorable-model choice or family-wide error guarantee.

Generate BASEand both new laws in19own-history cohorts per original group. Seeds222800000+100000*view_index+1000*sorted_group_index+100*generator_index+draw. Old EXACT/SUBjoint failures remain authored references. Joint support and metrics reuse E2221, including200records/20groups/20groups with within and adjacent opportunities. Original widths/counts and pair opportunities are integrity equalities. Equal-group rates must lie within all19cohort extrema and meet mean margins.02unfamiliar fraction,.002within-record exact pairs,.005one-codepoint-relative pairs,.002adjacent exact pairs. Supplied mean width is an integrity check.

Primary positive plus FULL BASEgain and all joint checks in both witnesses gives UNFAMILIAR_REPAIR_PREDICTIVE_AND_CONDITIONAL_JOINT. A joint failure gives UNFAMILIAR_REPAIR_PREDICTIVE_ONLY. Primary positive with FULL BASEgain open/adverse gives UNFAMILIAR_REPAIR_FULL_BASE_GAIN_OPEN_OR_LOSS. Both primary NEGATIVE gives EVENT_REFACTORING_WORSE_UNFAMILIAR. Both EQUIVALENT gives EVENT_REFACTORING_WITHIN_UNFAMILIAR_MARGIN. Others OPEN_OR_MIXED_EVENT_REFACTORING. Support or reserve failures remain their UNASSESSABLE status.

The new law adds20event parameters and reuses fitted SUBidentity parameters. Fixed-fit intervals omit fitting/selection uncertainty, witnesses are correlated, upstream reading errors persist, and the corpus is heavily screened. This is a supplied-width conditional comparison. Original frequency-model findings and all prior generator failures remain valid reference evidence. No complete historical writer, physical alphabet, language or meaning follows from a score.

## Qualification, resources and closure

Cycle11block1preparation1 completed, block2preparation2 must execute or park. Initial96finite cases/1152paired samples/12000forced exact fallback draws pass with maximum6.661e-16. Opposed teachers fit+1.529043/−2.320318. Existing84regressions pass. New owned-input benchmarks cover reserve fitting, five forecasts, all three samplers and conservation in both implementations. Paired offsets/scores differ by at most4.547e-13and all generated hashes/moments agree. Benchmarks predict conservative2492.847/3709.885seconds for native phases against6000. Rare long-word tests, all outcome branches, source and dispatch guards, complete original-volume owned delivery and independent new-output reconstruction are required before registration.

Limits6000seconds/768MiB per phase,64MiBnumeric,8MiBmodels,64MiBuncompressed generated sidecars,256MiBpackage and5MiBprogress. Full invented material has the original native record/word volume. Notify before long CPU runs with expected duration/storage/stop plan. Preserve every failure, original version and partial.

One bounded engineering revision is planned within preparation2. After actual freeze, one prospectively authorized purely technical recovery per failed TRAINphase may use at most one extra admission of each exact source, retain all failed versions, restore the same science and original limits, and qualify before retry. Changed hypotheses/cohorts/parameters or outcomes never qualify as recovery. One output-only recovery may use zero new source admissions. On completion retire unused recoveries and close actual source, native and verification passes plus automatic extensions. Pure helpers remain reusable in new documented scopes.

The third check reads only new outputs, recalculates the20event offsets from the emitted reserve events, reconstructs observed-score panels, forecast assessments, source/frame/fold accounting and all generated-text moments/hashes. Original source admissions0. Probability integration and existing inference primitives are explicitly reused. Full producer/auditor compare every generated string and forecast. No push, publication, contact, scheduling or cloud provisioning.

## Plain-language explanation

Training evidence suggests that the copying models sometimes assign too much chance to recent words. This study makes repetition a separate decision and preserves two competing spelling rules within the repeat and new-word alternatives. It checks proper word predictions and complete generated tails with their own histories. A useful result must retain uncertainty and the full comparison against the older copying model. The source material and many modeling decisions have extensive prior exposure. The full rehearsal may succeed or reveal a technical or support limit. Only then will the manuscript test be registered and executed, or parked with its limits preserved.
