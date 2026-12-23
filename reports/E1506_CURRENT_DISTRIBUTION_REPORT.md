# E1506 — directed current component qualifies on adaptive TRAIN

**DIRECTED_CURRENT_COMPONENT_SUPPORTED, AUDIT_PASS.** Freeze3bd89f7cf56baf7229e302e4580d754cb08b48ef.

## Plain-language explanation

**Question.** Can the frozen directed model predict how much orientation occurs
in each physical group, once the actual words and layout are supplied?
**Approach.** Calculate every possible value's probability exactly over allowed
word rearrangements, then score the actual group totals. Compare a matched
reversible model and uniform rearrangement using all eligible TRAIN lines.
Two independently organized calculations use the same saved numeric input.
**Finding.** Directed predictions give the observed totals better probabilities
in both transcription views and meet the frozen current-calibration checks.
**Limitations.** This tests one statistic, selected adaptively after earlier TRAIN
work. It supplies the actual vocabulary/layout and assumes independent line
arrangements when combining predictions. It validates neither full ordering,
free text generation, a language nor meaning. E1505's failed audit remains failed.
**Next.** Freeze the same estimator fitted on full TRAIN, then test this one
component on the reused validation groups already covered by standing authority.

## Registered results

Paired physical-group fixed-fit bootstrap95% ranges; bits per GROUP, not word:

| Contrast | ZL_EVA | IT_EVA |
|---|---:|---:|
| Directed − reversible | 1.243628 [.387439,2.141411] | 3.395914 [1.600719,5.374279] |
| Directed − uniform | 1.237246 [.392416,2.140413] | 3.349724 [1.625581,5.215568] |
| Reversible − uniform | −.006382 [−.093252,.080278] | −.046190 [−.364736,.204706] |

Directed clears the prospectively frozen>.1bit/group and positive lower95%
criterion against both rivals in both views. Proper scoring measures probability
assigned to observed integer group totals, not a squared-error fit to their mean.

Directed exact central95% intervals contain40/43ZL groups and43/45IT groups,
above the90% operational gate. Reversible/uniform contain36/43 and33/45.
Directed expected mean current23.271289/21.488023 versus observed22.704386/
21.117582 per1,000actualjunctions meets the5event tolerance; R/U miss.
Deterministic groups remain included. This is descriptive adaptive calibration,
not independent confidence that95% coverage will hold elsewhere.

All2,257lines/17,676words/43and45physicalgroups retained. Complete finite group
log-probability tables, scores, intervals and row certificates are archived.
No probability floor, support truncation, parameter/threshold/subgroup search.
Backward conditional and independent forward unnormalized polynomials agree
with full-result maximum delta5.90e-13; old numerical certificates within1.78e-14.
Producer3.75s/auditor2.63s;236,635/227,975polynomial entries,443,025convolution
products each, all well below caps. Different algorithm work counts are retained
in phase receipts rather than falsely required to match.

## Evidential boundary

Exactly one new read per phase of the same immutable owned E1505 producer
archive; no manuscript frame, metadata, protected ledger, image, grammar page
or external source access. Same input, two algorithms, not independent datasets.
The new endpoint and1e-10diagnostic zero band were frozen before these reads.
Original E1505 audit failure and broader ordering criterion are unchanged.

The positive constraint is that this unchanged asymmetric neighbor component
accounts for a particular group-level orientation distribution under supplied
composition better than its two explicit rivals. It does not reject every
position/production/copying/nonsemantic explanation. A repeatedly used validation
transport would add robustness evidence, never pristine confirmation or a
certified intermediate breakthrough by itself.
