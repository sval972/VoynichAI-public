# Most single-swap keys also pass the historical spacing rule

**319/325** two-letter swaps pass on Guizot and **318/325** pass on Sallust. Even among swaps that change at least 40 decoded positions, 171/177 and 170/177 respectively still pass. This leaves 101,442 of 105,625 independent pairs of wrong swaps passing both authors. These are exact counts over related key changes on two exposed works. They show how little a successful spacing test alone identifies about an alphabet.

| Decoded letter positions changed per author | Guizot passing / tested | Sallust passing / tested |
|---|---:|---:|
| 0 | 6/6 | 10/10 |
| 1–9 | 52/52 | 33/33 |
| 10–39 | 90/90 | 105/105 |
| 40 or more | 171/177 | 170/177 |

All four suffixes kept their original coverage. Per swap the altered letters ranged from 0 to 152 in Guizot and 0 to 122 in Sallust. Each key produced 572 pair probabilities per author. Across 325 keys, 27,403 probabilities changed in Guizot and 27,605 in Sallust. The other 158,497 and 158,295 probabilities were identical to the original. Of the changed probabilities, 27,403 and 27,362 respectively had assessable grades. Only swaps of two unused letters left *every* probability unchanged. None of the 650 keys tied a comparator in any of the five author comparisons.

Relative to the original letters, Guizot's Brier loss rose on 307 keys, tied on 6 and fell on 12 (change −0.001575 to +0.084013). Sallust's loss rose on 310, tied on 10 and fell on 5 (−0.000109 to +0.053895). The original forecast commitments and per-suffix losses reproduced exactly. Every wrong-key arm retained the original language choice and applied the same swap throughout all four suffixes. The comparison concerns prediction of edition whitespace. Full-key accuracy still needs an independent letter grade. All per-key counts, losses and ties · [Frozen rule](../experiments/PRACTICE_SPACE_KEY_SENSITIVITY.md)
