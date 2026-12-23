# Two incorrect Dutch wind roses retained every predicted component

26 November 2026 · E2370 · Closed at historical calibration

On a sixteen-point wind rose, an intermediate name can combine its neighbors: for example, one historical Italian plate puts *Greco Tramontana* between *Greco* and *Tramontana*. The Voynich drawing on f69r has sixteen separately marked phrases on the outside. Before scoring that ring, we tested whether spelling alone could distinguish authentic charts from ones with the half-wind labels moved one station clockwise or counterclockwise.

Each of the eight principal stations had to contribute the same three-letter component to both neighboring half-winds. To count a half-wind, its two neighboring components had to be different and occur without overlap. The frozen rule required at least six of eight. It allowed word spaces to change and tested both possible starting parities.

| Original chart | True half-winds supported | Shifted one station left | Shifted one station right | Random shuffles reaching six |
|---|---:|---:|---:|---:|
| Myritius, 1590, Italian names | 8 | 0 | 0 | 0/200 |
| Clüver, 1629, Italian names | 8 | 0 | 0 | 0/200 |
| Clüver, 1629, Dutch names | 8 | 8 | 8 | 0/200 |

The Dutch chart explains why the targeted wrong controls mattered. North, east, south and west recur inside several principal names as well as inside the intervening directions. Moving the intermediate names one step can preserve enough of those pieces to receive the maximum score. A random reordering usually destroys that local structure. Both wrong rotations of the Dutch names therefore passed even though none of the 600 random historical shuffles did.

At the sixteen manuscript phrase widths, the measure recognized all 200 planted two-neighbor systems and rejected all 200 paired one-neighbor alternatives. An independent implementation enumerated compatible component choices and reproduced every score, including both wrong Dutch results. The historical failure closes the rule under the preregistration. **The sixteen actual Voynich phrases were never scored.** No meaning, compass orientation or conclusion about whether the drawing depicts winds follows. The broad ratings remain 2/5, 3/5, 3/5 and 3/5.

[Preregistration](../experiments/E2370_HALF_WIND_COMPONENTS.md) · [Exact results](../results/E2370/calibration.json) · [Original Dutch chart](https://archive.org/details/philippicluverii00clve_4/page/n35/mode/1up)
