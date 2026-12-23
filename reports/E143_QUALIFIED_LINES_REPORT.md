# E143: A qualified line-export development contract

2026-10-02. [Protocol](../experiments/E143_qualified_lines_protocol_v1.md), all 65 rows, [summary](../results/E143/v1/summary.json), [verification](../results/E143/v1/validation.json).

## Result

The frozen whole-line rule retains 42 of 65 source rows and excludes 23. Exactly one String is required; editorial delimiters or any character outside the declared Hebrew-letter/aleph-lamed-ligature/ASCII-space inventory exclude the complete line. Original strings, raw byte spans, codepoints and reasons remain in every row. Nothing was deleted inside a line, normalized, repaired or merged. The unresolved Latin z remains excluded, not corrected.

The two rectangle-overlap components were fixed before eligibility: component 0 has 33 source lines and 19 eligible fit lines; component 1 has 32 source lines and 23 eligible development lines. All 65 original masks were checked; there are zero cross-component shared pixels. The engineering prediction passes. Source rectangles and mask references remain distinct; no model inputs were resized or trained.

This is one previously exposed page, with an already exposed transcription. Its groups are adaptive development groups, not independent manuscripts or pristine evaluation. The target is agreement with a supplied editorial export. It is not physical character identity, pronunciation, atypical final-form policy or evidence about the Voynich language. E083 G3/G5 and independent reader verification remain open.

## Verification and next step

Twenty-two fixtures pass. Independent source-DOM/span reconstruction verifies all 65 exact targets, 42 eligible rows, 23 retained exclusions, group membership and full-image support separation; 9,285 prior hashes pass. No new source, native data, GPU or Azure use occurred. The final 26 native test groups remain closed.

A bounded CPU sequence-recognition control is now possible without pretending that each character has a box. First verify its mathematical loss/gradient against tiny exhaustive known answers, then freeze preprocessing, learning budget and shuffled-label/blank-image controls before any fit. A failed recognition control must remain a failure; do not tune against this development column until it becomes a claimed success. [Next design](../experiments/E144_design_brief.md).

## Plain-language explanation

We now have 42 complete lines that can be used without guessing how to remove editorial notes. Nineteen are assigned to fitting a model and 23 to checking it. Overlapping lines stay together, so the same image pixels cannot leak across the split.

The supplied text is a useful practice answer, but it may simplify what the scribe actually drew. Also, both columns have already been seen, and they come from one page. A good score would therefore be a software development result, not proof of general handwriting accuracy or a Voynich reading.

Next we will check the mathematics needed to learn whole lines without individual letter boxes. Then we can run a small, fixed learning experiment with deliberately wrong image-text pairings and blank pictures as controls.
