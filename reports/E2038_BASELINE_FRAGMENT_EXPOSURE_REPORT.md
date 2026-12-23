# E2038 — Legal replacement opportunities narrow the score gaps

## In plain language

A common spelling fragment can appear often because many
allowed words already contain it. We compared observed counts
with counts expected from the complete spelling baseline
before fitting fragment rules. One rule used separate
preferences for the removed and emitted units. A second also
favored certain pairs of fragments. The large losses from
using raw counts became much smaller. Neither adjusted rule
won. The next historical test asks whether the unique literal
replacement site matches the full region that was annotated.

## Held forecast evidence

The 680, 1,037, 4,677 and 6,677 multiple-candidate events
reconcile with E2037. The two adjusted laws differ on
679, 1,024, 4,675 and 6,654 of those events. Every panel
passes its support gate. Training observed and expected mass
agree exactly by fold and source before leaving each queried
short word out.

| Witness and units | FACTOR minus BASE | PAIR minus BASE | PAIR minus FACTOR |
|---|---:|---:|---:|
| ZL typed | −.0056 [−.0366,+.0245] | −.0021 [−.0470,+.0427] | +.0035 [−.0125,+.0193] |
| ZL canonical | +.0069 [−.0232,+.0349] | +.0112 [−.0222,+.0432] | +.0044 [−.0057,+.0136] |
| IT typed | −.0173 [−.0436,+.0039] | −.0295 [−.0665,+.0013] | −.0121 [−.0252,+.0005] |
| IT canonical | −.0166 [−.0345,−.0006] | −.0266 [−.0495,−.0047] | −.0100 [−.0184,−.0016] |

Scores are equal-group bits per eligible choice. Both
modified forecasts lose against BASE in canonical IT at
the all-deletions rule. Every PAIR–FACTOR test remains
open. The canonical IT point and its least negative
deletion are short of the .01 margin despite that interval.
There is no supported joint or separate preference winner.
The frozen outcome is **OPEN**. The candidate receives the
true replacement relation, the shorter word and both target
widths. These results do not assess which words get paired.

One additional exact observation helps localize the next test.
For a literal short and long pair, two feasible replacement
sites i and j with i less than j imply that deleting longer
position i+1 recovers the shorter word. The later site's
prefix includes the earlier input unit, and the earlier
site supplies the needed suffix. A replacement-only pair
therefore has a unique site. Output-only verification finds
one site in every stored observed pair. This property
concerns a possible literal edit. Full annotation or a
physical operation may still have a larger extent.

## Audit and scope

The two native archives agree at
`364b6ad4102a0ebf11c6d7074ad350435b0dbc5e704a19cc666f3508f042e739`, freeze
`33020a18e9ea23ce720eced5c1a826bb601e47b9`. Reconstructed
all mass checks, group effects, coverage and deletion decisions
from the new outputs. Both strict E008 TRAIN passes consumed
and closed. No protected source or result entered.

Producer 300.28 s and audit 573.04 s. Both exceeded the
respective estimates and stayed below the 720 s cap and
355 MiB. The initial invented run stopped on an overly
strict illustrative tolerance. The exact finite-smoothed
probabilities replaced that test. Its original failure, patch
and syntax check are preserved. Both complete invented
phases passed before the frozen actual study.

[Protocol](../experiments/E2038_BASELINE_FRAGMENT_EXPOSURE_PROTOCOL.md) |
Closure
