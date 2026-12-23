_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1694 — A known historical text also exceeds its observed novelty at the compulsory start

## In plain language

with line roles removed from both. Each model had to draw a
fresh word the first time a shape appeared on a page. It could
make all later words familiar. We kept Wormianus's abbreviated
and expanded forms separate on the same recorded positions.

The fresh rule requires far too many unfamiliar words in
both historical readings. The role-neutral Voynich forecasts
miss the frozen violation criteria, so the direct comparison
is unresolved. The historical failure still shows why this
statistic alone cannot identify the kind of writing. It can
flag a poorly calibrated word model even for known text. The
next study will ask whether vocabulary familiarity varies
together across different word shapes on the same page or
across pages of a physical group.

## Frozen evidence

UNRESOLVED_HISTORICAL_NOVELTY, AUDIT_PASS 1.137e-13.
Freeze 9d5491554ce8cae155aafee91046b7e7c9c50ea2.
Both historical views share 17,206 admitted positions in
123 page events. Native views reproduce 3,047 and 7,704
admitted positions in 43 and 45 physical groups.

| View | Starts | Observed novelty | Expected floor | Gap [group range] |
| --- | ---: | ---: | ---: | --- |
| ZL | 1,526 | 329.435 | 374.362 | +44.927 [.156,99.216] |
| IT | 3,067 | 301.847 | 304.090 | +2.243 [−19.759,25.349] |
| Wormianus abbreviated | 12,416 | 373.912 | 547.464 | +173.553 [158.170,188.457] |
| Wormianus expanded | 12,156 | 359.860 | 528.442 | +168.583 [153.534,183.309] |

Rates are per 1,000 admitted slots, with equal group or page
event weighting. ZL's conditional tail upper bound is .02819
and IT's .98251. Both historical views clear the violation
criterion. Their log tail upper bounds are −1872.671 and
−1769.382. The exponential field in the archived output
underflows to machine zero, so the positive mathematical bounds
are represented here by their logs. The expansion minus
abbreviation gap is −4.970 [−7.787,−1.997] per 1,000 paired
events. No direct shared-failure classification passes because
the role-neutral native comparisons do not both violate.

E1687 used explicit roles and its fixed literal alphabet. This
new common architecture omits roles and uses a finite
Unicode fitting alphabet plus an unseen-codepoint bucket.
The two changes are combined. This result cannot attribute the
native difference to either change alone. Historical layouts,
writing conventions and page units also differ. It calibrates
a failure mode of the stated spelling architecture, with no
general test of meaningful writing or language evidence.

Four exact derived passes closed across the two pinned
archives. Both phases under 22 s and 289 MB. The original
invented run exceeded the result cap. A source-free repair
stored repeated identities by reference and passed full audit
before the native freeze. No protected, raw, image, outside,
prior result payload or native retry.
