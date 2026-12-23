_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can we isolate the cards and test a paired forecast?

**No reader or manuscript run is ready.** The [five-sheet ceiling](PLANT_SWAP_DESIGN.md) fails the omission requirement. The [four historical images](../literature/notes/REED_PANEL_CUSTODY_20261221.md) remain in private custody, without safe subject masks. Only inventions went through the following packer and forecasts. No old practice card was read or reused.

## What an anonymous file can protect

Run python -I -B tools/plant_card_inventions.py. The [fixture](../tools/plant_card_inventions.py) handles five invented panels on four plates. It takes certified pixel boxes, denied regions, blocks and folds, no answer field. A single atlas plate must stay in one fold. Cropping before resampling keeps denied pixels from entering the interpolation kernel. Check a blank rim, fit proportions to rounding, center in a 384 × 384 square, regenerate an RGB raster from scratch, verify chunk types and checksums. The first geometry test measured only the upper part of the reference circle and failed. The corrected check isolates the black circumference from a separated colored stem across the entire output. Changing printed canaries, private PNG metadata and neighboring pixels left permitted bytes identical. The occlusion strip survived. Six negative fixtures refused duplicate enrollment, split plate, absent clearance, caption contact, clipping and neighbor contact. The code does not detect lettering or boundaries unaided. Contamination entirely within a mistakenly certified box could pass.

The packer returns an in-memory public payload and a separate private link. The executable tests have no answer key or file interface. The two invented packs use different deterministic orders and identifiers. **They still contain the same pixels**, linkable by hash. This is a test of a format, not independent custody. A production pack would need separate trusted assembly, unpredictable fresh permutations, restricted transfer of the public subset alone and matching authentication outside the observer. No keys, source titles, indications of prevalence, filenames from the collection, written alternatives or sheet labels. Return several heads, visible contrary, uncertain, obscured, or no plant separately. A missing or ambiguous apex cannot be counted as contrary. Report recognition, all planned cases, refusals and uncertainty separately. Neither opacity nor abstention proves absence.


## Invented held-sheet comparisons

[Specification and limitations](../experiments/PLANT_TOY_CONTRAST.md) · [Replay](../tools/plant_loso_toy.py) with python -I -B tools/plant_loso_toy.py. These are two artificial token channels with the same binary labels. Neither is an estimate for the actual readings. Scores are equal-sheet means of the improvement in log probability assigned to the correct label, in bits per retained side. A gain is possible even if the extra model still predicts poorly.

|Construction|Pairs, sheets|IT-like gain|ZL-like gain|Assignments tying or beating observed, each view|Range over single-sheet omissions IT, ZL|
|---|---|---:|---:|---:|---|
|No lexical cue, all fair orientations|9, 5|0|0|32/32|0, 0|
|Label fixed by metadata|9, 5|0|0|32/32|0, 0|
|Token carries label|9, 5|0.879505|0.879505|2/32|0.635337–0.886864, 0.635352–0.886866|
|Opaque unique tokens and incomplete pairs|5, 4|0.067413|0.067928|10/16|−0.022953 to 0.100783, −0.021781 to 0.101067|

Each fit omits the entire held sheet including both faces. Fit all coefficients, vocabulary, categories and scaling anew on the other sheets under each reassignment and each outer deletion. The numerical checks compare class log ratios independently, finite-difference derivatives of an independently summed objective, swaps by physical indices, invariance to changing held labels, and frozen training columns and scaling when injecting held-only values. With no signal the test covers all equally likely independent sheet flips of opposed labels. Each orientation has an equally likely mate with the held grade reversed and identical inputs. The metadata-only fit predicts every held binary choice correctly in its original layout. With constant word presence, adding vocabulary changes nothing under any swap, including every four-sheet deletion (16/16 tied).

In the planted example, all five sheet gains were positive (about 0.705, 1.142, 0.705, 1.142, 0.705). All five omissions gave 2/16 inclusive tails per view. With one of each binary label in every face pair, flipping all sheets complements every label. For any fixed training design, replacing y by 1−y and every coefficient by its negative preserves logistic loss and the quadratic penalty. Strict convexity gives the opposite fit. Both held log scores are unchanged for every fold. Complementary flip vectors therefore tie, so even the full five-sheet comparison here cannot do better than 2/32. This symmetry need not hold with concordant pairs.

In the last example uncertainty, obscuration, no plant and an unmatched side remove four face pairs, one sheet entirely. One retained sheet has tied labels. Its flip doubles multiplicities, yielding eight distinct labelings among 16 assignments. Omitting each remaining sheet in order gives 6/8, 4/8, 8/8 and 4/8 in each channel. Unique training terms can alter fitted nuisance weights even with no recurring vocabulary at test. A small positive average need not indicate transfer.

A sheet block handles face reuse. It does not justify swapping earlier and later leaves, correct selective survival, or separate meaning from the effects of page design, template, plant size and room for text. These tests qualify only the arithmetic and failure modes. No new study or update to the language hypotheses.
