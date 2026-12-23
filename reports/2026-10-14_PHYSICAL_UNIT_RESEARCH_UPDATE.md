# Latest image research: progress and next decisions

14 October 2026. No sounds, language, key or translation have been established. The main advance is that we now have verified source images and direct evidence about where several tempting assumptions fail.

## What has been completed

The complete 1.90 GB image bundle is downloaded and independently checked against its published checksum. Failed transfers and their partial files remain preserved. We can trace an annotation through its database record, exact image file, full-size image frame and unmodified crop. Four permitted training-page frames have passed the fixed comparison with their primary Yale scans. That is a reliable starting point for studying shapes, rather than assuming that a downloaded image and a box line up.

We inspected 23 fixed annotations across f1r, f1v, f2r and f2v. This is selected training material, not an independent test of the whole manuscript. The source uses category names such as `iin`, `in`, `k` and `sh`. Those names do not establish one primitive letter per database record. Some records describe sequences or combinations, and several crops include cut-off neighboring ink.

A small experiment measured how difficult it is to connect an upper mark to lower strokes in the scan. We froze its rules before testing it. The original three-example prediction failed. We then kept the rules unchanged for eight additional examples: seven met the chosen numerical condition, one failed, and the failing example's right seed may belong to neighboring ink. These are outcomes of a picture measurement, not reading accuracy. All crops, paths, judgments and failures were preserved and independently checked numerically.

We checked whether our containing rectangles had accidentally enlarged more precise original boundaries. They had not: all 23 original polygons were already rectangles. The uncertain seed is fully inside its original region. The database also has no component records linked to these 23 shapes. It therefore does not provide the missing stem, loop or ownership labels here.

## Why this changes the next decision

A decoder needs a defensible account of what the symbols are. Treating every database box as one known character would import an unsupported assumption. Similarly, a dark route through a scanned image is not automatically a line of ink drawn by the scribe. We have a useful diagnostic, but its universal margin and seed-readiness predictions failed; it cannot become an automatic physical-gap judge.

This does not reject connected or compound writing, an Indian-script clue, Hebrew, shorthand or encryption. It narrows which measurements and labels we can safely use. The source's rectangles and category names remain useful discovery material, with their uncertainty attached.

The earlier language-model controls give a parallel warning. Even with supplied correct units and vocabulary coverage, several complete keys can fit. Adding external vocabulary expanded a constructed control from two to sixteen keys, and the unchanged small language prior preferred wrong alternatives over the literal source. Predictable-looking output is therefore not enough to certify a reading.

## Next steps and research strategy

First, check primary sources for richer public paleographic annotations, especially information that could independently constrain body parts. The selected third-party database does not supply that layer. A bounded unsuccessful search will be retained as an access limit, not treated as proof that no data exists.

Second, compare explicit alternatives for writing units—whole signs, repeated strokes, attached or detached marks, and neighboring ink—while preserving more than one interpretation when the evidence cannot choose. New rules need known and adversarial controls and a frozen additional-example test. The failed seed will not be moved merely to improve the result.

Third, use structural and language models only as tested constraints on such candidates. A proposed reading must eventually predict new text and connect to independent historical or semantic evidence. The plant, calendar and language clues remain candidates; none currently supplies a secure sound-value key.

The internal methods paper remains unpublished at version 0.10. The new image reports are separate evidence, not a claim of a decipherment breakthrough. No GPU or Azure resource has been needed; the long download has finished and recent experiments have been short local CPU runs.

## Plain-language explanation

We are checking what the marks actually are before assigning sounds to them. A box can contain several shapes, and a computer can follow paper texture as if it were a connecting stroke. The latest tests caught both problems. That prevents false confidence, but it does not yet tell us what the manuscript says. The next useful evidence is a better independent description of the marks, or a method that honestly keeps their ambiguity rather than guessing it away.

Evidence: [source verification](E532_VERIFIED_COMPLETE_IMAGE_SOURCE_REPORT.md), [physical inventory](E550_F1R_PHYSICAL_CONNECTION_INVENTORY_REPORT.md), [category lineage](E551_SELECTED_CATEGORY_LINEAGE_REPORT.md), [connection pilot](E552_PIXEL_CONNECTION_BOTTLENECK_REPORT.md), [additional frames](E553_NEXT_THREE_TRAIN_SOURCE_TRANSFER_REPORT.md), [unchanged transfer](E554_UNCHANGED_CONNECTION_TRANSFER_REPORT.md), [original boundaries](E555_ORIGINAL_BOUNDARY_DIAGNOSTIC_REPORT.md), [component availability](E556_SELECTED_COMPONENT_METADATA_READINESS_REPORT.md).
