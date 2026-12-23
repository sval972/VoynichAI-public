# E035 — The sole raised-comment locus explains little of the saved prediction gain

2026-09-21. Completed descriptive annotation/influence audit. No model refit, image census, transcription correction or language claim.

## Plain-language explanation

The raised am found in our image review was worth checking, but the existing comments are too sparse to measure how common raised writing is. In 2,817 ZL training loci, only one comment mentions “raised”: the case we already inspected. IT has no inline comments at all in its 2,647 training loci. Missing comments therefore cannot be treated as evidence that writing is not raised.

We removed that entire line from the saved evaluation scores, without retraining. The earlier line-position improvement remains positive in both transcriptions and all five folds. The line contributes about3.55% of ZL’s and3.09% of IT’s total gain over the preceding-letters model. This shows that this one known example does not dominate the saved result. It does not show that other raised forms, abbreviations or visual features are unimportant.

Next we will compare a general line-ending preference with separate preferences for individual preceding-letter sequences. That is a new predictive question, still far from reading meanings.

## Frozen scope and source coverage

The [protocol](../experiments/E035_annotation_protocol_v1.md) and [registration](../data/metadata/E035_preregistration.json) precede annotation counts and contribution measurements. The known E034 example motivated the study and is discovery evidence. The parser extracts literal inline <! ... > comments only from main-training ZL/IT locus records. It flags a whole locus containing the case-insensitive whole word raised. This is a literal mention rule: even a negated phrase would be retained, not silently reclassified. No synonyms or inferred token attachments were added.

| Source | Training loci | Loci with any inline comment | Loci mentioning raised |
|---|---:|---:|---:|
| ZL | 2817 | 601 | 1 |
| IT | 2647 | 0 | 0 |

The sole match is ZL f85r1.12, comment text raised at raw-text offsets63–72 including delimiters. No other matching/negated phrase occurs. The token-specific am association belongs to the source-guided E034 review; this audit flags the full locus without automatic comment-to-word alignment. IT’s zero reflects unavailable comment annotation, not a control sample free of raised writing. No visual prevalence, sensitivity or recall estimate is available.

## Saved-score contribution and omission

Reuse all E032 token scores from four cohorts/two intervention panels. SOURCE flags only the witness’s own matching comments. WITNESS_UNION flags a locus if either witness mentions raised, preserving IT as an unannotated reading rather than asserting it independently confirms the note. The union is a conservative availability sensitivity. Sixteen configurations are retained.

Positive omitted-locus gain below means LINE still beats BASE after the entire marked locus is removed. The fraction is a signed arithmetic contribution to total saved bits, not a causal explained percentage. Equal-folio means are recalculated after omission, while original fitting counts remain unchanged.

| Cohort / panel / flag | Marked loci | Marked tokens | BASE→LINE bits on marked lines | Fraction of total | Remaining gain, bits/char | Positive folds |
|---|---:|---:|---:|---:|---:|---:|
| ZL / strict-v1 / witness_matched / ALL_EVA / SOURCE | 1 | 11 | 0.997944 | 3.547% | 0.000838159 | 5/5 |
| ZL / strict-v1 / witness_matched / ALL_EVA / WITNESS_UNION | 1 | 11 | 0.997944 | 3.547% | 0.000838159 | 5/5 |
| ZL / strict-v1 / witness_matched / STA_STANDALONE / SOURCE | 1 | 11 | 0.981806 | 3.546% | 0.000838355 | 5/5 |
| ZL / strict-v1 / witness_matched / STA_STANDALONE / WITNESS_UNION | 1 | 11 | 0.981806 | 3.546% | 0.000838355 | 5/5 |
| IT / strict-v1 / witness_matched / ALL_EVA / SOURCE | 0 | 0 | 0.000000 | 0.000% | 0.001030938 | 5/5 |
| IT / strict-v1 / witness_matched / ALL_EVA / WITNESS_UNION | 1 | 11 | 0.981389 | 3.093% | 0.001022401 | 5/5 |
| IT / strict-v1 / witness_matched / STA_STANDALONE / SOURCE | 0 | 0 | 0.000000 | 0.000% | 0.001028769 | 5/5 |
| IT / strict-v1 / witness_matched / STA_STANDALONE / WITNESS_UNION | 1 | 11 | 0.967304 | 3.108% | 0.001020367 | 5/5 |
| ZL / uncertain-split-v1 / spacing_matched / ALL_EVA / SOURCE | 1 | 11 | 1.578558 | 1.441% | 0.001548942 | 5/5 |
| ZL / uncertain-split-v1 / spacing_matched / ALL_EVA / WITNESS_UNION | 1 | 11 | 1.578558 | 1.441% | 0.001548942 | 5/5 |
| ZL / uncertain-split-v1 / spacing_matched / STA_STANDALONE / SOURCE | 1 | 11 | 1.567564 | 1.472% | 0.001518949 | 5/5 |
| ZL / uncertain-split-v1 / spacing_matched / STA_STANDALONE / WITNESS_UNION | 1 | 11 | 1.567564 | 1.472% | 0.001518949 | 5/5 |
| ZL / uncertain-join-v1 / spacing_matched / ALL_EVA / SOURCE | 1 | 11 | 1.380640 | 1.664% | 0.001244634 | 5/5 |
| ZL / uncertain-join-v1 / spacing_matched / ALL_EVA / WITNESS_UNION | 1 | 11 | 1.380640 | 1.664% | 0.001244634 | 5/5 |
| ZL / uncertain-join-v1 / spacing_matched / STA_STANDALONE / SOURCE | 1 | 11 | 1.365342 | 1.687% | 0.001216704 | 5/5 |
| ZL / uncertain-join-v1 / spacing_matched / STA_STANDALONE / WITNESS_UNION | 1 | 11 | 1.365342 | 1.687% | 0.001216704 | 5/5 |

No folio or fold is lost in any omission sensitivity. The one marked locus has11 tokens in each included cohort; full original/remaining token and character denominators, per-folio losses and every fold are preserved in results.json. SOURCE removes nothing from IT. Under WITNESS_UNION, strict ALL_EVA gains over BASE remain0.0008381595 ZL and0.0010224013 IT bits/character (original0.0008470167 and0.0010309381). All eight union panels remain positive in all five folds.

For primary ALL_EVA, that line supplies0.997944 of28.137222 ZL saved bits and0.981389 of31.731196 IT saved bits. Its M2P-to-LINE contribution is1.135581 of41.526622 bits (2.735%) ZL and0.887270 of36.906826 (2.404%) IT. The full decomposition preserves signed contributions and both comparators. The marked line is not responsible for most of the existing improvement, but unknown annotation coverage prevents an inference about all raised handwriting.

## Interpretation and next step

The practical sign question passes in both primary witnesses after union omission. This is an adaptive descriptive influence result, not a refitted clean-data model, a new independent confirmation or a significance test. The remaining lines cannot be called non-raised. No source was cleaned or corrected. Common-letter allography, separate signs/suffixes, abbreviations, flourishes and templates remain unresolved alternatives; H010/H011 gain no direct evidence.

[E036 design](../experiments/E036_design_brief.md) separates generic line-position preference from base-specific choices with a fixed small model family. It is not an E032 revision; no smoothing search or broader cipher/language grid is authorized by this result. E029 remains preserved/deferred.

## Verification and preservation

All seven scientific tests passed. Independent comment parsing reconstructed all5,464 training source loci and all matching/nonmatching comments, then independently reduced65,226 saved token-panel scores across16 configurations. All15,402 floating-point comparisons and exact bit decompositions pass; original equal-folio means reproduce E032. All600 previous unique hash entries pass. Run6.69s, verification5.76s. No failed run, protocol deviation, new pixels, GPU/Azure, model fit or holdout text computation.

Evidence: full results, [independent validation](../results/E035/v1/validation.json), tests, artifact seal. All earlier reports and input data remain unchanged. Read-only verification: `python tools/verify_annotation_influence.py`.
