_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Cycle 70 review — Separating local order from side-wide q-count dependence

4 November 2026. Six-block review after E1425.

## Plain-language account

The prior cycle found that neighboring lines contain related
`q` counts. This cycle tested whether that association depends
on exact line order. Most of the gain survived shuffling
interior lines. A model with constant dependence across a
run beat line reset and did at least as well as the distance-
decay model in both point estimates.

The cross-run comparison initially stopped at a software audit
error. A separate check reproduced the arithmetic from the
saved results. A new fully audited comparison on Currier-labeled
lines found that a side-wide state still improved the forecasts.
The tested Currier adjustment did not improve its own baseline,
so the result leaves open whether a simpler adjustment can
explain part of the side-level signal.

| Block | Evidence | Decision |
|---|---|---|
| E1421 | Endpoint-preserving shuffles retain nearly all the original gain. | Treat verified order as a weak explanation on this panel. |
| E1422 | Constant run dependence beats reset at the same immediate pair law as decay. | Test dependence across complete runs. |
| E1423 | Producer favors a side state. Audit stops at a serialization mismatch. | Preserve original failure and close inputs. |
| E1424 | Independent decimal calculation reproduces saved estimates. | Treat it as arithmetic verification, with extraction out of scope. |
| E1425 | Audited side gain survives the tested adjustment. The adjusted independent-run model scores worse. | Screen one simpler Currier odds shift before attributing the residual. |
| Review | No intermediate breakthrough. | Prioritize a stronger baseline and freeze a stop on further adjustment variants. |

Keep prior exact scopes closed. The next candidate must evaluate
whether the simpler adjustment improves counts on other folios.
If it does not, park the Currier attribution branch. The positive
side-state result is evidence on reused training folios and
related transcriptions. It does not establish a historical
95% remaining. No secondary limit was reported.
