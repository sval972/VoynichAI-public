# E057 - Complementary anonymous letter frequencies

## Plain-language explanation

Counting how often letters appear overall improves recognition of these known-language samples. In the main spelling configuration, repeated-letter patterns alone got16 of32 new samples right; overall letter frequencies got27 right; a fixed combination got24 right. We hid the actual letter identities, so the method could not simply recognize Hebrew or Arabic characters.

This is progress in understanding which statistics carry information, but it is not a reliable language detector yet. Every configuration still made mistakes on the separate calibration passages, and none qualified to accept a language identification. One artificial vowel-deleted combination reached29 of32 evaluation samples, but selecting that result after seeing it would exaggerate success.

All passages used here are separate from the previous test's passages, but they come from the same books and related translations. We need to keep that limitation clear. Next we will inspect the saved scores to determine whether failure is merely caused by a demanding acceptance rule or whether correct and misleading matches substantially overlap. No new Voynich language guess will be made.

## Fixed follow-up design

[Protocol](../experiments/E057_rank_frequency_protocol_v1.md), [registration](../data/metadata/E057_preregistration.json), results, selected blocks.

This is an explicitly adaptive follow-up to E056, using eligible nonempty token positions2000..3999 of each LEV/NUM/DEU book/view, four500-token blocks. GEN/EXO fitting records remain unchanged. Every new query ID is disjoint from E056 within its view/book. Source relationships and book-level dependence remain; this is not independent book-level confirmation.

PARTITION is unchanged; FREQUENCY compares descending global letter frequencies with zero-padding and total variation; COMBINED is their exact half-weighted mean. No weights or alphabets were fitted. The frequency signal can reflect alphabet size, edition conventions and common-word composition. Query source views are fixed before anonymous inference, and true labels are used only for evaluation/removal controls.

## Complete result table

All calibration/evaluation queries are scorable in all12 configurations; shared-support comparisons therefore have identical denominators. Counts below are unique correct closed-set ranks, not accepted identifications.

| Panel | Feature | Calibration /16 | Evaluation /32 | Hebrew evaluation /8 |
|---|---|---:|---:|---:|
| PRIMARY | PARTITION |11|16|2|
| PRIMARY | FREQUENCY |12|27|8|
| PRIMARY | COMBINED |12|24|6|
| FINAL_FOLDED | PARTITION |8|14|2|
| FINAL_FOLDED | FREQUENCY |12|24|7|
| FINAL_FOLDED | COMBINED |13|23|6|
| ABJAD | PARTITION |13|22|5|
| ABJAD | FREQUENCY |12|27|8|
| ABJAD | COMBINED |12|29|8|
| LITERAL | PARTITION |7|14|2|
| LITERAL | FREQUENCY |11|27|8|
| LITERAL | COMBINED |12|24|6|

All12 calibration gates fail because of closed-set rank errors. No threshold is available; accepted-correct, accepted-wrong and absent-language false-accept counts are all zero because every query is unaccepted. That is abstention, not successful unknown-language detection. The unchanged registered gate was not loosened, and ABJAD/COMBINED was not chosen as a new primary model.

Compared within these new blocks, frequency improves evaluation ranking over partition alone in all four panels. The combination is not uniformly superior to frequency alone. The primary combined model remains24/32. Comparison with E056's earlier batch is descriptive only because query passages changed; the ablation comparisons within E057 use identical passages and support.

## Invariance, verification and limits

All104 feature sets retain exact partition and rank-frequency values under reversal, sorting within words and bijective anonymization. Private-use anonymous symbols need not pass the source-acquisition letter-character check; the mathematical features, rather than that input-validation flag, are what remain invariant. No operation recovers order or meaning.

Twenty-three scientific tests pass. Independent count-by-search reconstruction verifies48,000 selected view-token entries,640,000 word-feature operations,104 feature sets,4,032 exact candidate distances and576 configuration/query decisions. Alternative overlap-based total variation agrees exactly; all1,841 prior hashes remain intact. [Validation](../results/E057/v1/validation.json). CPU run6.17seconds; no GPU/Azure, native text or active job.

Modern source editions, related genres, limited candidate languages, short dependent blocks and adaptive feature design prevent broad accuracy claims. The corpus-wide signal is not a calibrated Hebrew signature and does not establish arbitrary anagrams in Voynich. Close new variants of this simple fingerprint branch. [E058 design](../experiments/E058_design_brief.md) audits saved acceptance tradeoffs without deploying a new threshold or recomputing any corpus feature.
