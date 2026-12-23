# E004a: published historical-control entropy replication

Frozen 2026-09-19 before local entropy computation. This is the first bounded stage of E004, not the full matched-corpus experiment. Expected values in the reference CSV are visible replication targets, not blinded outcomes.

## Target and inputs

Independently reproduce the character-statistics columns for Casebook_norm and Casebook_diplomatic in Lindemann and Bowern's accompanying repository, pinned commit decc4caaa6515b86e42a219d1da8d81114736f2e. The selected manifest records raw bytes, Git blob identity and SHA-256. Both exported Casebook files have identical Git blobs to their R-code/cleaned counterparts. Preserve these files; do not rerun or modify upstream cleaning. This stage tests cleaned-export-to-statistic reproducibility, not original-source transcription or cleaning validity.

Sources: https://github.com/chirila/Voynich-public ; paper https://arxiv.org/abs/2010.14697 ; character-count API https://search.r-project.org/CRAN/refmans/stringdist/html/qgrams.html . Upstream code is inspected but not executed. Public availability does not establish redistribution rights; raw reference code/text stays in the ignored local cache.

## Fixed implementation

Decode UTF-8 without Unicode normalization, lowercasing, or removal of combining marks. Require exactly one nonempty text line terminated by one LF (optional preceding CR), and reject embedded newlines, tabs, hash comment characters and ASCII quotes. These guards restrict our reader to the inspected single-line files and avoid claiming general equivalence to R scan. Strip only that line terminator. Retain spaces, digits, punctuation and combining codepoints present in the cleaned exports. ASCII space is one counted symbol; because no literal hash is present, relabeling space to hash as in the reference has identical entropy.

Count overlapping within-document Unicode-codepoint n-grams of orders 1, 2 and 3, without padding, sentence boundaries or a circular wrap. For each n, use its own N-n+1 denominator. Calculate plugin H1, H2 and H3 in bits, h0=log2(observed alphabet size), h2=H2-H1 and h3=H3-H2. Report these alongside codepoint count and alphabet size. These finite-sample entropy differences are the reference convention; they are not exactly the empirical conditional entropy computed with the context marginal from the same bigram sample. Compute that latter quantity as a separately labeled diagnostic, never substitute it into the replication target.

Primary acceptance: both integer counts agree exactly and all six entropy columns agree within absolute 1e-10 bits with the published CSV. Report each expected value, observed value and difference, including failures. No fitting or tuning. If a mismatch occurs, preserve v1 and investigate in a new version. Tests must include hand-calculated tiny sequences, combining codepoints, spaces and bijective relabeling; explicitly test the finite-sample distinction on 'ab' (H2-H1=-1 while paired-context conditional entropy=0).

## Interpretation and scope

No Voynich text is read in this stage, no holdout is opened and no language ranking is made. The two Casebook representations are correlated views, not two independent controls or a causal abbreviation experiment. Record their h2 difference descriptively only. Do not compare its raw magnitude with the earlier E002 within-token entropy: units, boundaries, corpus size and inclusion rules differ.

Save protocol/code/input hashes and immutable results under results/E004a/v1. Budget: seconds of CPU, no GPU/cloud. Subsequent E004b requires a new prospective matched-size/representation protocol, more documented historical sources, bounded cipher/generator controls, and simultaneous structural targets. Success here licenses that development, not rejection of any historical encoding family.
