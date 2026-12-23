# E1378 — Do leading q and final y couple on an unfamiliar core?

Cycle 61 block 3. Freeze before TRAIN frame passes.

## Decision

Test within-word edge coupling versus independent edge attachment on literal unfamiliar cores. E1109 and E1112 concern a preceding word ending in y and a following word beginning with q. E1107 tests whole-word state prediction. This test supplies the current word's exact core and predicts the combination of its own two edge markers, while also accounting for the previous word's y flag. Park further shared edit-family variants and protected transport.

## Population and probabilities

Use E1165 strict TRAIN EVA and original group-excluded folds. Score noninitial words, with previous literal y, SECOND/INTERIOR/LAST role and the exact current core supplied. Strip at most one leading q and one final y. Admit only cores of at least two codepoints that neither begin with q nor end with y, so all four forms are distinct and reverse to that same core. Keep every excluded identity and reason. Fit the properly stopped E1112 smoothed second-order codepoint law on all literal fitting tail words, with role crossed with previous-y. The two-codepoint core is long enough that a second-order process's probability of the suffix depends on the common last two core glyphs, while the q prefix changes only earlier factors. The normalized four-form law therefore factors exactly for every admitted core.

Normalize the four literal forms, and use their marginal q and y probabilities for all rivals. INDEPENDENT multiplies the marginals. POSITIVE doubles the conditional odds ratio for joint presence, and NEGATIVE halves it. The unique four-cell law at those marginals and that odds ratio defines each rival. No target length or core generation claim. These are proper conditional probabilities of the two indicators. NOVEL means the exact stripped core is absent from all admitted fitting tails across roles. It is classified after scoring and no target edge flag is a predictor.

Before effects require 800 novel rows, 25 novel groups, at least 25 each of q-present and y-present, and at least ten joint-presence novel rows in six groups, per view. Otherwise report support only. Primary is NOVEL equal-group bits per eligible word, using 2,000 paired group draws and seeds 1378000/1. POSITIVE_WINS requires POSITIVE over INDEPENDENT and NEGATIVE both >.01 with positive lower bounds in both witnesses. Mirror for NEGATIVE_WINS. INDEPENDENT_WINS requires both opposing tilts to lose by the same thresholds in both views. Otherwise UNRESOLVED. Report ALL as secondary, retain all outcomes and group signs, with ties within 1e-9 bits treated as ties. No fit of the odds ratios or further position variants.

## Access and verification

Two exact derived E1165 TRAIN frame passes per phase. Verify all source identities and role/previous-y construction, exact factorization of every background four-form law, and odds/marginal normalization. Producer uses monotone Decimal bisection, auditor the quadratic root with independent word counts and arithmetic. Source-free tests cover short/doubled-edge exclusions and exact made-up odds. Keep numeric flags and predictions without literal spellings. Cap phases at 90 seconds and combined output at 16 MiB. Preserve partials and retire unused passes on failure. No generation, old verifier replay, raw/protected data, images, external retrieval or page reading.
