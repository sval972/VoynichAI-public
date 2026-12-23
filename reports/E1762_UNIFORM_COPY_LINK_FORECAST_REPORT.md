# E1762 — Uniform link placement improves point scores without a joint win

## In plain language

We gave every eligible pair the same chance of being linked,
while keeping the total expected match rate and the learned
copy rates fixed. This produces a simpler competitor to the
long-line and balanced placement rules.

Uniform placement has the highest average prediction score
in both transcriptions. In IT the ranges still include zero
against independence and the balanced model, so the forecast
decision remains unresolved. The IT three-way match rate is
still too high. Next extend the capacity test to different
line roles, using a rule that preserves each role's own
spelling distribution.

## Evidence

UNRESOLVED. Both full rosters pass support. The original
DENSE and BALANCED group scores and pair gaps are reproduced.
Equal-group bits per eligible pair with paired ranges:

| View | UNIFORM − IID | UNIFORM − DENSE | UNIFORM − BALANCED |
| --- | ---: | ---: | ---: |
| ZL | .03588 [.00627, .06858] | .02509 [.00808, .04735] | .01309 [.00008, .02939] |
| IT | .02737 [−.00035, .05866] | .01998 [.00515, .03935] | .00938 [−.00148, .02260] |

All three linking laws have identical pair expectations.
IT's observed minus predicted pair gap is −.00266. UNIFORM
triple gaps are −.000093 ZL and −.000315 IT, with IT
outside .00025. No joint rate pass. The uniform law is
realizable by disjoint matchings, and its scope supplies
aligned familiar slots and their roles and classes.

AUDIT_PASS, maximum difference 1.422e−14. Producer 11.63 s
and auditor 13.34 s, both under 99 MB. Two exact E008 and
two parameter receipt passes closed. The first invented
name failure is preserved. No protected, raw, images,
outside access or certified intermediate breakthrough.
[Protocol](../experiments/E1762_UNIFORM_COPY_LINK_FORECAST_PROTOCOL.md)
and closure.
