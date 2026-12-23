# E100 Historical transcription markup audit

Completed 2026-09-30. The two retained BiblIA samples preserve editorial markup, but they are not ready to support historical final-letter prevalence claims. This is an already exposed-sample developmental audit, not a representative or blind evaluation.

## Plain-language explanation

We checked whether the saved Hebrew transcription files distinguish handwriting from editorial marks. The files do preserve brackets, punctuation and filler notation. We also found that each item called a String contains a whole line, not one word. A program that overlooked this would calculate misleading word statistics.

One line contains a Latin `z` among Hebrew letters. We do not yet know why, and did not change it. The five inspected picture strips help confirm that text coordinates point to the expected writing, but do not prove every letter was transcribed faithfully. We will keep these examples as documented samples and pause historical ending-letter comparisons until better evidence is available. Next we will test whether deliberately repetitive artificial text can fool the decoding scores.

## Frozen scope and method

[Protocol](../experiments/E100_markup_concordance_protocol_v1.md), [registration](../data/metadata/E100_preregistration.json), lossless line records. Only the two E083 XML samples and their already saved first image were used. The [E099 policy report](E099_BIBLIA_POLICY_REPORT.md) supplies documentary context; no new source or native holdout was opened.

Expat extracted decoded CONTENT, original UTF-8 byte spans, source hashes, IDs and coordinates. A separate minidom traversal checked every line and value; it shares the underlying Expat engine, so this is not fully independent parser software. Re-parsing each original raw attribute span, fixture tests, and independent counter/selection reconstruction address separate failure modes. No tokenization, normalization or delimiter removal was applied.

The protocol existed before source inspection. While the registration's prior-hash audit was still running, XML headers and the first lines were inspected for implementation. No aggregate inventory or selection computation preceded completed registration, and no prediction changed. This timing detail is retained in the run log rather than presented as perfect blinding.

## Observations

| Inventory | Sample 1 | Sample 2 |
|---|---:|---:|
| Annotated lines and String elements | 65 / 65 | 50 / 50 |
| Decoded codepoints, including spaces and marks | 1,098 | 1,031 |
| Lines with a registered target mark | 23 | 16 |
| Opening / closing square brackets | 10 / 10 | 3 / 3 |
| Slash | 3 | 2 |
| Apostrophe | 14 | 0 |
| Colon | 12 | 14 |
| Parenthesis, U+00B7 high dot, U+FB4F ligature | 0 each | 0 each |
| String-level delimiter anomalies | 0 | 0 |

These are literal export inventories, not classifications of every manuscript mark. No final-letter position rates or Hebrew language frequencies were calculated. The absence of a convention in these samples does not show it is absent from BiblIA.

Sample 1, line `eSc_line_1277023` (zero-based index 18), contains U+007A `z` in its CONTENT value. Its full attribute byte span is [17074,17106). The character is outside the expected Hebrew/registered-mark inventory and remains **unresolved**. It was not among the preregistered visual selections, so no additional picture inspection or proposed correction was made. Dropping it as though it were harmless markup would be an unsupported choice.

Both files contain one String per line, including internal spaces. Missing String IDs remain null; composite source/line/index identifiers preserve traceability. A future export must not infer word boundaries from element boundaries.

## Visual review and its limits

The frozen selection yielded five distinct sample-1 lines: indices 0, 1, 2, 3 and 9 (first three plus first three marked lines, with overlap). The saved coordinate crops show the expected text bands, although adjacent lines and the page's clipped upper edge remain visible. The colon-bearing lines show punctuation-like marks; the bracketed/abbreviated text region is visible. Brackets themselves are editorial encoding, not handwritten bracket glyphs. Deletion versus filler interpretation and exact glyph fidelity remain unresolved. This is nonexpert concordance inspection, not a fresh transcription.

Selection and crop hashes; review decisions. Sample 2 has no newly acquired image and no image-based concordance claim.

## Export decision and verification

The proposed export schema is source hash + raw attribute byte interval + decoded CONTENT + line/String identity + coordinates + literal mark inventory + unresolved issues. It preserves the relationship between original bytes and decoded XML without pretending to be a normalized word corpus. Any later analytical view must name and justify exclusions, uncertainty, ligature treatment and segmentation separately.

[Validation](../results/E100/v1/validation.json) checks 115 line/String values and raw spans, 2,129 decoded codepoints, ten correctness tests, all five selected crop hashes and 5,836 prior artifact hashes. Scientific fixtures cover Unicode byte indexing, XML escaping, attribute whitespace, both quote types, empty values, missing IDs, delimiter mismatch, greater-than signs inside attributes and forbidden DTDs.

E083 G3 and G5 remain unknown; no readiness gate changes. This branch closes without historical prevalence analysis or additional sample tuning. [Next design](../experiments/E101_design_brief.md) returns to structural negative controls.
