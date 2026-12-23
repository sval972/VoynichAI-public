# E088 — Known-key domain transfer and order references, v1

Registered 2026-09-27 before new model fitting or reserved-source tokenization. Known supplied language and identity key only; native holdouts remain closed. E087 calibration groups stay unused. This is adaptive methods development, not a confirmatory Voynich language test.

## Fixed models

For LA and EN compare two independent20,000-word fitting selections: NEW is the first20,000 eligible E087 fitting words in original source order; BIBLE is the unchanged E07820,000-word selection for LA_EXPANDED or EN_LETTERS. Preserve original view IDs and source spelling. No vocabulary merging, target insertion or spelling repair. Both models use unchanged E064 WordModel/decode: half-count unigram smoothing,20-count unigram backoff, exact-rational Viterbi and reverse-lexicographic optimal-path ties. All words in each fitting selection form its anagram dictionary. The artificial key is identity, so sorted target letters give the exact known-key bag; unknown-key recovery is deliberately absent.

Reset fitting context at source paragraph/verse, excluded-word gaps and after32 selected words. For biblical IDs use the original book/verse and integer word index to detect gaps; for E087 spans use ordinal word-span index including ineligible spans. All fitting selections, segment boundaries, model states and code hashes freeze before query tokenization. No alphabet-based filtering is added to the frozen biblical selection. Query views remain the E087 fixed views, with exclusions preserved.

## Reserved query selection

Use only E087 evaluation groups. Take first250 eligible words in source order from each of7 Latin books and first30 from each of65 English entries. If a group is short, retain its actual count and report shortage; never replace it. Empty groups remain reported. These unequal language budgets are deliberate group coverage, not grounds for comparing languages. Query selection is identical for both models. Stop scanning each group once its prefix quota is reached; parsing a reached paragraph exposes all its word spans, which must be logged even when the selected prefix ends earlier. No lexical summaries of unvisited paragraphs or calibration groups. No fitting/query group overlap.

Reset query context at paragraph, excluded-word gaps and every32 words. Retain candidate sets sorted lexically, or one UNK option if none. No candidate insertion based on truth. Report target-candidate coverage, bag hits, candidate multiplicities, correct/wrong/abstained unigram and contextual predictions, gains/regressions and all source-group summaries. Wrong singleton candidates remain errors. Aggregate denominators are selected eligible words; separately report reached-paragraph exclusions and prefix shortages. Source groups within one work are not independent language replicates.

## Destructive order references

Actual order is repetition0. Repetitions1..9 shuffle whole token records within each fixed query segment, preserving token ID, target and candidates together. Use random.Random(88000+100*language_index+repetition), language order LA then EN, one RNG traversing segments in source order. Identical orders apply to NEW/BIBLE. Preserve permutations. Unigram predictions must remain invariant by token ID. Report actual-order context gain beside reference minimum/median/maximum, and correct/wrong/abstained counts. No calibrated threshold, p-value or general rejection claim.

Predictions: NEW may improve target coverage and recovery relative to BIBLE, but first-prefix fitting can be narrow and false guesses may also increase. Context may help beyond frequency, without repairing missing true words. Actual-order gains may fail to beat shuffled references; retain such results. Do not tune parameters, normalization, query groups or lexicons using these outcomes.

## Verification and execution

Independent verifier reconstructs source selections, gap/length segments, fitting counts/transitions, count-vector candidates, exact-rational full-path decoding and every permutation/prediction. Check source-group isolation, model freeze before query exposure, fit/query IDs, fixtures for cap/gap/ties/UNK and prior seals. Preserve partial failures. CPU target5minutes total, hard10minutes per phase/verification; checkpoints per language/model/repetition. Storage<200MB. Notify user before running. No GPU/Azure. Plain-language report required.
