# E2290 | Can a tested conversion of the same words reproduce the difference between transcription systems?

Cycle 36 blocks 5–6. E2283 found positional information in Currier B exceeding an empirical A ceiling on shared lines in FSG, with weaker evidence in EVA. Separate significance tests do not establish a difference between readings. E2284's generic grouping did not resolve it. E2288 now supplies a style-blind, independently tested forward transcription rule. E2289 proves that even leaf-specific codes cannot reproduce every retained line. Test what the productive part actually explains about E2283.

## Admission and observations

One new producer and auditor pass each on the derived strict FSG and EVA archives, original TRAIN split, E007 derived TRAIN metadata and E005 folds. Identities, exact hashes, mask and prior exposures from E2283/E2288/E2289 apply. E2290_history_0 through _4 each returned UNKNOWN. Manual review reconciles E005/E007/E2235/E2261/E2262/E2265/E2283/E2284/E2288/E2289. No previous execution pass, raw transcription, image, protected material or external retrieval. Omit f111r.14 before projecting words, maintain separate EVA comparisons. The full comparison uses only the identical strict physical lines with equal numbers of retained words in all three readings and unanimous documented A or B page labels. Equal ranks may disagree physically.

Use the E2288 strict-majority substring-residual learner unchanged on the other four physical folds for each source-target combination, with no style labels. Convert all donor and held-out words with that fold's fixed map. Retain only ranks with known, nonerasing expansions for every source sign and at least two characters in FSG and actual EVA. Report retained coverage. Four arms on exactly the same ranks:

1. Original FSG signs.
2. Replace a sign by a distinct symbol for each of its expansion offsets, retaining its original identity at every position. This changes the geometry without merging any of these new symbols.
3. Assign each of these symbols its predicted EVA character using the fitted code. This preserves exact width and can merge distinct trace symbols.
4. Actual EVA at that rank.

Stratify *jointly* by original, converted and observed target width and by final retained word role. Within every cell the same A and B donor words and groups train all arms. Require two distinct physical donor groups and 20 donor tokens per style, all outside the held fold. Observing target width defines this comparison population. The study does not predict an unavailable width.

## Decision

Use both of E2283's position games. A target-style reader fitted only on donors guesses the position of a shown sign, either between two offered positions or among all positions. Compare that reader's held accuracy to the best empirical donor accuracy for the opposite style. This surplus is relative to the observed source distribution. Average cells by word counts within each physical group and groups equally. Directly subtract paired surpluses across arms, with all groups, each group omitted and 2,000 fixed-score paired group bootstrap draws, seed 2290000 for A and 2290001 for B. Preserve absolute reader and ceiling scores for every cell.

Primary target B. Report reverse A separately. Require eight groups and 300 held words. A converted explanation requires FSG minus actual above .015 in the full mean and each omission on both games, with both lower 95% endpoints positive. Require the same for FSG minus converted. Converted minus actual must stay within ±.02 on both games in the mean, every omission and both interval endpoints. A small matched gap requires this equivalence rule on FSG minus actual. Otherwise unresolved. Geometry and merger contrasts each need positive endpoints and a full/omission floor >.01 in both games. Report their signs as diagnostics. Require both EVA comparisons for a shared conclusion. No language or section-independent claim.

Three tests cover geometry, erasure, label merging, index decisions and support. Two full invented suites recovered the planted merger explanation and small matched identity gap. Local CPU under a minute per pass expected, ten-minute hard cap at a fold checkpoint, under 10 MiB results. Preserve partials and spent admissions.
