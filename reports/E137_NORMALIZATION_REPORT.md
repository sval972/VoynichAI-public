# E137: Different source shapes can become exact visual matches after stretching

2026-10-01. [Protocol](../experiments/E137_normalization_protocol_v1.md), constructed controls, adaptive replay, [summary](../results/E137/v1/summary.json), figure, [verification](../results/E137/v1/validation.json).

## Explicit counterexample result

Five artificial marks outside the fixed four-class reference set were constructed after E136. Horizontal bar, wide vertical bar and solid square are different original masks, but their tight filled bounding boxes all become a48x48filled square under independent-axis resize. The existing stem template becomes the same square. These three controls therefore have exactly zero squared distance to stem and pass the unchanged foreground gate. The registered existence prediction passes.

This is a mathematical information-loss demonstration, not a random-sample discovery or new normalization theory. The prelock vertical/horizontal fixture exposed the basic collision; the full five-control records and scores were frozen/run afterward. Exact normalized pixel equality is stronger than merely looking similar, but it concerns this particular transform and artificial shapes.

|Endpoint|Independent-axis resize|Aspect-preserving resize|
|---|---:|---:|
|Unknown controls with exact reference collision|3/5|0/5|
|Unknown controls falsely assigned a known class|5/5|5/5|
|Correct replayed known controls|360/360 (E136)|360/360 (adaptive replay)|

Preserving aspect ratio removes these three exact collisions and retains perfect recognition on the reused E136controls. It still forces all five unknown marks into the four known classes. Shape representation and unknown-class refusal are separate requirements. No distance cutoff was chosen here, and the earlier textured-blank failure remains.

## Scope, correctness and next action

The five examples are deliberately constructed geometric controls, not real characters or representative handwriting. Whether related marks share an actual script value is not tested. No native glyph identity, sound, allograph, language or botanical label is accepted. The360known-control replay is adaptive, previously exposed evidence; no new prospective generalization claim.

Thirty-two fixtures cover prior controls plus empty support, bounds, orientation, rounding, translation and exact collision behavior. Independent verification checks five original masks, ten exact normalized images, forty unknown-control distances,360replayed controls and1,440replay distances; all8,153 prior hashes pass. No manuscript pixels/text, source downloads, model fitting, GPU or Azure resources were used. Final26native test remains closed.

Next audit whether any single distance cutoff can retain all these known controls while rejecting every available unknown/blank example. Freeze the separation rule before reading threshold values, preserve adaptive status, and report impossibility or overlap rather than tuning until apparent success. [Next design](../experiments/E138_design_brief.md).

## Plain-language explanation

We found a concrete example of how picture processing can create a false match. Stretching a short horizontal bar, a tall thick bar and a square into the same-size box makes them identical. The comparison program then treats all three as the same reference shape.

Keeping each shape's proportions fixes those exact matches. But the program still gives every unfamiliar shape one of its four known names, because it does not yet know when to refuse an answer.

This helps explain why a visually convincing match is not enough to read the manuscript. Next we will check whether a clear refusal rule can separate the known examples from the unsupported ones. None of these artificial marks has been assigned a Voynich meaning.
