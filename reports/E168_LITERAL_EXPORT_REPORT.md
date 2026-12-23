# E168: Literal training-export inventory

## Question and fixed scope

Which exact exported characters make the existing strict whole-line qualification selective, and are some excluded training rows candidates for documentary punctuation review? The audit uses only four already exposed E160 FIT XML sources, all 194 rows and their unchanged line contracts. [Protocol](../experiments/E168_literal_export_protocol_v1.md), [registration](../data/metadata/E168_preregistration.json) and exposure preceded inventory computation. No images were loaded, no labels or alphabet were repaired, no normalization was applied, and no model was run or fitted.

The current declaration accepts literal U+0020 space,27 Hebrew letter codepoints including five final forms,and U+FB4F aleph-lamed ligature. String CONTENT remains a whole exported line, never an inferred word. Multiple Strings are kept separate. Exact UTF8 byte offsets,original entity spelling/quotations,parsed codepoint order and unchanged eligibility accompany each source inventory. XML attribute processing by the parser is explicit; it is not Unicode canonical or compatibility normalization.

## Source coverage

| Source | Lines | Strings | Decoded characters | Eligible lines | Review candidates | Outside characters |
|---|---|---|---|---|---|---|
| fit01 | 84 | 84 | 1409 | 47 | 27 | 62 |
| fit02 | 52 | 52 | 1535 | 8 | 40 | 55 |
| fit03 | 42 | 42 | 884 | 29 | 12 | 15 |
| fit04 | 16 | 16 | 532 | 8 | 6 | 13 |

These are descriptive frequencies in four selected training-page exports, not a representative historical Hebrew sample or a language fingerprint. Eligibility includes exactly-one-String and declared-letter requirements and does not certify supported physical glyphs. Candidate rows remain excluded under the original contract.

## Outside the current literal alphabet

| Export character | Unicode name | Category | FIT01 | FIT02 | FIT03 | FIT04 |
|---|---|---|---|---|---|---|
| U+0027 | APOSTROPHE | Po | 5 | 4 | 1 | 1 |
| U+0028 | LEFT PARENTHESIS | Ps | 1 | 0 | 0 | 0 |
| U+0029 | RIGHT PARENTHESIS | Pe | 1 | 0 | 0 | 0 |
| U+002F | SOLIDUS | Po | 7 | 0 | 0 | 1 |
| U+003A | COLON | Po | 28 | 43 | 12 | 7 |
| U+005B | LEFT SQUARE BRACKET | Ps | 10 | 4 | 1 | 2 |
| U+005D | RIGHT SQUARE BRACKET | Pe | 10 | 4 | 1 | 2 |

Counts include all Strings, including editorial or otherwise excluded rows. Official Unicode names/categories are pinned to database 15.0.0. They describe software codepoints, not the historical function, sound, drawing, original mark or transcription reliability. A Unicode punctuation character can be an editor's insertion, a filler/deletion marker or an abbreviation convention; it is not automatically an independently visible manuscript glyph. A letter-shaped exported sign can also be unresolved. We did not strip, expand, merge or map any of them.

The fixed candidate rule requires one String, at least one declared letter, some outside characters, every outside character in Unicode P* punctuation or Z* separator categories, and no literal editorial delimiter <>[]. Primary descriptive prediction: **PASS**, with 85 candidates. This names documentary questions, not accepted training examples. Exact references:

- fit01: zero-based source line indices 1, 9, 10, 16, 18, 24, 28, 32, 34, 35, 37, 38, 41, 42, 44, 47, 48, 49, 53, 57, 60, 63, 69, 72, 75, 76, 78.
- fit02: zero-based source line indices 0, 2, 3, 5, 7, 8, 9, 10, 12, 16, 17, 18, 20, 21, 22, 24, 25, 26, 27, 29, 30, 31, 32, 33, 34, 36, 37, 38, 39, 40, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51.
- fit03: zero-based source line indices 2, 6, 9, 12, 15, 18, 24, 27, 30, 33, 37, 41.
- fit04: zero-based source line indices 1, 4, 5, 8, 10, 15.

## Interpretation and source-policy limits

[E099 source-policy review](E099_BIBLIA_POLICY_REPORT.md) records that the dataset preserves the aleph-lamed ligature and abbreviations, omits vocalization and marks some fillers/deletions; page3 explicitly describes colon for Sof Pasuk, a high point for interpunctuation/space filling, and apostrophe for abbreviation dots or line fillers. Its paper also describes standard-text alignment followed by manual correction. Those conventions do not establish the physical interpretation of every exported sign or treatment of atypical final forms. [E100 concordance](E100_MARKUP_CONCORDANCE_REPORT.md) observed particular markup in earlier pilot exports, without certifying a general glyph policy. Neither review permits changing this audit's labels or upgrading G3/rights gates.

E166's separate CAL qualification remains failed, with zero recognition scores. No CAL character inventory was examined here and no decision about its unknown signs follows from these FIT counts. Both CAL sources remain exposed evaluation material and cannot become pristine confirmation or fitting data. External FINAL,59 UNSELECTED,author-test and26nativeFINAL stay computationally closed. Hash checks read preserved prior bytes for integrity without parsing CAL content into this analysis.

The inventory can explain strict selectivity and motivate an explicit future export contract; it cannot establish real glyph fidelity or a Voynich reading. Dropping punctuation, converting presentation forms or guessing an outlying codepoint would change the scientific target. Such changes require documentary evidence and a separate frozen experiment, preserving the original failed endpoint.

## Verification and preservation

35 fixtures pass, including entity/span order, invalid scalars, multiple-String preservation, no-letter rejection, editorial exclusions and absence of normalization/mutation. Independent DOM parsing rebuilt all194rows,194 attributes/raw spans,128 character counter rows and 145 exact outside-character positions, with all 85 candidates and original eligibility verified. 11093 prior sealed paths pass. [Validation](../results/E168/v1/validation.json), summary and source summaries preserve the results.

A source-free fixture initially assumed the wrong sorted position for a combining mark; attempt001 and its original test source were retained. Selecting the specified codepoint fixed the assertion before any manuscript inventory. No source or category rule was changed. No GPU,Azure resource,download,publication or researcher contact was used.

## Next step

The [E169 design](../experiments/E169_design_brief.md) keeps these original FIT labels and tests a finer image representation against a fresh matched baseline. It follows the already drafted pre-CAL frontend proposal and does not use CAL signs or outcomes to fit or tune the model. A separate qualified source contract is still needed before claiming manuscript transfer. Documentary punctuation and glyph-policy review remains a separate research question.

## Plain-language explanation

Our reader currently accepts a small exact list of exported characters. A line containing a colon,editorial bracket or unfamiliar symbol is excluded as a whole instead of being silently cleaned up. We checked every training transcription to see precisely what that rule leaves out, keeping the original text and each character's location.

We found 85 excluded lines whose unfamiliar characters all fall into software punctuation or spacing categories and that contain no specified editorial brackets. That makes them candidates for checking the dataset's transcription rules; it does not mean we can safely include them or that each mark was drawn by the historical scribe. The tables also retain other unfamiliar symbols and differences between manuscripts.

This helps us understand a data-quality problem, not decipher Voynich or identify its language. The failed calibration attempt remains unchanged,and no calibration text was used to choose a new alphabet. Next we will test whether finer image detail improves the existing training reader, while preserving a separate need for trustworthy unseen-manuscript evaluation.
