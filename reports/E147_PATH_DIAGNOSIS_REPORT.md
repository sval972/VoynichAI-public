# E147: Near-empty output explains most observed edit cost

2026-10-02. [Protocol](../experiments/E147_path_diagnosis_protocol_v1.md), exhaustive controls, frozen paths, aggregates, summary, [verification](../results/E147/v1/validation.json).

## Observations

Across 23 development lines, the fixed paired model emits only 47 codepoints for 359 target codepoints. Its argmax paths contain 62 nonblank frames and 15 adjacent repeated-nonblank frames. Greedy collapse gives the exact identity 62-15=47 decoded labels. Every row permutation preserves argmax class counts, including blank/nonblank counts; ordering alone changes which repeated guesses collapse.

The 20 permutation controls emit 60-62 codepoints, median 62, versus original 47. The frozen length prediction passes. Even before considering character identity, original length differences require a summed lower bound of 312 edits. All optimal original edit alignments require 312 deletions, zero insertions and 17 substitutions, totaling the observed 329 errors. Thus length shortfall accounts for most edit cost in this narrow computational sense. Specific source-glyph deletions or a unique alignment are not certified.

These identities explain why scrambling can lower edit count without improving reading: it separates repeated nonblank guesses, increases output length and changes the guessed sequence. They do not identify which change caused every individual error difference, and no decomposition is promoted to a semantic reading. The original paths contain too few nonblank decisions to provide a useful transcript even if repetition collapse were removed.

## Correctness and implications

Twenty-eight fixtures and all 225 exhaustive tiny binary-sequence alignment pairs pass. A separate full-set operation-vector verifier checks marginal min/max ranges, avoiding arbitrary tie-selected edits. All 1,008 real frozen paths/ranges and 48 aggregates are reconstructed; 9,448 prior hashes pass. Ranges elsewhere are explicitly marginal: their separate extrema need not occur in one alignment. No final-form frequency or language statistic was produced.

The CTC pipeline is verified, but its small linear image model has failed useful ordered recognition. This one-page control does not refute CTC, modern handwriting recognition or any Voynich hypothesis. More iterations or a lucky edit threshold on the same columns would not certify reading. A better data/capacity strategy and stronger positive controls are needed. No model refit, source/native access, GPU or Azure occurred; final26native test remains closed.

Next preserve these findings in a new internal methods edition, credit the original CTC method and define the next recognition-data gate. [Next design](../experiments/E148_design_brief.md).

## Plain-language explanation

The practice model is mostly silent. It outputs 47 characters where the supplied answers contain 359. That shortage alone creates most of its errors.

Its decoder also merges repeated guesses. Scrambling the feature order separates some repeats, so it outputs a few more characters and can score slightly better even though the order is wrong. This is a concrete reason a small score improvement should not be called reading.

We now have a verified diagnosis rather than a vague failure. Next we will document it, then choose better data and model capacity with fixed controls. Nothing here translates Voynich or proves a language.
