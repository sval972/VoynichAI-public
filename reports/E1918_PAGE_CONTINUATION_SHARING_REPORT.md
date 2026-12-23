# E1918 - Page-shared short sign choices improve unspaced forecasts

## In plain language

We compared two ways to explain how adjacent Voynich
lines share short sign patterns. One model draws a new
set of probabilities for every line. The other draws
one set for the whole page. Both assign exactly the
same probabilities to a single line considered alone.
Their forecasts differ only when several lines belong
to the same page. Using the entire page improves the
score in both transcriptions. A fixed model looking
back two signs still scores better than the best model
looking back one. The next test will combine the
page-level variation with that stronger two-sign
context, while preserving its initial probabilities.

## Findings

The laws receive page membership, line length and
witness-specific fits on excluded groups. They charge
each first sign pair and all later signs, with spaces
and word counts absent. PAGE and LINE integrate exactly
the same prior. They use a shared or separate draw for
each one-sign context, respectively. FIXED_ONE uses
that prior's mean. FIXED_TWO is E1916's strong static
law with a two-sign context. None receives an already
observed donor as a free input. Within PAGE, the product
for a page can be scored sequentially and is invariant
to the order of its lines.

The table reports bits saved per sign within physical
groups, with equal weight between groups. Bounds are
from 2,000 group resamples.

| Comparison | ZL mean [interval] | IT mean [interval] |
|---|---:|---:|
| PAGE − LINE | +.04924 [.03699,.06174] | +.07566 [.06172,.08985] |
| PAGE − FIXED_ONE | +.07477 [.05950,.09102] | +.10270 [.08458,.12214] |
| LINE − FIXED_ONE | +.02554 [.01818,.03379] | +.02704 [.01981,.03623] |
| PAGE − FIXED_TWO | −.11337 [−.14026,−.08611] | −.10426 [−.12854,−.07744] |

PAGE beats both one-sign-context rivals by the
registered .01-bit criterion. Minimum PAGE − LINE
deletions remain +.04593 and +.07322. The result is
PAGE_CONTINUATION_SHARING_PAGE_WINS. LINE also
loses to FIXED_TWO by .16261 and .17992 bits per
sign. The two-sign context comparator remains the
best full forecast in this panel.

All 682 ZL lines in 87 pages and 1,575 IT lines in
96 pages were scored, including single-line pages.
The multi-line pages contain 668 and 1,567 lines across
42 and 44 groups. All single-line page scores agree
between the adapted laws. Fitting event totals agree
with E1916. Sequential scoring and the independent
audit's integrated count products agree within
1.82e−12. Runtimes 2.78 and 4.65 seconds below 97 MiB.
Freeze a5a4b069687f6c9677ae3c0b4ed6841c666037c1.
Both exact derived E008 TRAIN passes closed with zero
protected, raw, image or external access and no retry.

## Inference and next test

A static page-level tendency explains a substantial
part of the difference between these two short-context
laws on eligible TRAIN. The result supports page-level
dependence under those predictions. It does not tell
whether that dependence arises from topic, hand,
copying, encoding or another cause. Page IDs and
lengths remain given, and this audit reused the same
training population. No intermediate breakthrough
standard is met.

Test sharing in the backoff portion of the exact
FIXED_TWO probability law. Keep its fitted two-sign
transition counts and vary only the distribution used
when smoothing those counts. Integrate the same
lower-order prior independently for lines or jointly
for pages. The prior predictive probability of each
next sign will match FIXED_TWO at zero local evidence.
This can test whether the stronger context and
shared composition work together.
