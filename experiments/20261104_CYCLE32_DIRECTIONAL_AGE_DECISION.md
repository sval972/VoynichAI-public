# Cycle 32 — Does the hidden-boundary age gain depend on scan direction?

E1219 found that the advantage of indexing by the end rather than the
start of a word changes when the supplied neighbors are switched to
the other side. Those predictions knew word length and boundaries.
E1228 found that age-aware spelling helps predict fully unspaced lines
in the recorded scan direction. E1229 found that conditioning on the
letters removes the earlier shortfall in expected repeats, with
calibration unresolved. These results leave open whether the age
effect in fully unspaced lines is tied to one scanning direction.

| Candidate | Competing predictions | Decision |
| --- | --- | --- |
| Matched mirrored local models on unspaced lines | If the apparent age gain reflects a roughly direction-neutral edge structure, indexing by age should help about as much in both directions. If the fitted information depends more on one edge and its preceding context, the gain over a direction-matched pooled law should differ. | Select. Same glyphs, leaf folds, withheld information and model freedom. The comparison changes what an explicit scan-local description has to explain. |
| Add a repeat preference to the inferred cuts | A preference for repeated adjacent words should help if the current local law still systematically underestimates them after seeing the letters. It may worsen already excessive posterior totals. | Park. The calibration result does not motivate a blanket positive repeat tilt. |
| Resolve exact full masks in the current direction | A better likelihood can imply improved exact segmentation, or the gain may remain distributed across several plausible masks. | Defer. E1227 already distinguishes these outcomes in the supplied-opening setting. The directional contrast answers a different structural question. |

Reverse the **grouped glyph sequence**, not the spelling of a grouped
unit, and reverse the annotated word order and within-word unit
order for fit events only. The reverse opening is the original last
word, and its glyphs remain part of the input. Its cut is hidden.
Use the same local parameter families and smoothing, including the
same common uniform-context opening rule applied to each direction's
pooled model. Refit only the reversed fold models. Reuse archived
forward E1228 evidence after checking cohort identity and count priors.
Use paired physical groups and compare AGE_SEP over POOLED_FULL
gains in each direction. A contrast in age gain subtracts each
direction's pooled baseline. It cannot establish reading direction
or separate all historical mechanisms. Prespecify positive, negative,
equivalence and unresolved regions before reading new TRAIN payloads.

Do not derive or tune cut/length parameters from query lines. Retain
E1182/E1228 exclusions, including the external fit groups. Check all
exact histories, role boundaries, normalization, and reverse
involution on invented multi-character glyph units. Confirm that
the archived forward estimates and recomputed reversed results
refer to the same unspaced glyph mass and words-per-line cohort in
each witness. No raw or protected payload, outside source, new
image, or reopening of E1214. If exact reverse fitting or independent
verification is infeasible within the first two preparation blocks,
park the proposal with the specific obstacle. This packet opens no
payload.
