# E1923 - Whole-row page sharing still misses word recurrence

## In plain language

Sharing whole sign probabilities across a page improved
the earlier forecasts. We tested whether the same model
could reproduce how often Voynich word forms recur.
Both generators started from the same line lengths and
layout, generated all signs and used the same model
to infer word divisions. One generator shared sign
probabilities across the page. The other renewed them
at every line. Page sharing brought a small increase
in repetition on average. Both still produced less
than half the recorded repetition rate and too many
unfamiliar forms. We'll now test a different process
that starts spelling afresh at a word boundary.

## Evidence

The two generators have identical single-line
distributions and the same full first-pair law.
Their inputs omit target letters, cuts, counts
and local sign compositions. All 682 ZL lines
in 87 pages and 1,575 IT lines in 96 pages
match the E1922 roster. There are three paired
cohorts, each evaluated with the frozen E1912
line-wise partition mixture.

| Witness | Recorded | Ordered forecast | LINE_ROW mean | PAGE_ROW mean |
|---|---:|---:|---:|---:|
| ZL EVA | 7.610 | 6.351 | 2.985 | 3.371 |
| IT EVA | 7.160 | 6.026 | 2.918 | 3.364 |

Rates are exact matches per thousand cross-line
word-pair opportunities, weighting physical groups
equally. PAGE minus LINE is +.385 [−.024,.759] ZL
and +.446 [.261,.641] IT. The ZL three-cohort
differences are +.156, +1.064 and −.064. Its
interval crosses zero and one cohort exceeds
the ±1 equivalence margin. IT meets equivalence.
The joint result is WHOLE_ROW_RECURRENCE_OPEN.

Both models independently underpredict repetition
under the frozen directional rule. PAGE deficits
are 4.239 (ZL) and 3.797 (IT) per thousand.
LINE deficits are 4.625 and 4.243. Both also
produce too many unfamiliar forms. PAGE's excess
is 8.43 and 6.05 percentage points. LINE's is
8.46 and 6.03. Expected word counts exceed the
observed count by .179–.238 per line at the point.
Those differences meet neither the directional
practical rule nor equivalence with observed.
Both generators meet each other's count and
novelty equivalence. They do not jointly match
the recorded rates.

## Verification and decision

All 13,542 generated identities, exact E1922 fits
and geometry, and original E1912 references matched.
The integer replay used independent weight formation
and selection, and the partition audit independently
checked scores. Maximum numerical difference
9.78e−12. Native runtimes 386 and 437 seconds and
peak under 259 MiB. Freeze
318cc32622e33c21e5759decd65694603dc4a7fa.
The two exact E008 TRAIN passes are closed without
retry, protected data, raw sources, images or retrieval.

Page-level whole-row variation improves sign prediction
and retains the recurrence shortfall. This is a
constraint on these specific laws with lengths and
geometry supplied. It does not establish how the
manuscript generated recurring forms, a language,
or a certified intermediate breakthrough. Park
further prior retuning. Test complete unspaced
forecasts under a spelling reset at latent word
boundaries, using exact recorded versus relocated
training boundaries at matching widths and signs.
