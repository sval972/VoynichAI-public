# E1379 — Does predicting stripped cores improve literal word scores?

Cycle 61 block 4. Freeze before TRAIN and numeric archive passes.

## Decision

E1378 supplies the current core and finds neither fixed same-word edge tilt wins. Predict the literal word without its core or length. Test whether training the same stopped spelling model on cores helps beyond the core distribution induced by the raw model. E1112 strips only leading q and compares different edge channels. Here the optional leading q and final y are stripped together, and their entire conditional joint law is matched. This isolates the predictive consequence of the core representation. Park new odds tilts and new sources.

## Proper word laws

Use E1378's strict TRAIN tails, physical-group folds, original role and previous-y context. Train RAW exactly as E1378, on full words. Separately fit the same stopped order-two law on canonical cores from the eligible fitting words. Eligibility is the exact E1378 canonicalization and minimum two-glyph core. Score every literal target word, including excluded short or noncanonical forms.

For an admitted word w with canonical core c, let U(c) be the RAW probability sum of its four distinct edge forms. Let A be total RAW mass on admitted words, and H the stripped-core model's mass on canonical cores. CORE gives the word probability A times stripped probability(c)/H times RAW(w)/U(c). On other words CORE uses RAW unchanged. The four variants sum to the intended core probability, and the full CORE law sums to one. Both rivals use the same edge law given a core and neither receives the target core, length or eligibility as a predictor. The raw and core normalizers integrate over all possible lengths with finite-state absorption and a certified omitted mass at most 1e-12.

Primary is CORE minus RAW on eligible unfamiliar-core targets, using E1378's novelty and support gates. Equal physical-group bits per literal word and 2,000 paired group draws, seeds 1379000/1. CORE_ADVANTAGE requires means >.02 and both lower endpoints above zero. RAW_ADVANTAGE is its mirror. Otherwise UNRESOLVED. Report ALL words, eligible words, novelty and all exclusions. No generation, length cap as support, parameter tuning or rescoring alternate edge rules.

## Scope and verification

Read one corresponding E1378 numeric output and the two exact E1165 TRAIN frames once per phase. Verify the original identities, roles, eligibility, novelty and edge probabilities. Producer integrates finite-state reach probabilities forward, and auditor independently fits word counts and integrates terminal values backward. Check normalizer conservation and source-free geometric and brute-force fixtures, including a raw optional suffix. Cap each phase at 150 seconds and combined output at 16 MiB. Preserve original partials and retire unused slots after failure. No raw/protected text, image, external retrieval, page reading or old verifier replay.
