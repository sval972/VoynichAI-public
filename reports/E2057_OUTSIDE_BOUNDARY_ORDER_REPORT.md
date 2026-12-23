# E2057 — Outside boundaries do not improve the tested word-order forecasts

## Plain-language summary

We took neighboring pairs of different words with the same recorded
lengths and coarse spelling flags. We supplied the two words, their
positions and the words immediately outside them, then asked which
of the two possible orders the manuscript uses. One forecast used
position alone. A second added the spelling junction between the two
words. A third added the two outside junctions. The third forecast
scored worse on average than the second in all four panels, with
uncertainty around those differences. All three also scored below
equal odds on average. The next study shifts from placing known words
to explaining how related spellings come to share a page vocabulary.

## Frozen comparison

The check retains 682 and 1,575 strict lines and 5,682 and 14,251
original words. It considers 3,636 and 9,526 original contiguous
four-word windows. Of those, 134 distinct matched pairs in 33 ZL
groups and 346 in 42 IT groups are scored. Another 45 and 111 distinct
slots contain identical words with a single possible order. The
remaining windows differ in supplied lengths or literal q/y flags.
Each fitted table excludes the entire scored physical fold.

The two exterior joins change probabilities in 110 ZL cases in each
map and 287/288 IT cases, with strict preference flips in 34/34 and
68/64. Every contrast passes support. Scores below are held equal-group
bits per qualifying pair. Central 95% ranges resample physical groups.

| Witness and units | Full minus inner | Full minus position | Inner minus position |
|---|---:|---:|---:|
| ZL typed | −.0171 [−.2440, +.1949] | +.0234 [−.1724, +.1881] | +.0406 [−.1331, +.1817] |
| ZL canonical | −.1045 [−.3966, +.2298] | −.0946 [−.3365, +.1208] | +.0099 [−.2233, +.1802] |
| IT typed | −.0479 [−.2558, +.1701] | −.0763 [−.2760, +.0857] | −.0284 [−.1496, +.0746] |
| IT canonical | −.0601 [−.2910, +.1882] | −.1408 [−.3622, +.0528] | −.0807 [−.2694, +.0599] |

No comparison clears the signed or equivalence rules.
The registered joint result is **OPEN**. The diagnostic absolute
score of an equal-odds forecast is −1 bit. The estimated means of the
fitted forecasts range from −1.2075 to −1.3669. This diagnostic did
not enter the frozen decision. The models concern specific trained
probabilities, and the result does not measure an upper bound on
possible use of surrounding words by other models. E1509's different
comparison with full context and exact coarse state remains closed.

## Audit and scope

Both original outputs agree at
`7286d98807b26cf8c6b694d9dfdc00cb9e641a99187ff3fb463447609c0cafbd` under freeze `32b42d1499bc95d48d321733bd3a40a01de9a4c0`.
Producer 3.16 s and auditor 3.86 s, peaks below 107 MiB. Output-only
verification reconstructs exact candidate probabilities, fit/held
identities, all support gates, score directions and receipt hashes.
Both new strict E008 TRAIN passes consumed and closed. No raw,
protected, image or external material entered.

Overlapping windows share data and are grouped by physical group.
The full text of both candidate words, positions and outside words is
supplied. This result does not recover an entire order, historical
direction, meaning or language. No independent intermediate
breakthrough follows.

[Protocol](../experiments/E2057_OUTSIDE_BOUNDARY_ORDER_PROTOCOL.md) |
Closure
