# E1376 — Can a shared family predict literal unfamiliar spellings?

Cycle 61 block 1. Freeze before opening the two TRAIN frames.

## Decision

E1371's shared-family score hides unfamiliar spellings. Test whether a line-shared family gains when those words must be predicted literally. E1159 uses previous actual page words as edit donors. E1112 studies a specific prefix law. E1371 uses a finite projected vocabulary. Here the family is latent, built only from fitting groups, and can emit an unseen form without using any actual target-line inventory. Park physical acquisition and more projected pair tuning.

## Frozen laws

Keep E1165 strict TRAIN EVA and the original group-excluded folds. Drop the first word and supply the tail word count. Score all literal remaining words in order, including unfamiliar spellings and their complete lengths. Background B is E1112's properly stopped, smoothed second-order unit model fitted on off-fold tail words as one role, using E1124's fixed basic EVA alphabet. Use the empirical tail-token frequency law π on off-fold anchor words. The family kernel T(a,w) stays at a with probability 1/2 and otherwise substitutes one position chosen uniformly and one distinct glyph chosen uniformly over the full alphabet. Every such outcome is allowed, including unseen fitting types. Define μ(w) by averaging T over π.

EDIT shares one anchor across a line. Its slot law is 3B/4 + T(a,w)/4. EXACT shares a word drawn from μ and replaces the family kernel with the point mass at that word. REDRAW draws independently from Q = 3B/4 + μ/4. All individual word marginals equal Q, and full support comes from B. The laws are exchangeable, but compute proper incremental predictions from earlier tail words only. Score both ALL slots and NOVEL slots, the latter classified after scoring using absence from the off-fold anchor vocabulary. No known mask is supplied, and NOVEL is not a separately normalized word law.

Before scoring require at least 800 novel tokens across at least 25 groups in each witness. Use equal-group bits per literal token and 2,000 paired group draws, seeds 1376000/1. EDIT_TRANSPORTS requires EDIT over both REDRAW and EXACT to exceed .01 bits with positive lower bounds in both views and both ALL and NOVEL. Otherwise UNRESOLVED. Report all contrasts, including EXACT over REDRAW. No tune or fallback change. Positive evidence would concern prediction of literal spellings, without identifying a language or calibrating generated recurrence.

## Verification and scope

One verified pass per phase on each exact E1165 frame. Verify all identities, fold isolation, and the exact background counts. Compute candidate emissions by inverse lookup in production and forward masked index in audit. Independently check sparse incremental likelihoods against a posterior calculation over the active anchors. Verify finite kernel normalization, marginal equality and literal unseen scoring on invented examples. Handle summary sign counts within 1e-9 bits per word as numerical ties. Retain numeric results and source identities, no literal word outputs. Cap phases at 90 seconds and combined output at 16 MiB. No old verifier replay, raw/protected text, external retrieval, images, page reading or generation. Preserve failures and retire unused passes.
