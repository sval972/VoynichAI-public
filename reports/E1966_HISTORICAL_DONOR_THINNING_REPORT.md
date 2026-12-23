# E1966 - Deliberate line thinning in paired known writing

## In plain language

The Voynich result depended on how many other lines supplied the
donor spellings. We used a medieval manuscript with an understood
text and kept the same targets with abbreviations intact and
expanded. In both versions, dropping about half the donor lines
hid more of the repeated words from the model. The effect favored
the predicted direction, but removing one page reduced it below
the required threshold in each version. Both versions still had
more missing-donor repeats than the model's ceiling even when all
donor lines were supplied. That shows that this family of models
can also miss repeats in known writing. Next test a concrete
alternative that gives separate Voynich lines shared preferences.

## Frozen evidence

**HISTORICAL_DONOR_THINNING_OPEN**, byte-identical audit.
The study retained 1,948 of 3,870 available opposite-side donor
line events under THIN, using exactly the same mask in both forms.
All 123 page events, 246 held parts and 11,285 jointly familiar
target positions match E1960. There are 247,171 different-line
pair opportunities in each form. The support for a visibility
change passes in 122 pages for each form, with 103,065 and
90,385 same-width pairs in the abbreviated and expanded versions.

| Form | THIN observed absent repeats | FULL observed absent repeats | THIN excess | FULL excess | Decrease in excess, with 95% range |
| --- | ---: | ---: | ---: | ---: | ---: |
| Abbreviated | 897 | 615 | 2.247 | 1.229 | 1.018 [.674,1.479] |
| Expanded | 923 | 616 | 2.391 | 1.252 | 1.138 [.762,1.647] |

Counts are pooled. Rates are equal-page per thousand different-line
pairs. The smallest deletion estimates of the decrease are .837
and .958, so neither passes the 1.000001 rule. The paired
abbreviated minus expanded difference is −.121 [−.268,−.017],
practically equivalent under the registered margin.
Both full and thinned panels separately exceed their ceilings
at the point and all deletions with positive lower endpoints.
There is no change of verdict analogous to E1965.

## Verification and limits

The 63,226 total lexical records and full disposition lineage are
identical to E1960 and E013. Both native archives match exactly,
with explicit target and donor identity digests. Producer 20.3 s,
auditor 17.5 s, peak about 257 MiB. Two exact E013 derived historical
passes close. No Voynich or protected result, image, raw edition
or external source entered.

This calibration is one known manuscript and fixed deterministic
mask. Its two forms share positions and are dependent. Neutral
historical roles, paired eligibility, different donor availability
and width restrictions prevent numerical comparisons to Voynich.
The positive ceiling residual narrows specificity under this
tested family and gives no information about Voynich meanings.

[Protocol](../experiments/E1966_HISTORICAL_DONOR_THINNING_PROTOCOL.md) |
Closure
