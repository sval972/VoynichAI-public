# What changes when every manuscript line can use its own dictionary?

## Plain-language account

We gave each of 501 manuscript lines its own word dictionary and allowed every historical line to move to whichever manuscript line of the same length fit best. The only surviving clue was where words repeated *within* a line. A pair of samples from the same historical work also differs in its patterns, so we measured that discrepancy before interpreting a mismatch with the manuscript.

When different source words had to keep different spellings, all twelve Latin samples showed more unmatched lines against the manuscript than any pair of Latin samples showed against each other. The smallest excess was **2 lines in FSG, 10 in ZL and 11 in IT**, below the registered requirement of more than 25 lines in every reading. Once different source words could share a spelling, **none of the Latin samples exceeded the largest within-Latin difference** in any reading. Unmatched lines alone would have overstated the evidence.

| Reading | Distinct codes, Latin to manuscript | Distinct codes, Latin to Latin | Mergers allowed, Latin to manuscript | Mergers allowed, Latin to Latin | Sentence and gap restarts plus mergers, Latin to manuscript |
|---|---:|---:|---:|---:|---:|
| FSG | 109–125 | 69–107 | 49–85 | 42–94 | 9–18 |
| IT | 112–123 | 61–101 | 49–82 | 41–90 | 5–23 |
| ZL | 108–116 | 64–98 | 44–83 | 35–93 | 5–23 |

Every number is the exact minimum count of unmatched lines out of 501 under its specified rules. The first two columns enforce a one-to-one word dictionary privately within each line. The last model permits a further change of dictionary wherever the historical edition begins a new sentence or has a gap in eligible token indices. For this most permissive model the within-Latin ranges were 6–24, 5–32 and 3–25 in FSG, IT and ZL. A fit with a different dictionary for every line supplies no consistent cross-line readings.

The seven Gothic samples per layout were below the eight-sample requirement. With distinct codes their manuscript mismatch ranges were 112–139 FSG, 114–136 IT and 106–125 ZL, overlapping same-work ranges of 94–136, 98–136 and 101–124. None of the three models passed the registered material comparison in any reading or source. These are specific edited historical works placed into manuscript line lengths. Neither language is identified or excluded.

A compressed maximum-flow audit independently reproduced the optimum for every manuscript and same-work comparison. The line matchings, original aligned geometry, exact within-line constraints, comparison sample starts, and all 132 ordered Latin and 42 ordered Gothic controls per layout are saved. [Protocol](../experiments/E2303_PRIVATE_LINE_CODES.md), freeze `449d9af44b49f202c98af7320e5268ba8b715dd2`. Result, SHA256 `ea750564eb6449469885f37915638fb8dd2e871846f5d297df60bdb018cf0f0b`.

The next test carries the E2300 all-period boundary constraint unchanged to the separately authorized, previously evaluated EVA pages. A separate TRAIN question will examine how much a change of work or genre alters historical calibration, using the previously indexed medical development comparator if its scope permits. This direction was chosen before any new validation read.
