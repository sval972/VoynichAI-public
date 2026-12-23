# E1709 — A simple width code creates sharp stopping but misses local alternatives

## In plain language

We encoded a known historical text in two ways. The first always
wrote one chosen letter as a double mark. The second used one
copy of the same mark for one letter and two for another.
Both can make a run stop sharply after two marks. Across 1,352
ordered pairs, even the best successful duration codes gave too
few within-page spelling conflicts. The best rates were about
10% and 6%, below the 15% target.

Some codes also made distinct source words indistinguishable
in the written form. The candidates with the largest relevant
conflict rates had no such observed collisions. The result
separates the ability to create the duration effect from the
ability to create both features in this particular text. The
next manuscript study will ask whether neighboring words help
predict which run length occurs at the same spelling scaffold.

## Frozen evidence

NO_WIDTH_CODE_WITNESS, byte-identical complete audit. Each
historical reading has 55,558 retained word occurrences,
with 13,822 abbreviated and 13,296 expanded source types.
One or both criteria remain unsupported for several candidates.
The duration threshold is D >= .40, the conflict floor >= .15.

| View | Code | Enumerated / supported | Duration clears .40 | Maximum floor with that duration | Codes with actual word collisions |
| --- | --- | ---: | ---: | ---: | ---: |
| facs | doubles | 26 / 23 | 23 | 1.286% | 0 |
| facs | collapse | 650 / 644 | 222 | 10.043% | 223 |
| dipl | doubles | 27 / 24 | 24 | 0.641% | 0 |
| dipl | collapse | 702 / 696 | 248 | 5.964% | 240 |

Among COLLAPSE candidates satisfying D, the largest floors
come from literal í as one mark and i as two. D is .690648
abbreviated and .736863 expanded. The floors are .100432 and
.059644. These two candidates incur zero observed word-only
oracle errors. The maximum forced errors across all COLLAPSE
codes is 125 abbreviated and 989 expanded. The abstract code
always permits an ambiguity between two instances of the first
symbol and one instance of the second. No candidate meets the
floor margin in either reading.

The first and optimized invented runs both passed, with identical
outputs. The optimized audit cut invented wall time from 39.8 s
to 34.0 s. Native phases took 94.3 s and 97.8 s, under 255 MB.
Two exact E013 derived historical passes closed, no protected or
native manuscript data, raw, images, outside access or retry.
No result from E1708 entered this design. No language, physical
code or certified intermediate breakthrough is inferred.

[Protocol](../experiments/E1709_FIXED_WIDTH_CODE_CONTROL_PROTOCOL.md)
and closure.
