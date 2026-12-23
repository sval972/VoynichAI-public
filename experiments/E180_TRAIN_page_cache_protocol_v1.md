# E180: Frozen prequential vocabulary persistence on the E006 TRAIN archive

## Question and preservation

Does the E179-qualified alpha20 unbounded page count cache improve fixed M2P out-of-fold prediction loss on the existing main-TRAIN development archive? This is adaptive development following E006, not untouched confirmation. Register this protocol, code, inputs and predictions before cache scores. Training archive schema was inspected (two first M2P rows, fields/fold/page identifiers only); no cache loss or page aggregate was calculated. The original E006 labels, predictions, failures and lexical-mixture comparison remain sealed.

## Fixed permitted inputs

Read only six results/E006/v1/{ZL,IT}_{strict-v1,uncertain-split-v1,uncertain-join-v1}/token_predictions.csv.gz archives, their saved results.json and folio_scores.csv, E005 development-fold metadata and folio_split.json assignments. Do not load the global processed/raw corpus, image sources, CAL/FINAL/nativevalidation/test/unselected/author-test text. Assignment metadata contains no manuscript strings. Validate every archive row belongs to main train and its original fold; all four E006 model records must agree on literal token/locus/index/length/novelty metadata. Neither fitting counts nor held-out text are newly parsed. E006 independently verified normalized M2P is the fixed q0(w|supplied literal length), constant for each word within its fold/view. Separate witnesses and policies; no alphabet, boundary, tokenization, feature or fold changes.

## Fixed model and observation sequence

Exactly one new model: M2P_PAGECACHE with concentration20. Retain M2P and M2P_LEX reference scores from their original archives, no fitting or winner selection. For each view, page is the literal locus prefix before the first dot (e.g. f102r1); physical-folio group remains the supplied group and both sides remain in the same development fold. A page/context has one fold and physical group. Count by (page, literal token length); never carry counts across pages, folds or witnesses.

Canonical observation order is the existing E006 archive's M2P row order, not a newly inferred historical reading order. Loci and token indices must be contiguous in that archived order; no duplicate page/locus/index keys or silent reordering. Score current word BEFORE updating its page-length bucket with its fixed archived M2P bits. Supplied token lengths and boundaries are conditioned on, not predicted. Earlier words from the same excluded development page are conditional context observations only; they never fit a global base or contaminate another page. This is a prequential conditional predictor, distinct from a reader requiring an entirely unseen page with no previous words.

Save every literal word, original identifiers/fold/length/novelty, base/LEX/cache bits, prior count/bucket size, cache weight and whether the current word appeared earlier on that page. Preserve full endpoint counts and mid-page serialized continuations for every page. State is bounded by E179 contracts; every admitted row must finish, without dropped failures.

## Summaries and predictions

Primary for each view: physical-folio mean bits per character, identical group denominator and weighting to E006; secondary pooled bits/characters. Retain page/group/fold scores and counts, including every sign. Compare M2P minus PAGECACHE and M2P_LEX minus PAGECACHE. All six view rows remain, while identical IT uncertainty views are explicitly non-independent. Register prediction: PAGECACHE improves primary loss over M2P in every view (all six >0); separately report whether it beats the fixed global lexical mixture in every view. Neither success criterion licenses a semantic or historical claim.

Descriptive subgroup breakdown: previously seen on current page vs new-to-current-page, crossed with original known/novel-to-global-fit and missing-length metadata. First occurrence can only pay a length-bucket dilution penalty; repeats can benefit. No subgroup significance tests or outcome-selected categories.

For each contrast/view, 2,000 whole-physical-folio resamples of fixed score differences; deterministic seed first128SHA256bits of E180-bootstrap-v1|view_fingerprint|baseline|candidate. Quantiles linearly interpolate at (n-1)*p. Conditional resampling ranges do not refit a model or account for adaptive development, shared fold fits or related scribes; no population p-values/confidence claims. No alpha/window/decay/order search after outcomes.

## Order limitation and independent verification

E179 exchangeability applies because q0 is fixed within page/fold/view: total PAGECACHE loss depends on word counts by supplied length, not adjacency or interleaving. Independent verifier reconstructs per-prefix scores from raw admitted history and complete page count-product losses, verifying agreement within1e-10. Reverse each page's token list as a mathematical control; total agrees within1e-10, while prior-event histories may differ. This control cannot establish reading direction and is not a second fitted model.

Reconstruct original M2P/LEX folio and overall scores within1e-10, every new token output, page/group/fold/subgroup summary, serialization, both2,000-draw ranges and every prediction. Scientific fixture tests include split/fold leakage rejection, malformed/missing model rows, mismatched labels, token-index/locus continuity, per-page/witness isolation, fixed-base consistency, pre-update timing and reset/serialization. Verify all earlier seals before and after; keep original exposure log and original E007 unsupported causal contrasts.

Expected CPU1–5minutes including verification, under20MB. Checkpoint and flush perview, guard Windows storage every20seconds. Notify before launch; stop immediately on recurring hardware/storage errors. No GPU/Azure resources. Report every view/failed prediction with a plain-language section and commit locally. Better loss describes vocabulary persistence conditional on the supplied representation, not meanings, botany, Hebrew evidence or a decipherment.
