# Bounded candidate. Productive letters, complete boundaries and whole-word reinforcement

## Selected manuscript question and rival predictions

Can the stronger local productive-spelling information and whole-word reinforcement jointly explain the retained manuscript records once record extent and word counts are predicted?

Four fixed rivals use the same positive off-three-fold letter Q, learned boundary process and symmetric page traversal prior. ROW has page-adapted letter rows. LOCAL adds the existing short-source information. ROW_CACHE and LOCAL_CACHE add exact earlier complete word reinforcement while preserving their respective next-word first-character distributions. A uniform Beta(1,1)rate is integrated once per literal page, with no selected cache weight.

The combined candidate must beat ROW_CACHE, LOCAL and ROW on complete retained-record probability, and pass all joint generation checks in both witnesses. Positive single-component or subgroup scores cannot rescue it. Failed prediction, failed generation, mixed/support-limited and computationally censored outcomes remain distinct. Structural adequacy supplies a conditional production candidate with unknown meaning.

## Prior map and information change

E1124/1128/1129 already charge complete text, endings and count budgets. E1131 retains recurrence failure. E1159's first-matched copy/edit and E1165's paired/recombined complete-word kernels also charge first words/widths/counts and fail their criteria. E1133alpha20cache, E1483copy/edit, E1533depletion and E2195's parked ended-word apparatus remain closed.

E2202's short source law retains the source-unavailable unfamiliar-word cue. E2204's symmetric prior improves full conditional scores, while E2205 shows both new order mixtures remain jointly inadequate. The materially new premise is a strong adaptive letter/source base combined with first-matched word reinforcement under common complete boundary handling. It is a four-rival joint test, with all earlier negatives retained.

Predict all first-retained characters, word widths, counts, SPACE and record ending. Supply original page/record opportunities and roster minimum two retained words. Original first manuscript words remain omitted. Source code E1588.parse_records enforces original minimum three words, and the subsequent projection removes the first, establishing that retained minimum. No new physical segmentation or alphabet is asserted.

## Complete boundary process

Fit a positive three-category boundary hazard from other fitting folds, using emitted last-two-codepoint context and two declared roles FIRST_RETAINED and LATER. After a letter the categories are CONTINUE_LETTER,SPACE,END_RECORD. FIRST_RETAINED permits the first two, implementing the original minimum. LATER permits all three.

Use prior1 and the established strength20 hierarchical unigram/order1/order2 backoff separately by role. Fit only the same three folds as letter Q. End markers belong to the probability process and create no new manuscript glyph. At a word start emit a letter. After each letter, the common fixed hazard chooses continuation, SPACE or record end. A SPACE starts another nonempty word.

ROW and LOCAL supply the conditional letter distribution by masking SPACE out of their raw next-codepoint probabilities and renormalizing. Update their ordinary row/source-filter features on every observed/generated letter and forced SPACE. An END event resets record context, retains page rows and adds the completed nonterminal string to the last512-address source bank, with its original record barrier. Raw source-filter posteriors are deterministic features of the paid prefix. The new model claims no literal latent copying procedure for externally chosen boundaries.

The hazard is fixed after fitting. This avoids reinforcing an exit probability toward zero during an unusually long generated record. Finite contexts and positive SPACE/END hazards give almost-sure complete words/records. Prove this and the word-mixture normalization before data admission.

The END probability depends on emitted content. This preserves an opportunity for early word size and total count to associate, addressing E1163's known independence obstruction. The two role levels reflect the selected cohort and leave actual counts free.

## First-matched word reinforcement

Keep every earlier complete retained word on the literal page, including earlier completed words in the current record, with occurrence counts across all widths. At the next word, first draw its character from the same BASE first-character law. If this head has earlier donors, the cache branch selects an occurrence sharing that head, then emits its remaining characters and chooses SPACE/END using the common hazard conditioned on ending at that word. If no earlier donor has that head, the cache branch equals BASE.

For an available head, the cache word kernel is BASE_first(head) times count(word)/count(head) times the normalized common SPACE/END choice after that word. The fresh kernel is the complete BASE word-and-separator probability. Both are normalized and have exactly the same first-character marginal. The mixture rate w is Beta(1,1)once per page, integrated by the qualified polynomial method from boundary_preserving_edits.IntegratedRate, with an independent alternate integral. No length, donor, first word or query stock is supplied.

Update the whole-word bank only after the current word is scored/emitted. Preserve unsupported heads and unavailable words through BASE. On observed text, raw letter features are identical with and without the word cache, so the BASE word kernels can be reused while the integrated-rate calculation changes full probabilities. No arbitrary quarter-edit, depletion or new proposal operator.

## Symmetric complete-page prior

Use the existing equal forward/reverse traversal prior once per literal page for ALL four rivals. This retains E2204's stronger matched benchmark and its unresolved direction. For each direction, start empty page rows/source/word bank and integrate the cache rate through all its records. Average the two complete page probabilities, then sum page log densities in original physical groups. Preserve direction-specific records and totals. ROW's complete probability must be record-order invariant under its conditional-letter factorization and common fixed hazards.

Generation chooses the direction once per page before text, and w once per cache-model page. It receives record identities/opportunities, then generates its own extent, words and spelling. Restore original record identities for adjacency. Qualification must poison target spellings AND lengths without changing generated results.

## Primary and joint criteria to freeze after feasibility

Prospective full contrasts LOCAL_CACHE minus ROW_CACHE, LOCAL_CACHE minus LOCAL, and LOCAL_CACHE minus ROW must each exceed .005bits per original observed codepoint, with every-group-deletion>.005 and positive lower fixed2000-group range in BOTH witnesses. Charge END probabilities while retaining original observed codepoints, including SPACE, as denominator. Other fixed comparisons remain diagnostic. Require1000retained words/20physical groups per witness.

Generate19whole-corpus cohorts per model. Preserve the old six properties and margins from E2205, then add codepoints per record with mean-error margin2. The original input length becomes an assessed observable. Also assess the known pooled page-centered first-retained-word width versus total word-count correlation, using the E1163 definition. Adding the omitted first word to each retained count changes no centered correlation.

For the correlation, mean-error margin .05 is half E1163's original .10 obstruction margin. For every property require actual inside19cohort extrema and generated-mean error within its margin, in both witnesses. Seven ordinary metrics use equal physical-group weights. Correlation retains the old pooled within-page centering. A complete combined candidate requires all primary comparisons and all eight joint properties. No post-result margin, role, prior, cache-weight or sample rescue.

Extent/spacing success alone can follow from the common grammar. Exact/near recurrence, novelty, adjacency, count and early-width/count behavior still distinguish the rivals. A high score or adequate synthetic panel supplies no meaning.

## Inputs, readiness and stopping

Proposed exact source results/E2205/recovery_v1/producer.json.gz SHA f3dfefb9c2e7c555405448cc788a05efeadea0ae662ffd454318e0e472a30baf. Literal history data/metadata/20261119_COMPLETE_BOUNDARY_CACHE_source_history.json is UNKNOWN. Manually reconciled to E2205's successful recovery receipt/closure, preserved original failure and E2204/E2202/E2201/E2200/E2199/E008 ancestry.

One new producer/auditor admission only after readiness/registration/freeze. Whole prior generation/score JSON is decoded and unused as prediction features. Preserve all source-policy counts, original frames/indices/folds and uncertainty. No old source body, raw/protected/image/external access. Use the saved E2205 invented producer SHA64e2c065f5d411f7fa865d3f673c3cd735c912ea559efdbef58cd0968e4a6d04 with original invented layout for full rehearsal.

Preparation1 is a source-free mathematical/implementation feasibility block, at most20minutes CPU and16MiB artifacts. Reuse raw LOCAL count laws, categorical rows and Beta integration. Qualify prefix probabilities/feature updates, first matching, missing-head fallback, complete finite-page laws, latent-rate integration, actual-role/END paths, opposed rival predictions and no-query-length access.

Preparation2 is final full-size source schema, fits, scores, all generators/finalizers, independent complete word/accounting and selected-cohort replay, and84regressions. Expected phases10–20minutes, hard1500seconds/768MiB/8MiB main/4MiB tables/128MiB package. Record sampler caps65536nonterminal codepoints/16384words are computational censoring, never silent truncation or rejection/redraw. Preserve incomplete results honestly. One bounded purely technical recovery may repair schema/delivery/resource estimates within preparation, preserving scientific rules. Execute or park after two blocks. Register no experiment number or actual source admission in this decision packet.

## Lower-ranked alternatives

A fixed-N valid-spacing patch would retain the extent oracle while earlier complete-boundary models already show that proper stopping alone leaves recurrence low. Defer. A different physical/meaning panel or readable-source test needs a concrete new scoped observation. E2203 remains parked and old source/image budgets remain exact. Defer without blocking the selected source-free feasibility.

Next cycle preparation begins immediately. Official64%used36%remaining, GoalACTIVE toward1%. No certified intermediate breakthrough.

## Pre-registration shared-extent refinement during source-free feasibility

E1129's successful shared-extent comparison motivates a common group-level ending tendency in every rival. Add one END-odds multiplier lambda drawn from Gamma(shape2,rate1)once per original physical group. Conditional on lambda, preserve each fitted total word-ending chance SPACE+END and split it in odds lambda*H_END/H_SPACE. FIRST_RETAINED still forbids END. All four rivals share this nuisance prior, with no new fit or model-specific choice. Its inverse mean is1, so a constant-odds geometric count retains the original marginal mean while acquiring shared variation. Context dependence and the early-width/count test remain.

On observed text, the eligible SPACE/END factors depend only on the common fitted hazard, word-ending contexts and literal separators. They are identical in all four content models and both traversal directions. Integrate their product against the Gamma prior once per physical group, then replace the lambda1 factor already charged by each page score. This common correction cancels every rival ratio. Word-cache rate ratios are also unchanged. The complete density still pays for endings and shared extent. Generation draws lambda once per group before text, with a paired common draw across the four models for each cohort.

The conditional core and its original passed proof remain preserved as conditional_core_v1.py and qualification.json. The added ending integral qualifies separately in35cases with two variable transforms and installed NumPy quadrature, error1.421e-14, plus stopping-mass/first-marginal/cancellation checks. The initial integral helper requested unavailable SciPy. Its source/failure remain, and the replacement uses installed NumPy only. A misanchored append was corrected before execution, with its original edit snapshot preserved. The observed fixture count2 replaces an unused initial expected3, retaining the original helper source. No actual source was opened and no native outcome informed this refinement.

## Final full-size qualification fixture

The byte-preserved E2205 invented source has no jointly variable first-width/count pages. Build a separate explicitly invented stress variant for the final qualification, preserving IDs/folds/record totals and total word counts, adding within-page first-width/count variation, and recomputing its own fit metadata. Preserve the original copy, every edit and the new checksum. This qualifies the actual nonconstant correlation path without reading the proposed actual archive. No manuscript source is changed.
