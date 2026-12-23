# E–G · What the headline interval can hide

[Predeclared synthetic exercise](REFERENCE_PLAN.md). All examples on this page use an invented index, no historical calendar. The standard-curve comparison was unavailable.

## E–F · Summary methods

Each of 101 years has equal prior mass. For observation y and error s, assign weights exp(−(y−m)²/(2V))/√V, V=s²+r². This integrates an independent reference error r at a proposed year with independent observation error. Omitting the square-root factor changes the model when r varies. All 80 cases cross readings 30…70 by ten and errors 2,5 with four m(t) and two r(t) patterns. Slope is 100−t, reverse is 20+|t−50|, plateau is 50+max(0,30−t)−max(0,t−70), flat is 50. Step=0 uses r=1 and step=1 uses r=1 before 50 and 4 thereafter.

Equal tails take first crossings of the two quantiles. The density set takes highest point masses through the cutoff and includes every exact tie there. This can overshoot and need not minimize count in ties. Shortest means fewest consecutive grid points reaching target mass, listing all alternatives. Distances count steps between endpoints. A singleton has one point and zero endpoint distance. The sum of component distances omits gaps. The hull includes them.

|Nominal|Method|Points, min–max|Minimum enclosed|Maximum enclosed|Separated sets|Multiple shortest choices|
|---|---|---|---:|---:|---:|---:|
|68%|Equal tails|5–99|.6802|.7506|0|—|
|68%|Density|5–101|.6867|1|21|—|
|68%|Shortest|5–99|.6802|.7297|0|71|
|95%|Equal tails|9–101|.9512|1|0|—|
|95%|Density|9–101|.9504|1|20|—|
|95%|Shortest|9–101|.9501|1|0|47|

Summary uses the earliest shortest interval per case. Probabilities are rounded for display. Under reverse, y=60, s=2 and constant r, the 68% density set is 8…12 plus 88…92, ten points carrying .74047. Reporting only 8…92 adds 75 points and .12977 probability. Across the grid joining gaps adds up to .31294 at 68% and .04377 at 95%. Under an exactly flat mean and constant error every year ties, so the tie-inclusive density set contains all 101. When r varies even a flat mean need not give a uniform posterior.

All overlap comparisons change only reference error. Total variation is half the sum of absolute probability differences, ranging from about 0.00000623 to 0.49505 across 40 paired laws. Of 240 paired reports (three summaries at two levels per law), three change component count and 191 change an outer endpoint. Of those 191, 36 change mass on the *original* span by at most .01. For reverse, y=60, s=5 and 95% density, that mass goes from .98834 to .98454 despite changed bounds. The counts refer to reporting choices, not independent experiments.

Nesting holds for both equal tails and density sets by ordering. For shortest spans, 19 of 80 cases have a nonnested pair of tied alternatives. Earliest choices fail twice, both plateau, s=5, y=40 constant and y=60 step. Even unique optima can fail. Weights (4,64,3,2,27) give shortest 68% at indices 0…1 and 95% at 1…4.

[Independent checks](../../tools/date_regions.py) include all 1,092 positive lists of length 1…6 over {1,2,3}, exact cutoff ties, distinct nearly equal weights, reflection, integer time relabeling and direct comparison of every interval against the linear scan. First-crossing quantiles need not reflect exactly if the CDF hits the lower target exactly, as in (16,68,16). Density ordering uses integer ratios of 50-significant-digit weights, checked using 75 and 92 digits. Equal (variance, squared residual) gives a mathematical tie. Unequal keys must remain distinct. All set tests are exact for these finite weights. Printed probabilities use floating point and can round very small tails away. No dated version, interpolation, calendar truncation or publication-rounding effect was measured.

## G · One reference error or several?

Let n readings have independent noise variances sᵢ² conditional on a common t and **one** shared Gaussian offset with variance r². Put v=1/Σsᵢ⁻² and ȳ=vΣyᵢ/sᵢ². Completing the square leaves one t-dependent Gaussian of mean ȳ and variance v+r². Scatter Σ(yᵢ−ȳ)²/sᵢ² is independent of t here. With varying r one must retain normalization.

Multiplying separately integrated likelihoods assumes independent offsets, giving weights 1/(sᵢ²+r²) and variance 1/Σ1/(sᵢ²+r²). With finite positive sᵢ and n>1, this variance is strictly smaller if r>0. Indeed, for any fixed averaging weights summing to one, the shared term is r² while the independent term is r²Σwᵢ², strictly smaller at the positive shared-optimal weights. Thus for this constant-r identity reference the likelihoods coincide up to normalization on at least three support points iff n=1 or r=0. A single support point or accidental equality on two points is uninformative.

Multiplying individual **posteriors** also raises the prior to power n. Repeating a prior alone is harmless only for one reading or a constant prior on the effective support. With both mistakes exact agreement would require prior^(n−1) times the separate/shared likelihood ratio constant there. No such cancellation occurs for the nonuniform ramp here. Independent dates instead have a joint law on several axes. Their separate marginal probabilities cannot just be multiplied at one common t to date an event. A shared reference could also couple different dates, requiring its joint error law.

**Worked example.** Four readings of 50 with s=2, r=2 give v=1. Shared variance is 5 and independent-offset variance 2 before grid truncation. With readings (50,50,50,54), errors (2,4,2,4) and r=2, the centers also differ (50.4 versus 50.5714), with variances 5.6 versus 2.8571. More repeats cannot remove an error common to them all. Ask which uncertainty was allowed to shrink and how often prior information entered.

64 combinations and [direct verification](../../tools/date_shared.py). Integrate the product conditional on a shared Gaussian offset by trapezoids centered on its conditional mean, ±10 conditional SD with step 1/32, dividing by the analytic expression for numerical stability. Zero variance uses a point evaluation. Maximum relative discrepancy 2.28×10⁻¹³ or less versus 10⁻¹¹ allowance. Maximum TV from separate offsets alone .30591, from repeated prior alone .13756. This checks the specified examples and is not a bound on other models.
