# E2065 — Adjacent signs fail to improve the main historical expansion forecast

## In plain language

The same medieval abbreviation sometimes has two different
documented readings. We supplied two readings of one written
form and two occurrences on different held pages. The test
asked which reading belonged to which occurrence. Both readings
were known on fitting pages. The simplest model knew the
positions and neighboring word lengths. The other models used
the end of the preceding word, the start of the following
word, or both.

The following sign made forecasts worse. The preceding sign
helped on average, with too much uncertainty to establish a
gain. Combining the two cues also gave an uncertain overall
result. This limits what these nearby signs can tell us even
when the correct documented choices are supplied. The next
manuscript test asks a different question. Did a shorter
relative already appear on an earlier recorded line when a
longer form first occurs on that page?

## Frozen comparison

All five contrasts pass the coverage requirements. The candidate set has
3,050 paired choices among six exact marked written types
on 107 original page events. The full conservative input
contains 11,347 runs and 14,223 marked words with both
neighbors present. Of 3,110 differing-label pairs, 17 are
on one page and 43 lack an eligible fitting instance of one
or both labels. Those dispositions remain explicit.

| Contrast | Bits per paired choice [range] | Single-page deletion bounds | Decision |
| --- | ---: | ---: | --- |
| Both − layout | −0.06652 [−0.24722, +0.13251] | −0.14805, −0.01961 | OPEN |
| Preceding − layout | +0.07173 [−0.09628, +0.26201] | +0.00951, +0.12614 | OPEN |
| Following − layout | −0.15144 [−0.22821, −0.07466] | −0.18210, −0.12332 | NEGATIVE |
| Both − preceding | −0.13825 [−0.20164, −0.07268] | −0.16630, −0.11045 | NEGATIVE |
| Both − following | +0.08491 [−0.10773, +0.27921] | +0.01051, +0.14385 | OPEN |

The primary BOTH versus LAYOUT result is OPEN. Both negative
secondary comparisons add the following sign to an otherwise
matched law. The preceding-only point log score is −.94670,
above the equal-choice score of −1. LAYOUT, RIGHT and BOTH
have point scores −1.01843, −1.16986 and −1.08495. The six
written types set much of the uncertainty, even with many
overlapping pairs. Fitting and page-deletion ranges are
conditional on this known candidate challenge. The projection
supplies two annotated expansions per query. No open-set
reading or independent manuscript breakthrough follows.

## Verification and disposition

Freeze `6a58a1d4e2aa986ee276b7201804909f2ee7fbae`. Audited exact result hash
`e559f77a85536b058612369a0c3fb1ee844202ee9f11ac76a45a9f56227d3dd1`. Producer 4.758 s and auditor 4.674 s
below 240 MiB. Direct enumeration and sorted distinct-label
joins keep every matched pair and original fold. Independent
odds arithmetic agrees. All four exact derived historical
passes are used and closed. No manuscript, raw edition, image,
protected or external source was opened.
[Protocol](../experiments/E2065_HELD_EXPANSION_CONTEXT_PROTOCOL.md) |
Closure
