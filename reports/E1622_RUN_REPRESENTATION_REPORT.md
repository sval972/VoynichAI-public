_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1622 — The grouped notation folds every repeated i run into one unit

## In plain language

The previous test found many typed pairs of `i` and very few longer
runs. We traced the same typed signs through an existing notation that
groups some spellings into single units. This lets us check whether
the result also concerns repeated units under that notation.

Every run of two or more typed `i` signs lies within one grouped unit.
Most of those units also include a sign beyond the end of the run.
Neither recording contains a repeated `i` run that maps one for one to
identical adjacent grouped units. The same one-to-one loss holds for
repeated `e` signs, which usually combine without extending beyond
the literal run. The audit reproduced every trace. The original
statistical constraint still applies to literal spelling. It cannot
be carried over as a finding about repeated units in this convention.

The notation is reversible and was designed with knowledge of the
manuscript. The result therefore leaves the physical units open.
The next question is how much of the literal result survives if the
order of these grouped units is randomized within every word.

## Frozen results and closure

`RUN_REPRESENTATION_DECISIONS`, exact `AUDIT_PASS`, freeze
`e71d27e24e4eb92df84fe2b8356f95bb85e665a6`. Both signs meet
`LITERAL_REPEAT_MOSTLY_LOST_IN_GROUPING`, with zero preserved
multi-sign literal runs. The counts on exact shared tails require
agreement between both conventions.

| Sign | ZL repeated runs / groups | IT repeated runs / groups | Shared repeated runs / groups |
| --- | ---: | ---: | ---: |
| i | 546 / 41 | 1,342 / 45 | 326 / 40 |
| e | 706 / 31 | 1,751 / 39 | 428 / 30 |

The `i` trace has 535/1,306 end crossings and 11/36 pure groupings
in the full views. Every multi-`i` trace intersects exactly one
saved span. The exact shared runs split 321 crossings and five
pure groupings, with both conventions agreeing. For `e`, all
repeated runs are pure groupings except one ZL end crossing.
All literal totals match E1621.

The grouped code observed to expand solely to singleton `i` is E1
in each view. Its 18 ZL and 75 IT runs, and seven per shared view,
do not meet the registered duration support. Singleton `e` maps
to J1. All of its 1,533 ZL, 3,646 IT and 968 per shared view
grouped runs have length one, with exact moment discrepancy zero.
These diagnostics concern those grouped codes and neither repair
nor replace the literal analysis. No physical alphabet, language,
meaning or certified intermediate breakthrough.

Complete outputs are byte-identical, SHA256
`4c8cb41a0cadb0ecad219928af7bb19fcc23c64c1a2825c4d20f8b508a5c0860`.
Producer 1.78 s and auditor 2.01 s, under 115 MB. Two exact TRAIN
passes consumed and closed. No E1621 payload, raw transcription,
