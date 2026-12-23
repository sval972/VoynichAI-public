_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2432 | The opening initial did not improve the forecast of passage length

22 December 2026 · Exploratory development · Closed

**Retire this forecast.** Given a marked opening already known to continue into its second row, adding its first letter to the layout information made the later boundary harder to predict on average in both readings. The result varied by gathering. This is a result about recorded boundaries at one selected cutoff. It does not tell us what a passage was about or rule out other opening conventions.

[Admission and prior evidence](../experiments/MARKED_EXTENT_SUPPORT.md) · [Lock](../experiments/E2432_EXTENT.md) · [Controls](marked_openings/tablesB.md) · [Forecast tables](marked_openings/extent.md) · [Audit](marked_openings/README.md)

## What the forecast knew


For each gathering in turn, train two penalized logistic forecasts on other gatherings, with equal total training weight per sheet. Use row-one layout, count, width and location variables and the recorded hand, section and variety. Only the second forecast also sees the first literal letter, with all 25 alternatives. No membership, features or weights from E2431. No later wording, lengths, remaining page size or number of other starts. The score is the log₂ probability given to the actual outcome, averaged by sheet. Higher is better.

|Reading|Short / long|Sheets|Layout|With initial|Gain in bits|Disruption fraction|
|---|---:|---:|---:|---:|---:|---:|
|IT|235 / 165|41|−.79335|−.82151|−.02816|23/200|
|ZL|179 / 102|39|−.89186|−.97826|−.08640|100/200|

Both missed +.01 and the .05 disruption benchmark. Reassignment within sheet and first-segment length bin could move 339 IT and 238 ZL initials. Across 199 draws 178–222 and 110–145 actually changed per draw. Ties with the observed gain numbered zero, identity counted once. Shared sheets and editorial choices preclude a population test.

No single evaluation-sheet deletion restored positivity. With fixed predictions 12/13 IT and 13/13 ZL gathering deletions remained nonpositive. A full refit without gathering 20 did improve scores by .02780 and .01370 bits. That gathering alone contributed 242 and 179 observed openings on six sheets. Its held gains were −.2937 and −.4999. Changing the population cannot rescue the frozen comparison.

## Did the failures depend on hard cases?

The 272 openings observed in both readings gave −.0476 and −.0928 bits. A verified preceding break gave −.0633 and −.1707. Strict openings and each split were also negative. Across sheets the observed long fractions were .711/.706. Adding the initial moved the average forecast from .749 to .757 IT and .775 to .784 ZL. Brier loss increased from .190 to .193 and .204 to .221.

On 20 IT and 15 ZL sheets with both outcomes, gains were −.1249 and −.2395. Correctly ranking the longer opening earned 835 versus 842 of 1,639 IT pairs and 332 versus 286 of 771 ZL pairs (layout then added, ties half). Equal-sheet ordering credit fell from .658 to .601 and .533 to .499. Pair counts reuse openings.

## Missing outcomes

Exposure accounting distinguishes interruption of continuity, placement failures and possible page ends. Numbers below are attainable lower and upper gains with **fixed** predictions. Choose the worse or better of two outcomes independently at each missing position. Recompute denominators on every sheet, retaining known outcomes. Each coefficient on a row is positive, so these extremes are sharp under unrestricted missing answers. Some assignments may be physically impossible. They give no bound on refitted models.

|Added censored openings|IT count and gain range|ZL count and gain range|
|---|---|---|
|Last indexed row only|18, −.03577 to −.02006|13, −.08578 to −.07934|
|Other unresolved joins only|33, −.19645 to +.00158|22, −.13223 to −.05426|
|All|51, −.20290 to +.00857|35, −.13159 to −.04794|

Even the most favorable completion of all missing answers falls below the +.01 requirement in both editions. A last indexed row need not be the physical page end.

## Checks and disposition

On the observed layouts each view and both jointly detected 20/20 very large planted effects (conditional Wilson range .839–1). An independent initial produced one IT call and none ZL or jointly. A length-correlated proxy produced none. No fold collapsed. These few simulations cannot certify small-effect sensitivity. Tests changed future spellings and held outcomes, checked missing-answer extrema by enumeration and verified all documentary disruptions with a separate encoding and solver. The [tables](marked_openings/extent.md) preserve all omissions and per-gathering diagnostics. No alternate cutoff, rating change, follow-up or confirmation.
