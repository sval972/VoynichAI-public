# E115 Qualified Arabic views prepared on fitting books

Completed 2026-10-01. Preparation only. The rules preserve original letter distinctions and uncertain source notation while creating two explicitly qualified electronic-text views. Calibration/evaluation lexical text remains unopened by preparation.

## Plain-language explanation

We prepared the comparison text with rules chosen before inspecting its vocabulary. Three whole books are reserved for fitting, one for calibration and one for later evaluation. We retained the original paragraphs, removed only listed vowel marks from the model view, and kept different Arabic letters distinct.

The broader view includes content inside punctuation and notation, with uncertainty recorded. The stricter view uses only paragraphs with no bracket notation or explicit annotations. Both have enough fitting material for the planned small prediction model. They are different selections from the same edition, so differences between them will not automatically tell us what the old brackets mean.

The next test will freeze the prediction procedure before opening the calibration book. This gives us a fresh source comparison while leaving the final evaluation book and Voynich holdouts closed.

## Frozen roles and processing

[Protocol](../experiments/E115_arabic_views_protocol_v1.md); [registration](../data/metadata/E115_preregistration.json). SHA256 book-path ordering assigns books3,1,4 to FIT, book5 to CALIBRATION and book2 to EVALUATION. These are source groups within one work, not independent authors.

Only FIT paragraphs were normalized. The source whitespace chunks retain original decoded-text spans, paragraph XML spans and hashes. Edge punctuation and literal angle delimiters are removed under an explicit model-view rule, while content and uncertainty flags remain. Internal unsupported characters reject the whole chunk and break adjacency. NFC precedes deletion of listed vowel marks; hamza/alef forms remain distinct. Tatweel, foreign characters, digits and unsupported internal symbols are not repaired or silently joined around.

The ledger records raw/NFC cores and removed-mark indices in NFC coordinates. Those indices are not claimed to be original XML byte positions. Explicit add content is flagged. Any paragraph with a choice/sic/corr would be excluded from model views; no such FIT paragraph occurred. The known correction is in a heading, which is outside both views.

## FIT-only preparation results

| View | Paragraphs | Surface chunks | Eligible chunks | Disjoint four-word windows |
|---|---:|---:|---:|---:|
|INCLUSIVE|1644|535554|535107|132975|
|UNMARKED_PARAGRAPHS|817|99128|99074|24445|

The broader view has827 paragraphs with literal notation or explicit annotation. Its9,737 vowel removals and seven NFC-changed chunks are fully logged. The stricter view has1,370 vowel removals and one NFC-changed chunk. Counts refer to electronic processing, not historical accuracy.

| FIT book | INCLUSIVE windows | UNMARKED_PARAGRAPHS windows |
|---|---:|---:|
|3|72436|11284|
|1|25398|4629|
|4|35141|8532|

Every book in both views exceeds the512-window fitting budget. Windows never cross paragraph or invalid-chunk boundaries. The stricter source selection remains highly uneven and cannot be promoted to a representative reading without qualification. Removed edge delimiters are retained in the ledger; their semantics were not inferred.

## Verification and next decision

[Independent verification](../results/E115/v1/validation.json) reparses all1,644 FIT paragraph fragments, independently reconstructs535,554 chunks, and checks both complete window pools and summary arithmetic. Fourteen scientific fixtures pass; all6,911 previously sealed artifact hashes remain unchanged. Calibration/evaluation lexical statistics were not computed or reported.

[Summary](../results/E115/v1/summary.json), [next experiment design](../experiments/E116_design_brief.md). The next protocol will state exactly which calibration observations may be exposed and which claims a single source-book evaluation can support.
