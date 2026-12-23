# E138: A single distance cutoff cannot retain all known shapes and refuse all unsupported ones

2026-10-01. [Protocol](../experiments/E138_abstention_protocol_v1.md), all decisions, [summary](../results/E138/v1/summary.json), figure, [verification](../results/E138/v1/validation.json).

## Fixed-rule result

Both centered representations use the cutoff equal to their largest correctly recognized known-control distance: tau=460/4096=0.1123046875. Both retain all360known shapes. The primary readiness prediction fails for both: old resize accepts3/11unsupported controls; aspect-preserving resize accepts1/11. The unchanged gate rejects three constant blanks; the cutoff rejects the three textured blanks in this finite reused set.

The old method retains the three exact stem collisions from E137 at distance0. The aspect-preserving method retains the unfamiliar plus mark as stem at368/4096=0.08984375, closer than the most distant genuine known examples. The maximum-known distance is attained by thirty eroded ring controls. The plus score lies inside that known score range.

Therefore no closed single-distance cutoff can keep every known example and reject all unsupported ones here. Acceptance uses distance<=tau, so equality would also prevent strict separation. This is a finite deterministic overlap certificate, not an estimated population false-positive rate. There were no threshold adjustments, per-class rescues, deleted controls or selected subsets.

|Endpoint|Old resize|Aspect preserved|
|---|---:|---:|
|Correct known retained|360/360|360/360|
|Unsupported accepted|3/11|1/11|
|Minimum unsupported score passing old gate|0|0.08984375|
|Largest known score|0.1123046875|0.1123046875|
|Strict distance separation possible|No|No|

## Interpretation and limits

Observation: unsupported shapes can score at least as well as genuine known variations. Inference: this score and one global threshold cannot meet all-known retention plus complete refusal on these controls. This does not prove every possible image representation or classifier fails. No handwriting, script sound, language or translation has been tested.

All E136/E137controls were already exposed and reused adaptively. The original primary predictions/failures remain immutable. Rejecting the three textured blanks with this cutoff does not establish general blank-background safety. The exact collision demonstration and unknown-shape failure both remain relevant.

Forty-one correctness fixtures and independent verification check742source-score links/decisions, two exact cutoffs and24new aspect-blank distances; all8,191 prior hashes pass. The scientific readiness fails while code correctness passes. The scientific plot was reviewed; its first legend placement is preserved separately. Full project-state history was archived before condensing the live state. No manuscript access, fitting, GPU or Azure use occurred; final26native test remains closed.

## Next action

Keep both methods and cutoffs frozen and measure transport to a separately registered synthetic nuisance grid with new rotations, shears, blur, contrast and background slopes. This can expose missing robustness; it cannot solve already demonstrated unknown-class ambiguity. No same-set cutoff tuning. [Next design](../experiments/E139_design_brief.md).

## Plain-language explanation

We tried a simple rule: accept a picture match only if it is at least as close as every genuine known example. That keeps all the known shapes, but still accepts unfamiliar ones.

Even after preserving proportions, an unfamiliar plus sign looks closer to the stem reference than some genuine, thinner ring examples look to their own reference. Moving one cutoff cannot keep all the good examples and reject that false match at the same time.

Next we will freeze this rule and test new picture distortions. The purpose is to learn where the method fails, not to turn a good-looking picture match into a Voynich reading.
