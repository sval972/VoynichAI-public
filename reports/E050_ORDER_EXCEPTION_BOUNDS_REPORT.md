# E050 - Certified whole-token exception bounds

## Plain-language explanation

The previous study showed that perfectly alphabetically sorted words do not fit the observed transcription. We now ask whether a small number of exceptions could repair that explanation. We found many pairs of words demanding opposite alphabetical orders. We made sure no word was counted in two pairs, so every pair forces at least one additional exception.

Even the most favorable alphabet order would need exceptions for at least about36% of words using canonical units, or39-40% using EVA characters. We also built explicit orders that work after exempting about42-46% of words. The true smallest exception count lies between these bounds. We have not computed the exact best order.

This makes a nearly perfect global-sorting explanation difficult to maintain under our fixed word boundaries and unit choices. It is not an estimate of handwriting mistakes: an exception might instead reflect a wrong model. Other unit definitions, changed boundaries, arbitrary anagrams or a different encoding are separate hypotheses. No language, including Hebrew, is identified or ruled out by this result. Next we will examine the repeated-unit statistic used by anagram language comparisons while controlling word length and ordinary unit-position frequencies.

## Frozen scope

[Protocol](../experiments/E050_exception_bounds_protocol_v1.md), [registration](../data/metadata/E050_preregistration.json). All four E049 configurations and all original tokens remain fixed. Define E* as the minimum number of whole token occurrences that must be exempted or arbitrarily changed so the rest are nondecreasing under one global total order on the same unit labels.

Every individually impossible word is mandatory. Each disjoint pair of individually feasible words requiring opposite orders contributes one further unavoidable exception. The registered greedy packing uses every within-word precedence relation and one predetermined ordering of unit pairs. It is not a maximum matching. Separately, the upper construction adds frequent word groups while preserving an acyclic precedence graph. Its final order explicitly sorts every retained token. It is not claimed optimal.

## Verified bounds

| Witness / representation | Tokens | Mandatory | Additional disjoint pairs | Lower bound L | Explicit upper bound U | Interval as share of tokens |
|---|---:|---:|---:|---:|---:|---|
| ZL / EVA | 5,647 | 1,052 | 1,169 | 2,221 | 2,577 | 39.33-45.63% |
| IT / EVA | 5,702 | 1,049 | 1,214 | 2,263 | 2,586 | 39.69-45.35% |
| ZL / STA | 5,647 | 822 | 1,207 | 2,029 | 2,408 | 35.93-42.64% |
| IT / STA | 5,702 | 814 | 1,221 | 2,035 | 2,408 | 35.69-42.23% |

These are deterministic mathematical brackets L<=E*<=U, not confidence intervals. A claim with an exception budget below the applicable L is impossible for this fixed observed cohort. We did not prospectively specify or adopt an acceptable budget, so there is no new threshold-based scientific acceptance decision. An upper bound is a demonstrated feasible exception count, not the estimated true minimum.

The bracket widths are356,323,379,373 tokens respectively, about5.7-6.7 percentage points. All4,811 chosen pairs have disjoint occurrence membership within their own configuration; configurations share underlying text and must not be pooled as independent evidence. Physical-group summaries retain mandatory counts, pair membership and retained/exempt counts, but crossing-folio pairs do not create separate local lower bounds.

## Why the certificates prove the bounds

A separated repeated unit forces at least one change in its own word. For a selected pair, one word requires a<b and the other b<a, so at least one of those two words must change. Mandatory words and selected pairs have no shared occurrences; adding their costs cannot double-count a repair. This proves L for every total order, including orders never searched.

For U, the saved final graph is acyclic and its saved total order sorts every retained word. Exempting all other words therefore constructs a valid solution. Adding more than one character edit inside an exempt word costs no more here, because the metric counts whole-word exceptions. A global unit merger or boundary change is outside this proof's model.

## Verification and limitations

26 tests pass, including exhaustive small three-symbol document optima, known-noise sorted corpora, duplicate tokens, order reversal, bijective relabeling, and a three-cycle example where pair packing is deliberately loose. Independent verification replays all4,811 conflict pairs and5,205 group decisions using separate incremental reachability. It checks12,719 retained words under the explicit orders, all172 physical-group rows, and all1,576 prior hashes. [Validation](../results/E050/v1/validation.json); results. Native computation took2.70 seconds, local CPU only.

The label-dependent greedy rules may give different bracket widths after renaming; their validity does not depend on finding the best packing. Canonical STA and EVA are conventions, not established historical sign inventories. Source witnesses are correlated. This is adaptive training research, not main-holdout confirmation. The Hauer-Kondrak source used different Currier units and already reported imperfect ordering; the present bounds are not a replication of its distance metric or a refutation of arbitrary anagram decoding.

## Next step

Close the exact/whole-token-exception sorting branch rather than optimize toward a desired interpretation. [E051 design](../experiments/E051_design_brief.md) investigates what an order-invariant repeated-unit fingerprint adds beyond token length and position-specific unit frequencies. Historical Hebrew controls remain unready under E038's separate requirements; no language ranking will be inferred from native-only benchmarks.
