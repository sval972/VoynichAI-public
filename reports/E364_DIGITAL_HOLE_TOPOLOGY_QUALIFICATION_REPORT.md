_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E364: loop-topology calculation independently qualified

All three registered gates PASS. Ten fixtures and every 4×4 binary mask under both complementary connectivity conventions match independently, including exact hole pixels, areas and boxes. This qualifies a digital ink feature. No real source image, native/protected text, glyph classifier, key or decoded word was processed.

## Measurement and exact control coverage

Under primary foreground8/background4 connectivity, an enclosed background component is a digital hole. Sensitivity foreground4/background8 uses the complementary convention. Production adds a background frame, finds its connected components with the already qualified E357 implementation, and excludes the exterior component. The independent route directly finds original-mask background components and excludes every border-connected group without padding or production topology imports. All tiny holes remain included; no area filter, threshold or morphology enters this qualification. [Protocol](../experiments/E364_digital_hole_qualification_protocol.md).

Ten fixtures cover empty/solid masks, small and larger rings, two holes, an open ring, diagonal escape, invalid input, padded cap and nonmutation. Complete enumeration covers 65,536 masks × two conventions = 131,072 cases, comparing 10,081 hole entries in total. Exact partitions, membership, areas and boxes match throughout. Eight intermediate checkpoints and a rolling digest are retained. Validation.

The preregistered diagonal example has one hole under foreground8/background4 and zero under foreground4/background8. This illustrates why connectivity convention must be explicit; the sensitivity outcome is not a replacement primary answer. The padded canvas counts toward the200,000-pixel cap, with matching foreground cap and30,000-component cap.

| Gate | Result |
|---|---|
|G1 ten scientific fixtures|PASS|
|G2 exact independent full enumeration|PASS;131,072 cases|
|G3 declared diagonal-escape contrast|PASS;1 versus0|


An ancillary retention check found that the E355 test fixture source had not been individually pinned in its original registration or report manifest. Its earlier nine-pass execution record remains, but the exact old fixture-source version cannot be retroactively established. The current fixture source is now preserved and its nine synthetic checks pass against the unchanged sealed comparison module. This is retrospective qualification; original E355 registration/results and E364's preregistered tests remain unchanged. The failed assumptions and their source versions are retained. Provenance limitation.

## Interpretation and next source test

A digital hole depends on the mask, resolution, threshold and connectivity. It may be a loop inside a sign, noise, a junction or an artefact; multiple loops need not imply multiple letters. Qualified arithmetic cannot establish physical sign boundaries or meaning. E357/E359 count failures, E360/E361 shared-stroke uncertainty and native E362/E363 limits remain unchanged.

The next separately registered test will apply the feature to the entire printed key and a mechanically fixed known historical word, preserving all settings and uncertainty. Native use will require explicit source/physical scope; nothing here opens VAL/FINAL or establishes a language.

## Plain-language explanation

**Question.** Can the computer reliably count enclosed spaces inside a black-and-white shape?

**Approach.** We compared two independent methods on every possible small image and checked cases with open, closed and diagonally connected shapes.

**Findings.** The methods agree exactly. Diagonal connections can change the count, so both conventions remain recorded.

**Limitations.** A counted loop is not necessarily a character. Photograph quality and ink thresholds can change which loops appear.

**Next step.** Check this feature on known historical printed and handwritten material before treating it as useful evidence about Voynich signs.
