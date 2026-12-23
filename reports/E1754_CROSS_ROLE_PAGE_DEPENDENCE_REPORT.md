# E1754 — The page-wide recurrence excess crosses line roles

## In plain language

We counted exact word matches between different lines of the
same page, using only words familiar to each training fit.
Second, interior and last words have different spelling
probabilities. Even after accounting for those differences,
words in different line roles matched more often than the
independent-role account predicts in both transcriptions.

This rules out one particular account in which each role has
its own independent page vocabulary, with the original
spelling probabilities fixed. A shared page effect could
produce enough extra matches without changing the original
probabilities. It is still open whether one shared effect can
also match recurrence within each role.

## Conditional evidence

CROSS_ROLE_EXCESS. Observed and expected equal-group rates:

| View | Cross-role pairs / groups | Exact matches | Observed | Independent | Gap and group range |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | 44,244 / 42 | 738 | .02118 | .00863 | .01255 [.00440, .02317] |
| IT | 314,566 / 44 | 4,109 | .02120 | .00917 | .01203 [.00676, .01836] |

The same-role gap is .01873 [.00866, .03111] ZL and
.01223 [.00753, .01752] IT. Interior-to-second comparisons
have clear excess in both views. Other role pairs are
diagnostic, including ZL last-to-second below support.

The generous cross-role overlap ceilings are .46487 and
.52084. The minimum point fractions of a mixture toward
those ceilings are .02751 and .02351. The ceilings allow
inconsistent couplings across pairs, so these fractions
are neither fitted probabilities nor a sufficient global
page model. The comparison supplies roles, class and
familiarity, and conditions on the fitted fresh marginals.
There is no chronology, language or certified intermediate
breakthrough.

AUDIT_PASS, maximum delta 2.221e−16. The incremental word
count and independent line-pair enumeration agree. Producer
9.39 s and auditor 21.94 s, both under 108 MB. Two exact E008
TRAIN passes closed. No protected result or access used.
[Protocol](../experiments/E1754_CROSS_ROLE_PAGE_DEPENDENCE_PROTOCOL.md)
and closure.
