# How many spellings could recur across lines?

19 December 2026. **The exploratory range is 218 to 760 of the 883 types.** The lower endpoint is certain for this enrolled inventory. The upper endpoint comes from a post hoc inversion at .05 over the original random sampling of panels. Among the 665 sheet-private types, up to **542 (81.5%)** could still span lines of their sheet under that screen. At least **123** would be confined to one line. They could occur several times there. There is no positive lower bound here on recurrence among the 665.

## What was random

The [five omissions](PRIVATE_SHEET_SHUFFLE.md) leave 883 − 665 = 218 spellings present on multiple sheets, necessarily on multiple lines. The [E2394 protocol](../experiments/E2394_MATCHED_HAND_STOCKS.md) samples labelled subsets of exactly 62 of the 226 Hand 3 lines with exactly 528 of the 2,024 tokens. Its sampler counts by length classes, including binomial choices of labelled lines, and unpacks a rank by subtracting disjoint blocks of those sizes. Uniform integer proposals rejecting only duplicate ranks give ordered draws without replacement. Separate reverse ranking and the [published checks](E2394_MATCHED_HAND_STOCK_DECISION.md) support the design. This relies on the recorded sampling procedure and its original randomness. No draw records were opened.

For each possible panel let Y be its number of distinct agreed spellings and μ the average Y over all feasible panels. The 20 published values sum to 6,562, mean 328.1. A line's inclusion need not have probability 62/226. Overlapping panel contents are allowed. The random units here are panel ranks, not 20 independent manuscripts, hands or sets of ink.

## Upper endpoint for mean richness

For a population of N panels put X = 528 − Y ≥ 0. The expectation of the product on 20 uniform draws without replacement equals the elementary symmetric sum of order 20 in all N values divided by choose(N,20). This is at most the 20th power of the population average X. To see why, averaging any two entries at fixed sum cannot decrease the sum of products. Terms using just one depend on their sum, and those using both have a nonnegative coefficient on their product. Repeatedly averaging extremes converges to the constant population.

For μ ≥ m and m < 528 the product of X/(528−m) consequently has expectation at most one. Markov's inequality bounds the probability of a product ≥20 by .05. At m = 528 all Y must equal 528, contradicted by the sample. For the observed positive product P of all 20 deficits, rejection starts at

    U = 528 − (P / 20)^(1/20).

Integer comparisons give 356.263331043 < U ≤ **356.263331044**. This is one inversion with nested rejection sets, not 20 separate tests. The check was proposed after the results were available. The probability argument for a fixed analysis does not adjust for that selection. Do not read the endpoint as fresh confirmatory coverage.

## From lines to a bound on the number of types

Write hᵢ for the number of lines of length i. With polynomial G = ∏ᵢ(1+x yⁱ)^hᵢ, the coefficient of x^62 y^528 is the published 1,802,784,726,727,487,504,412,014,855,824,873,667,631,807,265,955,645,225 feasible panels. For one specified line or two distinct ones, divide G by their factors. One minus the resulting coefficient divided by the full coefficient is the probability of hitting **at least one** of them. Use a squared divisor for two of the same length only if hᵢ ≥ 2.

For each of r types spanning lines designate two distinct lines on which it occurs. For each other type designate its only line. Each designation consumes an actual token slot, so the load on class i is at most i hᵢ. Seeing a designated line is sufficient to see its type. By linearity, the sum of hit probabilities for these witnesses is a lower bound on μ, even when several types share a line. For nonnegative prices λᵢ define

* A as the minimum one-line hit probability plus that line's price,
* B as the minimum two-line hit probability plus both prices, counting the price twice if the lengths coincide,
* C as the total capacity cost ∑ᵢ i hᵢ λᵢ.

Adding and subtracting charges gives **μ ≥ (883−r) A + r B − C**. The slot ceiling bounds the amount subtracted. For any fixed prices B ≥ A, so the same certificate works for all larger r. Maximizing the bound over prices gives a nondecreasing lower envelope. This relaxation permits fractional counts of types by witness lengths and ignores the rest of their occurrences. It need not be attainable by a real inventory.

| r | Optimal relaxed lower bound on μ, rounded | Comparison with U |
|---:|---:|---|
| 760 | 356.069250 | Below |
| 761 | 356.294839 | Above |

At 761, conservative rounded terms A ≥ .271988497, B ≥ .497578296, C ≤ 55.544841097 already give 122 A + 761 B − C ≥ 356.294838793. The computation uses rational prices, recomputes all minima and cost, and verifies a matching fractional assignment obeying the two required counts and every capacity. This checks optimality for the stated relaxation only. At 760 the bound fails to exclude, which does not construct a feasible spelling inventory. If r ≥ 761 the observed sample product would cross the fixed .05 threshold. Thus the exploratory screen leaves at most 760 − 218 = 542 private types spanning lines. It does not locate any of them or show a sheet-specific cause.

## Checks and decision

Local arithmetic has separate `tiny`, `timing` and restricted `histogram` modes. Exhaustion over 5,148 small population/sample-size combinations checked the expectation and rejection probability, including zeros and 20 cases with positive rejection probability. Direct subsets and 160,192 binary invented inventory checks covered repeats within and across lines, equal lengths, different lengths and both fixed totals. The synthetic scale timing took about ten seconds.

One authorized reduction of the pinned [E2394 geometry](SHEET_EXCHANGE_SPACE.md) checked identity, schema, scope and margins before retaining only an in-memory length histogram. The exact coefficients from ordinary integer arrays and alternating division matched independent positive packed polynomial products recomputed after omitting the specified copies, including equal-length pairs. Aggregate first and second inclusion identities passed. Inclusion checks took 6.90 seconds and rational optimization 0.32 seconds. No real supports, spellings, sampled allocations or previous packets entered. The two readings represent the same evidence.

**Decision.** The sampled totals constrain the maximum cross-line recurrence, but leave a wide interval. A separately authorized count of types incident on at least two distinct lines would settle r directly. That count still would not describe which lines exchange together. Neither this limit nor the [invented leaf constructions](LEAF_RANGE_INVENTIONS.md) establishes a sheet effect or justifies treating individual tokens as exchangeable. No new study or change to E2394.
