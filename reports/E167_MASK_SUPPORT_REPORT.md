_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E167: Frozen FIT mask-support sensitivity

## Question and scope

Does the practice reader retain its useful signal when supplied pixels shared by overlapping line masks are removed? This is a diagnostic intervention on the same 92 adaptive FIT lines used for E165, with all four round800 readers frozen. [Protocol](../experiments/E167_mask_support_protocol_v1.md), [registration](../data/metadata/E167_preregistration.json) and exposure precede inference. No optimization, source acquisition, transcription repair or physical-glyph certification was performed.

Coverage uses all 194 valid supplied FIT masks, including lines excluded from recognition by transcription or feasibility screening. Each original mask is split into support assigned only to it and support assigned to two or more masks. The two pieces are disjoint and exactly reproduce its original support. Source boxes, aspect ratio, time length, preprocessing, editorial references and decoders remain fixed; only erased pixels become white. The full reference remains even when an intervention removes all support. These masks are annotation support, not known glyph ownership.

## Support removed

| Source | Retained lines | Full support pixels | Ambiguous fraction | Empty unique masks | Empty ambiguous masks |
|---|---|---|---|---|---|
| fit01 | 47 | 7111457 | 2.2500% | 0 | 0 |
| fit02 | 8 | 1859313 | 0.8054% | 0 | 0 |
| fit03 | 29 | 5548554 | 0.4135% | 0 | 0 |
| fit04 | 8 | 5442123 | 0.0418% | 0 | 0 |

Counts refer to summed annotation pixels of the 92 retained rows. Shared pixels can contribute to more than one row, and white pixels also count as support. They are not estimates of distinct physical ink, letters or manuscript area. No observed overlap threshold was used to omit rows.

## Frozen reader results

All 2,208 outputs completed: four models, two decoders and three support conditions on every retained line. The table shows beam32; all metric rows retain both decoders. Mispaired models received deliberately wrong whole-line labels during earlier fitting and are controls for correspondence, not a universal chance baseline.

| Model | Support | FIT01 CER | FIT02 CER | FIT03 CER | FIT04 CER | Equal-source CER |
|---|---|---|---|---|---|---|
| paired_1 | full | 31.3752% | 19.1111% | 39.2190% | 9.4862% | 24.7979% |
| paired_1 | unique | 34.3124% | 19.1111% | 40.5772% | 9.4862% | 25.8717% |
| paired_1 | ambiguous | 99.3324% | 100.0000% | 100.0000% | 100.0000% | 99.8331% |
| mispaired_1 | full | 80.3738% | 77.7778% | 88.1154% | 75.8893% | 80.5391% |
| mispaired_1 | unique | 83.3111% | 77.3333% | 89.6435% | 76.6798% | 81.7419% |
| mispaired_1 | ambiguous | 99.1989% | 99.5556% | 100.0000% | 100.0000% | 99.6886% |
| paired_4 | full | 30.3071% | 17.7778% | 38.7097% | 9.0909% | 23.9714% |
| paired_4 | unique | 33.2443% | 19.1111% | 40.0679% | 9.0909% | 25.3786% |
| paired_4 | ambiguous | 99.4660% | 100.0000% | 100.0000% | 100.0000% | 99.8665% |
| mispaired_4 | full | 80.6409% | 78.2222% | 88.4550% | 75.8893% | 80.8019% |
| mispaired_4 | unique | 82.7770% | 77.7778% | 89.3039% | 76.2846% | 81.5358% |
| mispaired_4 | ambiguous | 99.4660% | 99.5556% | 100.0000% | 100.0000% | 99.7554% |

Equal-source CER gives each of the four documentary groups equal weight. It counts character edits per reference character, including insertions, deletions and substitutions, and can exceed 100%. All targets remain the same whole-line editorial references. This is exposed practice performance and artificial pixel erasure, not unseen-source accuracy or a model confidence measure.


## Registered endpoints and interpretation

Primary endpoint: **PASS**. Paired_4 unique-support macro CER must be no more than 10 percentage points above full support and strictly below mispaired_4 unique support in every group. Its observed macro change is 1.4072 percentage points. Secondary endpoint: **PASS**. Paired_4 ambiguous-support macro CER must be at least as high as its unique-support macro CER.

A failure under erasure does not show that shared pixels belong to neighboring writing; arbitrary removal can destroy a target's real strokes and alter local context. Conversely, success on the remaining piece would show retained model information without certifying source annotations, a historical reading, or freedom from other confounds. The registered margin is an engineering tolerance and not a population effect threshold. We did not select a better support condition or change model, target, threshold, source subset or confidence rule from this result.

## Independent verification

116 scientific fixtures pass. An independent per-pixel coordinate accumulation rebuilt coverage of all 194 masks; all 276 intervention features were reconstructed by separately reduced bands/context calculations, with maximum difference 1.11e-16. Original features exactly match E160. All 736 full-support outputs match their E165 parent outputs. Every 2208 transcript,96 metric rows,24 macro rows,4416 graph probabilities and 35328 pruned beam bounds were checked, alongside 10768 prior sealed paths. [Validation](../results/E167/v1/validation.json), [summary](../results/E167/v1/summary.json), manifest and outputs preserve the endpoint.

Integrity checks necessarily read sealed bytes for checksums, including prior evaluation artifacts; CAL text or pixels were not parsed for design or inference. E166's qualification failure remains unchanged and its exposed CAL cannot become fresh confirmation or fitting material. External FINAL,59 UNSELECTED,author-test and26 native FINAL remain computationally closed. No GPU or Azure resource was used.

## Next step

The [E168 design](../experiments/E168_design_brief.md) inventories exact decoded export codepoints and byte spans in these four FIT sources. It preserves editorial uncertainty and the existing alphabet; source policy is needed before a separate new reading contract. The previously drafted [frontend branch](../experiments/FRONTEND_INFORMATION_BRANCH_v1.md) remains a proposal. Neither initiative repairs or reruns the failed CAL endpoint.

## Plain-language explanation

Some manuscript line annotations overlap, so a reader may receive pixels also assigned to another line. We asked how much its practice reading changes if it sees only the unshared part, or only the shared part. We copied the original examples into these views, kept every expected answer unchanged, and used the existing readers without training them again.

The stronger-empty reader averages 24.0 corrections per 100 reference characters with original support, 25.4 with only unshared support, and 99.9 with only shared support, giving each manuscript equal weight. The predeclared retention check passed. The table includes the deliberately wrong-label readers as comparison controls.

Removing pixels can remove real strokes, so this experiment cannot decide which line owns a mark or justify fixing the annotation. These are pages the reader already practiced on; this is not a new-manuscript test and gives no Voynich translation. Next we will audit how the training transcriptions represent punctuation and editorial marks, keeping the original failed calibration test intact.
