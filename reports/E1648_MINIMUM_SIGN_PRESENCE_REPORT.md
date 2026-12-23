# E1648 — Fixed piece probabilities force too much joint i/e presence

## Plain-language account

Several spelling models predicted too many words containing
both i and e. We kept the same width choices and spelling
probabilities for each piece, but allowed the pieces to depend
on each other however they liked. An exact construction reaches
the smallest possible rate of words containing both signs.

The minimum is still about 19–20 per 1,000 words. The observed
rates are about 11 and 8 in the two transcriptions. Both gaps
clear the frozen criterion. Changing only the way pieces are
combined therefore cannot match this expected rate at the
fitted widths. Next separate the spelling probabilities learned
from complete pieces from the positive background that assigns
odds to unfamiliar pieces.

## Frozen evidence

Equal physical-group rates per 1,000 retained words.

| Witness | Observed both | RESET both | Sharp minimum both | Minimum minus observed [range] |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | 11.256 | 45.090 | 18.912 | 7.656 [2.666,11.866] |
| IT EVA | 7.633 | 44.194 | 20.022 | 12.390 [9.312,15.203] |

Both point gaps exceed five and both lower endpoints exceed
zero. This is a bound on expectations, with descriptive
group ranges. The extremal construction also concentrates
i and e into fewer separate words. Its marginal rates are
reported in full and do not provide a calibrated alternative.

The constraint complements E1643's separate ii shortage.
Both apply under the fixed width prior and complete piece
marginals, even when within-word dependence is unrestricted.
The result does not identify an alphabet, historical piece
law, meaning or certified breakthrough.

All exact menus, piece categories, group rates and baseline
values agree. Maximum audit difference 5.329e-15. Producer
4.88 s and auditor 9.20 s, under 95 MB. Four phase-matched
derived TRAIN artifact passes closed. No direct E008, protected,
raw, image or outside input. See the
[protocol](../experiments/E1648_MINIMUM_SIGN_PRESENCE_PROTOCOL.md)
and closure.
