# E1612 — Fixed copying outputs cover fewer native contexts overall

## Plain-language account

The copying-program outputs helped predict Voynich sign order where
they contained enough examples of both immediate contexts. We asked
whether the missing coverage was mainly a matter of sample size.
For each native choice, we gave the manuscript fitting set and
both fixed outputs the same number of words of that length and role.
We computed the chance that each sample supplies five examples of
both contexts, allowing a word to count toward both.

The native fitting set had more context coverage overall even at
the matched sizes. Its advantage over the two fixed outputs was
about 14–23 percentage points across the two readings. The result
was weaker when both candidate spellings were unfamiliar, especially
in ZL. The joint decision remained unresolved.

This explains part of the limitation of transferring from these
two outputs, while preserving their useful predictive gains
on contexts they cover. It does not establish the behavior of
all possible output seeds. The next test will predict a missing
sign without being given its identity among two options.

## Frozen results and verification

`UNRESOLVED_MATCHED_CONTEXT_COVERAGE`, `AUDIT_PASS`, freeze
`14e4e547ff36a0e070e2da64edfa4b492450c9ab`. Exact group-balanced
coverage probabilities at shared length/role sample sizes.

| Witness and cohort | Native | Copy 19 | Copy 55 | Native minus Copy 19 [95% range] | Native minus Copy 55 [95% range] |
|---|---:|---:|---:|---:|---:|
| ZL, all | .3963 | .2565 | .1645 | .1398 [.0763, .2035] | .2318 [.1628, .3008] |
| IT, all | .5052 | .3411 | .2961 | .1642 [.1103, .2169] | .2091 [.1686, .2546] |
| ZL, both words unfamiliar | .1370 | .1089 | .0944 | .0281 [−.0225, .0762] | .0426 [−.0022, .0861] |
| IT, both words unfamiliar | .2629 | .1724 | .1275 | .0905 [.0168, .1553] | .1354 [.0884, .1903] |

All 1,838/4,312 original choices retained. Shared budgets below
five occur on 33/54 choices, including 13/17 zero budgets. Both
support gates pass. The frozen native superiority condition
requires each lower bound above .05 across all and unfamiliar
choices. It passes the all-choice component only. Fixed-data
group ranges do not imply independence or population performance.
No certified intermediate breakthrough.

All exact totals, overlaps and probabilities agree across the two
shortfall enumerations. Largest resampling difference 1.111e-16.
Producer 4.642 s, auditor 4.454 s, peak working set below 147 MB.
Eight exact TRAIN or synthetic passes closed. No generator rerun,
raw, protected, image or external access.
