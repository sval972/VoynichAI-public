# E166: Reserved CAL sources acquired, qualification gate failed

## Frozen question and outcome

This registered evaluation was intended to measure whether all four frozen E165 readers transfer to the two E159 documentary CAL groups. The model hash, literal labels, source qualification, frontend, decoders, predictions and acquisition route were fixed before either selected XML/JPEG was downloaded. [Protocol](../experiments/E166_CAL_transport_protocol_v1.md), [preregistration](../data/metadata/E166_preregistration.json), pre-acquisition model freeze and exposure preserve the chronology.

The source-readiness gate **failed**. It required at least five ready whole lines from each source; observed counts are 0 and 25. All four exact archive members were acquired and both source frames match, but no recognition inference was run. **Reading transfer and reading-cost predictions were not evaluated.** The false prediction flags in the execution summary denote an incomplete endpoint; they are not measured model-accuracy failures. No model winner was selected, no survivor page was opportunistically scored and no criterion, label, source or geometry was repaired.

## Qualification record

| CAL source | Documentary key | Lines | Text eligible | Valid masks | Ready rows | Ready reference characters | Multiple-mask pixels |
|---|---|---|---|---|---|---|---|
| cal01 | BnF héb. 105 | 29 | 0 | 26 | 0 | 0 | 35665 |
| cal02 | BnF héb. 106 | 56 | 25 | 56 | 25 | 596 | 101485 |

The unchanged whole-line target contract accepts one String containing declared Hebrew codepoints U+05D0–U+05EA, ligature U+FB4F and ordinary space, with no editorial delimiters/other codepoints. It preserves excluded whole rows and their raw byte spans, rather than deleting unrecognized signs or changing the label alphabet to recover this evaluation.

Retained eligibility reason counts (reasons can overlap within a row):

- cal01: {'outside_declared_export_alphabet': 29}.
- cal02: {'outside_declared_export_alphabet': 31}.

All 29 cal01 rows contain at least one codepoint outside this declared export alphabet. This report does not identify those signs, normalize them, classify their historical function or claim that the source is invalid. Three cal01 polygons also fail the simple-polygon rule through self-crossing/touching; 26 remain valid. All 56 cal02 polygons pass; 25 line labels are eligible and time-feasible, with 596 reference codepoints. These rows remain preserved even though the two-source gate prevents scoring them here.

Supplied annotation masks overlap on 35,665 cal01 pixels and 101,485 cal02 pixels, with maximum coverage 2. Baseline vertices outside supplied contours number 54 and 57. These are source-annotation support measurements, not verified glyph ownership or permission to change contours. Target strings were not examined for lexical/language statistics in the reason summary.

## Source verification and exposure

Eight exact bounded archive-range requests acquired XML 43,076/54,218 bytes and JPEG 1,798,444/3,492,485 bytes. Independent verification checks local headers, exact filenames/flags/compression, response 206 ranges, lengths, decoded bytes, CRC and stream endings. Separate DOM/source-span/rational polygon/raster/scalar-feature checks verify 85 source lines, 82 valid masks and 25 ready features. Maximum independent feature difference is 1.11e-16. 107 scientific fixtures pass and 10599 prior sealed paths were checked. Validation, qualification, source summaries and [summary](../results/E166/v1/summary.json) preserve the result.

Acquisition/qualification took 20.96 seconds and stored 12.14 MB. Zero transcripts and graph probabilities were evaluated. The 32 empty metric rows and eight null macro entries are execution bookkeeping, not an aggregate statistical evaluation of CAL text. The frozen E165 model hash is unchanged before/after this run. No gradients or model updates occurred.

Both CAL source XML/pixels are now exposed for the registered qualification, and cannot be presented as pristine future confirmation. Their exact documentary keys do not certify independent hands/aliases or absence of prior incidental paper-figure exposure. External FINAL2, 59 unselected groups, author-test and native FINAL26 remain closed. No source right/allograph-policy gate was upgraded, no GPU/Azure resource was needed and nothing was published.

## Interpretation and next step

Observation: the literal metadata-selected two-source corpus does not satisfy its readiness contract. Inference: it cannot provide the planned two-source reader-transfer evidence under this unchanged label policy. A source-format/allograph audit or a distinct new qualification/cohort contract may be useful later, but neither may retroactively turn this failure into a successful E166 evaluation. Any later relabeled or single-source analysis is explicitly adaptive and separately registered.

The [E167 FIT-only support audit](../experiments/E167_design_brief.md) uses already-exposed training pages to test dependence on overlapping supplied masks. Its proposal and source-free fixtures were drafted before this acquisition; the context ledger records the limits of that chronology, including being hashed after acquisition started. No CAL label/sign drives this mask partition or new feature construction. Native/externalFINAL and unselected closures remain intact; broader source transport is still unestablished and E165 background refusal still failed.

## Plain-language explanation

We locked all four readers and planned to test two reserved manuscript pages. Before reading a page, the pipeline checks whether its labels and image regions meet the rules we fixed in advance.

One page provided no lines that passed the current label rules. The other provided 25, but our plan required at least five from both. We therefore stopped before producing any guessed text. We did not remove unfamiliar signs, change the rules or quietly use only the easier page.

This does not tell us whether the reader succeeds or fails on a new manuscript. It tells us that this planned test set was not ready under our current contract. The original files and every excluded row are preserved. Next we will check image-region overlap using practice pages, and a later separate source-policy or corpus plan can address the data gap. We have not deciphered Voynich or established its language.
