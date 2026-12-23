# What can a blue pixel establish?

## Material and authorship

The [Yale guide](https://beinecke.library.yale.edu/beinecke/collections/beinecke-cipher-voynich-manuscript) points to chemical analysis. The [Toronto catalogue description of McCrone Associates 2009](https://omeka.ischool.utoronto.ca/items/show/463) identifies iron gall inks and azurite, citing p. 5. These are reported material findings about samples. We did not open the photographic report, inspect sample sites or assign their chemistry to a crop. RGB alone cannot identify a pigment. Neither the sampled materials nor the side addresses date the coloring relative to writing.

[Zandbergen’s chronology discussion](https://voynich.nu/extra/sp_origin.html) treats the timing of coloring as uncertain and discusses separate stages and hands as possibilities. This supplies a rival explanation. It provides no verified sequence of painters for these leaves. [Yale Library’s August 2024 account](https://library.yale.edu/news/alumna-joins-long-search-unlock-enigmatic-15th-century-manuscript) reports Davis’s attribution of five scribes. Those are inferred writing hands. A scribe need not have applied the color. Repetition of that account is not independent physical verification.

[Prior literature map](../../literature/notes/CAMPAIGN_EVIDENCE_MAP_2026-11-23.md), entries 14, 16 and 31, and the [Sterneck, Polish and Bowern abstract](https://doi.org/10.60600/YU/PXULND) give reasons to expect vocabulary to align jointly with scribes and illustration categories. Our [earlier crossing audit](../HAND_SECTION_SHEET_CROSSING.md) found no balanced two-hand by two-section crossing within a variety. Here, 25 candidate pairs have hand 1 and variety A together, three have hand 2 and variety B together, and the Davis codes coincide with those hand codes. These data cannot separate hand from variety. The style control tested only a simple additive effect. A painter could work on several nearby sheets from one source, use different amounts of paint on fronts and backs, or respond to available drawing space. Holding out sheets cannot rule those out. A fixed effect common to both faces subtracts away, but a systematic face difference remains.

Search and rights record. Used public bibliographic descriptions only, including the CC BY 4.0 dataset abstract. The digests identify consulted index lines, not original files. No primary images or transcriptions followed from search, no extracts retained. Incidental explorer and individual folio links in search were ignored and confer no held credit. The search covered quantitative palette–vocabulary overlap, coloring stages, physical material and scribal attribution. No equivalent held-sheet face-difference comparison located. This is a bounded check.

## How much area survives encoding?

[Invented RGB tests](../../tools/blue_rgb.py) use a 128 × 128 field. Two counters agreed on every mask, an endpoint grid and 4,096 random triples. With blue maximal, hue is 240 + 60(R−G)/range. Comparing six times R−G against −5 times range inclusively and three times R−G against range strictly avoids boundary roundoff. The audit uses all channel cases and rational arithmetic. Neutral tones never qualify. Tested V at 50 and 51 of 255 and saturation just below and at one quarter. A decoded synthetic JPEG has one vote per pixel just like the original.

| Inserted object | Known pixels | Passing before JPEG | Passing after JPEG | Change in square-root fraction |
|---|---:|---:|---:|---:|
| Strong blue square |1,024|1,024|1,022|−.000244|
| Single dot |1|1|0|−.007812|
| Small square |16|16|9|−.007812|
| Hue exactly 190° |1,024|1,024|472|−.080269|
| Pale deposit |1,024|0|1|+.007812|
| Dark neutral ink |1,024|0|0|0|
| Dimmed blue |1,024|0|50|+.055243|
| Nonflower with same color |1,024|1,024|1,022|−.000244|

The paper and tinted strip alone gave zero. Recompression at quality 75 with 4:2:0 subsampling can mix colors into neighboring pixels, driving losses and false positives in opposite directions. The dimmed patch keeps its hue but falls below the value threshold before recompression. These cases quantify sensitivity in a toy field only. They cannot estimate Yale error rates, correct exposure or recover paint outside a crop. A null could reflect clipping, faint or unfinished coloring, or ink and paper dilution. A positive could be driven entirely by nonflower objects. No native pixels were decoded.
