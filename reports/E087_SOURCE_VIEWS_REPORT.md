# E087 — Frozen source views and usage groups

Completed 2026-09-27, America/Chicago. No new native statistics or decoding result.

## Plain-language explanation

The new books are now divided into fitting material and reserved groups before measuring the reserved text. Whole Latin books and whole English plant entries stay together, reducing the chance that adjacent passages appear on both sides of a test.

There is enough fitting text for equal-sized experiments in Latin and English. The Hebrew introduction is much smaller, so we will not pad it or merge editions to make it look comparable. We also fixed how spelling and punctuation become words. Unusual letters stay visible as exclusions rather than being silently “corrected.”

This is preparation for a fairer test, not progress toward reading a particular Voynich sentence. Next we will give the decoder the correct artificial key and compare dictionaries trained on biblical versus new-source text. That isolates vocabulary and context failures before adding the harder problem of finding a key.

## Frozen design

[Protocol](../experiments/E087_source_views_protocol_v1.md) and group freeze precede feature extraction. Latin book1 remains documentary; books2–37 split into22 fitting,7 calibration and7 evaluation books by a source-ID hash rule. English326 herbal entries split into196/65/65 groups; the two previously inspected entries are forced into fitting. Hebrew44 introduction paragraphs are descriptive-only. Arabic remains deferred.

These are within-work structural groups, not independent authors, manuscripts or language replicates. Raw sources were parsed for E085/E086 documentary verification; the split protects prospective text features and model evaluation, not a claim that nobody or no parser has ever seen the source bytes.

New source-specific views use fixed alphabets and exact parsed-text character offsets. Original paragraphs and event ledgers link these back to raw bytes. Latin expands ae/oe ligatures; English retains its older normalization convention and excludes such unsupported letters. Neither folds accents, repairs spelling, joins line-broken words or merges j/i or u/v. Unsupported word spans and all delimiters remain stored.

| Fitting/descriptive source | Paragraphs | Word spans | Eligible words | Outside fixed alphabet |
|---|---:|---:|---:|---:|
| Latin fitting | 1,779 | 230,321 | 230,221 | 100 |
| English fitting | 807 | 75,636 | 75,618 | 18 |
| Hebrew descriptive | 44 | 2,041 | 2,041 | 0 |

All counts above concern fitting/descriptive data only. Calibration/evaluation have paragraph references but no token counts or lexical summaries. Latin/English pass the20,000-word fitting gate; Hebrew is not an eligible budget-matched benchmark. Adjacent-hyphen flags are retained (900/849/46 word spans respectively); these count literal adjacency, not every possible editorial line-break artifact.

## Verification and limits

An independent character scanner and normalization reference reproduce all617,546 spans and307,998 word spans. Independent grouping and source-paragraph checks verify364 group records and the prospective feature split. Eight scientific fixtures and4,188 prior unique hashes pass. [Validation](../results/E087/v1/validation.json) records the checks.

The Latin fixed alphabet includes all26 letters even though j and w appear only once each in fitting. This is an observation about this electronic view, not a basis to remove letters or infer a historical alphabet. Fixed spelling choices and editorial whitespace may still affect coverage. The first20,000 fitting words can also be thematically narrower than the whole book; the upcoming comparison must retain that limitation.

## Next step

Register a known-key anagram control using equal20,000-word fitting budgets, unchanged frequency/context methods and source-group summaries. Freeze fitted models before accessing reserved query features. Do not infer a Voynich language from within-language control performance.
