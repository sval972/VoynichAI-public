# E095 — Ranked support limits for preserved final forms

Completed 2026-09-27, America/Chicago. Final fixed profile audit of the E084/E094 mechanism. No new native text exposure, unit choices or decipherment.

## Plain-language explanation

The combined number of words with possible ending forms hid an important detail: one common symbol can account for most of that total. We therefore checked how common the most frequent, second-most frequent, and remaining possible final forms could each be.

In the primary literal transcriptions, the second-most-common final form can cover at most52 of5,702 words or54 of5,647 words—less than1%. The two known Hebrew controls have a second-most-common final form in4.5% and10.4% of words. Later ranks are also sharply limited in the manuscript model.

This makes the simple preserved-final-form theory more constrained than the aggregate18% figure suggested. It does not establish that Voynich is not Hebrew: the text, historical spelling, correct symbol units and encoding process remain unknown. The result gives an exact test that a proposed reading under these assumptions would have to pass. We will now stop adjusting this constraint family and synthesize the evidence and remaining independent research gaps.

## Fixed profile calculation

The [protocol](../experiments/E095_final_profile_protocol_v1.md) uses every already enumerated E094 feasible subset, with no frequency threshold or new correspondence search. Member occurrence counts are sorted descending and padded to five with zeros for unobserved finals.

At each rank we calculate the largest possible count across all feasible sets, preserve every attaining set, and retain all nondominated jointly attainable profiles. A profile dominates another only if it is at least as large in every coordinate and strictly larger in one. Componentwise maxima are upper bounds; they need not be realized together by a single mapping.

## Primary strict witness-matched envelopes

| Rank by frequency | IT EVA missing-allowed maximum /5,702 words | ZL EVA maximum /5,647 words | Hebrew biblical fitting observed /20,000 | Hebrew introduction observed /2,041 |
|---|---:|---:|---:|---:|
| Most common | 1,037 (18.187%) | 1,037 (18.364%) | 2,812 (14.060%) | 216 (10.583%) |
| Second | 52 (0.912%) | 54 (0.956%) | 893 (4.465%) | 212 (10.387%) |
| Third | 9 (0.158%) | 12 (0.213%) | 859 (4.295%) | 29 (1.421%) |
| Fourth | 3 (0.053%) | 2 (0.035%) | 330 (1.650%) | 16 (0.784%) |
| Fifth | 0 | 2 (0.035%) | 120 (0.600%) | 6 (0.294%) |

ZL has the same coordinate envelope under observed-five and missing-allowed endpoints. IT observed-five is infeasible, so its row concerns only missing-allowed. Both primary STA panels remain inventory-infeasible; no profile is assigned to them.

None of the displayed native envelopes is jointly attainable as a whole. Each feasible primary endpoint has two nondominated profiles, with all realizing symbol sets preserved in configuration outputs. The table is therefore a conservative coordinatewise ceiling, not an invented five-letter solution. Hebrew columns are actual sorted counts for those particular controls and also retain their character identities in the data.

## Exact implication and limits

Under the unchanged ZL strict witness-matched contract, no assignment can give two distinct preserved final identities at least55 word occurrences each. Under IT missing-allowed, two identities with at least53 each are impossible. These are mathematical statements about the frozen corpus and lossless injective mechanism; they do not assume either modern Hebrew distribution is the manuscript's unknown distribution.

The comparison shows why a superficial similarity involving one word-position-sensitive symbol is insufficient to support the whole five-final-form model. It does not identify which native symbol corresponds to which Hebrew letter, establish word meanings or prove a language exclusion. Final/base folding, post-scramble final realization, alternate units, uncertain boundaries, homophony or errors change the contract and require independent evidence. They are not automatic repairs introduced here to improve fit.

All32 representations and both endpoints remain preserved. Sensitivity panels overlap and are not independent replications. Modern electronic controls do not establish medieval glyph policy or a universal final-form frequency floor. No statistical threshold, p-value or required error rate is inferred.

## Verification and research decision

Independent support reconstruction from frozen training words verifies1,309 feasible profiles,41,254 dominance comparisons, all coordinate maxima/attainers, all control codepoint counts and the distinction between infeasibility and zero support. Fifteen scientific tests and5,169 prior unique hashes pass. [Validation](../results/E095/v1/validation.json).

Close further exact-final-constraint tuning absent new historical/representation evidence. The current results are ready for an updated methods synthesis: source-domain dependence, conditional order evidence, score counterexamples and sharply conditional final-form bounds. The next work should check those claims against primary literature and make the remaining requirements for a credible reading explicit.
