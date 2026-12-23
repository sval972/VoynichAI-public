# E1925 - Word roles improve the continuous forecast with and without relocated cuts

## In plain language

The previous model started spelling each word afresh.
This version keeps the previous two signs in view
and considers different possible word positions.
The version trained on recorded spaces improves the
whole unspaced forecast in both transcriptions.
The version trained on relocated spaces also improves
it, by a smaller amount. In IT the precise recorded
placement gives an additional gain that clears the
agreed threshold. In ZL that extra gain is smaller
and the result stays open. We'll compare the sign
immediately before a possible space to the sign
immediately after it, matching the number of
marked positions.

## Evidence

Every training sign stream, count and width inventory
matches E1924. The same 528 ZL and 1,303 IT lines
in 41 and 43 groups have at least two relocated
cuts. Both fitted role laws use the same 25-sign
alphabet, other-fold data, shapes and smoothing
mass 20. They charge the same initial pair and
the same two-sign context prior at every later
position. The true query widths and breaks are
summed over rather than supplied. The decoy
tables populate more distinct role rows than the
recorded fits. Each model has the same row
structure and fits the same number of sign events.

| Difference | ZL bits/sign [interval] | IT bits/sign [interval] |
|---|---:|---:|
| RECORDED_ROLE − STATIC_TWO | +.02320 [.01690,.03042] | +.03575 [.02992,.04223] |
| DECOY_ROLE − STATIC_TWO | +.01394 [.00812,.02026] | +.02163 [.01748,.02655] |
| RECORDED_ROLE − DECOY_ROLE | +.00926 [.00696,.01177] | +.01412 [.01025,.01829] |

Both role laws beat STATIC_TWO under the frozen
point, deletion and interval rule. The extra gain
from recorded placement has a positive group
interval in each reading. The ZL point and every
deletion remain below .01, and its interval extends
above .01, so it also misses equivalence. IT passes
the positive rule. The overall registered outcome
is CONTINUOUS_LATENT_ROLES_OPEN.

## Verification and limits

The exact same page roster, fold fits, relocation
and static page scores reconcile to E1922 and
E1924. Absolute rational and relative arithmetic
agree within 1.82e−12. Native phases 49.85 and
71.03 seconds below 125 MiB. Freeze
e24ad648ab1ae1823b6062af13c84a2a49fffcea.
Both exact E008 TRAIN passes closed. No retry,
protected, raw, image or external scope.

Retaining context lets the tested width/role law
improve complete glyph forecasts, including with
some shifted labels. The exact placements have
stronger evidence in the reset model in E1924, and
the extra effect here is smaller. This comparison
does not establish linguistic words or meanings.
It falls below the intermediate-breakthrough standard.
A matched before/after comparison can distinguish
whether the earlier observed one-sided clue
contributes to complete sign prediction.
