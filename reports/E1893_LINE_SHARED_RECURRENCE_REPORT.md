# E1893 - A shared line influence forecasts better and still misses recurrence

## In plain language

The two models used the same spelling probabilities for each slot.
One linked adjacent known words. The other drew one familiar word
within a line and let it influence both nearby and distant words.
Both generated the familiar word identities themselves.

The model with a shared influence predicted held spellings better
in both transcriptions. The two models miss different patterns.
The adjacent model gets close to the observed rate of both kinds of
nearby matches but falls short for distant ones. The shared model
gets closer on distant pairs and generates too few nearby ones.
The next test will ask whether the excess across gaps remains once
each page's existing vocabulary is accounted for.

## Frozen evidence

All calibration and support gates pass, and both readings match
the E1892 geometry and adjacent counts. ZL has 2,560 adjacent and
8,143 distant familiar pairs in 43 groups. IT has 7,481 and
26,655 in 45 groups. Rates give physical groups equal weight.

| Witness | Adjacent model vs IID | Shared model vs IID | Shared vs adjacent |
|---|---:|---:|---:|
| ZL | +.02171 [.00755,.03770] | +.04180 [.02775,.06063] | +.02008 [.00934,.03081] |
| IT | +.01641 [.00653,.02673] | +.03909 [.02838,.05032] | +.02269 [.01615,.02923] |

Scores are bits per original noninitial slot. The shared model
clears both forecast margins at the point and after every deletion
in both readings. Its minimum advantage over the adjacent model is
+.01751 in ZL and +.02095 in IT after deletions.

| Witness and event | Observed | IID median | Adjacent median | Shared median |
|---|---:|---:|---:|---:|
| ZL adjacent edit | .06769 | .03312 | .06495 | .05346 |
| ZL adjacent exact | .02003 | .00631 | .02237 | .01101 |
| ZL distant edit | .05830 | .03284 | .03019 | .05650 |
| ZL distant exact | .01336 | .00640 | .00631 | .00782 |
| IT adjacent edit | .06268 | .03483 | .05962 | .05490 |
| IT adjacent exact | .01842 | .00697 | .01600 | .01023 |
| IT distant edit | .04838 | .02510 | .02730 | .04283 |
| IT distant exact | .01399 | .00485 | .00486 | .00877 |

The adjacent model passes both adjacent rates and no distant rates.
The shared model passes ZL distant edits only. IT distant edits miss
the .005 tolerance by about .00055, and distant exact rates in both
views miss it by about .00053 and .00022. These are finite-cohort
medians from 19 cohorts. The result is **LINE_SHARED_RECURRENCE_OPEN**.

The analysis supplies editorial widths, geometry and familiarity.
The distant panels include every nonconsecutive familiar pair on a
line, with no adjustment that equates their shapes to adjacent
pairs. Each model sees the actual geometry and is evaluated against
the same events. Its result does not distinguish a shared line
effect from a shared page vocabulary or identify a writing mechanism.

## Audit and closure

Independent AUDIT_PASS with maximum difference 1.39e-17.
Producer 47.2 seconds and auditor 59.9, both below 149 MiB.
Both exact TRAIN passes closed. Output hashes and the E1892 matched
adjacent events were verified. No protected data entered.
[Protocol](../experiments/E1893_LINE_SHARED_RECURRENCE_PROTOCOL.md)
and closure.
