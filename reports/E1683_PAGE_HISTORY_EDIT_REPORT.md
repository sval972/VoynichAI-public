_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1683 — Exact and edited page memory help different spelling forecasts

## In plain language

We compared a spelling model trained on other manuscript groups with two
rules that could reuse earlier words on the same page. One reused an
earlier spelling unchanged. The other changed one interior sign. Both
saw the same word lengths, outer signs and positions. They learned
nothing from later words on the page when making a forecast.

Exact copying gave better forecasts overall in both transcriptions.
Editing did better on spellings absent from the fitting stock and
earlier on the page. When the models generated their own pages, even
exact copying still produced too many unfamiliar spellings and too few
repeats. The next comparison will give the models an independently
fitted chance of using a known spelling, then test whether earlier-page
copying helps beyond that shared chance.

## Frozen results

UNRESOLVED_PAGE_HISTORY, AUDIT_PASS 1.388e-16. Freeze
5b83e3eb79a7a6936844b4940402f81c521d5436. Equal-physical-group
bits per word with descriptive 95% group-resampling ranges.

| Cohort and contrast | ZL | IT |
| --- | --- | --- |
| All, COPY minus STATIC | +.11609 [.07363,.16074] | +.10219 [.06964,.13551] |
| All, COPY minus EDIT | +.17802 [.09858,.24948] | +.22678 [.14810,.30635] |
| Novel, EDIT minus STATIC | +.05879 [.00400,.13577] | +.11673 [.06439,.17666] |
| Novel, EDIT minus COPY | +.11101 [.04982,.19249] | +.20463 [.14053,.27387] |

There were 3,047/7,704 words, 1,521/4,637 with preceding
same-shape history and 799/1,815 in the stricter novel cohort.
Only 42/144 novel words had an earlier same-shape one-change
donor. COPY loses to STATIC on strictly novel words with active
history by construction. The cohort split therefore discriminates
forecast roles; it cannot establish a historical mixture or editor.

None passes the joint panel of 49 recursive simulations per view
and law. Observed off-fold novelty is 329.435/301.847 per 1,000.
COPY gives 560.556/486.884 versus STATIC 560.652/488.209.
COPY raises physical-group repeated occurrence rates to
128.291/202.068 versus STATIC 91.676/148.594, still below observed
176.189/235.328. EDIT raises novelty to 592.988/556.632 and lowers
repeats. No model matches IT adjacent one-edit or adjacent-minus-skip
rates. Given literal word shape, manuscript line layout and a fixed
record order, no historical chronology, mechanism, language or
meaning is established. These are adaptive TRAIN views.

Two exact E008 derived TRAIN passes closed. Producer 29.61 s,
auditor 32.68 s, each below 220 MB. No raw, protected, images,
