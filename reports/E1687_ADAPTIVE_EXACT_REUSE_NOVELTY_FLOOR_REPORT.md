# E1687 — Page memory cannot fix the fresh spelling model's excess novelty

## In plain language

Earlier models generated too many spellings absent from their fitting
vocabulary. We asked how far any exact-copy strategy could reduce
that excess. We gave it the freedom to choose whichever earlier word
was most favorable and to draw a fresh spelling whenever that would
help. We also tried a stronger allowance. After the first word of each
shape on a page, the model could always emit a familiar word, even if
there was no familiar word available to copy.

That strongest allowance still leaves too many unfamiliar forms.
The first word of each page shape alone contributes at least 450
per 1,000 words in ZL and 358 in IT, against observed rates of 329
and 302. Exact copying across earlier pages in the same physical
group also falls short. The result locates an error in the starting
conditions of this model. A follow-up will estimate how often fresh
draws should choose familiar words, comparing a common rule with
separate rules for the first and later appearances of a shape.

## Frozen evidence

PAGE_IDEAL_FLOOR_VIOLATION, AUDIT_PASS 1.137e-13.
Freeze d1ae5c211c07a22f076685a81bd61cd158bf8f2a.
Observed rates are 329.435 ZL and 301.847 IT per 1,000.
Brackets give descriptive whole-group resampling ranges on the
floor minus the observed rate. Tail columns are conditional
upper bounds at the frozen layout and fitted fresh law.

| Minimum law | ZL floor, gap range, tail upper bound | IT floor, gap range, tail upper bound |
| --- | --- | --- |
| PAGE_IDEAL | 450.312, +120.877 [71.056,178.336], 6.71e-15 | 358.212, +56.365 [27.740,84.076], 1.93e-7 |
| PAGE_FREE | 496.894, +167.459 [122.188,220.300], 1.59e-25 | 405.351, +103.503 [79.686,127.084], 1.92e-22 |
| GROUP_FREE | 472.021, +142.586 [94.430,198.792], 2.27e-17 | 380.572, +78.725 [52.498,105.111], 1.33e-12 |
| PAGE_FIXED | 542.799, +213.364 [169.214,260.734], 1.53e-42 | 463.565, +161.718 [140.625,181.826], 3.09e-61 |

All four frozen violation decisions pass. The exact page and group
envelopes allow oracle knowledge of whether a donor is in the fitting
stock. The pathwise comparison holds even for adaptive nonanticipating
donor and mixture policies. An empty shape history still requires a
draw from the specified fresh law. Page and group opportunities are
1,526/3,067 and 1,152/2,258 shape histories respectively, across 43/45
groups and 3,047/7,704 admitted words. The ideal page relaxation covers
later edited or new words at the level of this single membership
statistic, with the same initial draw obligation.

Scope is recorded word lengths, literal edges, roles, layout, off-fold
stock and source offset order. Different fresh laws, preloaded
compatible seed words, changed units or a different recorded cohort
can change the result. The tail bounds condition on fixed fitted
laws and are descriptive model checks on adaptive TRAIN. The two
readings share a manuscript. No independent confirmation, historical
copying decision, language or meaning follows. The result is a
conditional mechanism constraint; it has no certified breakthrough
status.

Two exact E008 TRAIN passes consumed and closed. Producer 8.02 s and
auditor 9.04 s, under 180 MB. No protected, raw, images, outside
source, earlier payload or native retry.
