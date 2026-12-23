# H–J · Three meanings of coverage

These are exact finite experiments on invented inputs, with numerical discretization explicitly stated for H. No actual object, calibrated year or choice of sample enters. The three probabilities have different denominators.

## H · Repeated reports at one fixed year

Take the [three nonflat calendars](REGIONS.md), two measurement errors and two reference-error laws. Generate Y by rounding the Gaussian at half-integer boundaries and collecting all values below ½ at zero and at or above 99½ at 100. The estimator uses the same bin probabilities. This differs from observing a continuous value exactly. At each t the full row of 101 probabilities sums to one. For analysis prior p(t) use either uniform or proportional to t+1. Compare the same two possibilities for the generating prior g(t). Distinct years have positive prior probability.

For set S(y), coverage at t is Σᵧ P(y|t)1{t∈S(y)}. Weight by p(t), reverse the sums and obtain Σᵧ Pₚ(y)Pₚ(t∈S(y)|y). This equality holds for **actual** posterior mass, which can exceed nominal because of jumps and ties. It need not hold for g≠p. We checked the identity in both orders using integers and checked small tables by exhaustive enumeration. For the cross-prior columns the predictive law uses g while the reported mass still uses p.

|Nominal|Method|Matched prior range over 24 designs|Different prior range over 24|Below nominal with different prior|
|---|---|---:|---:|---:|
|68%|Equal tails|.70841–.75851|.55870–.75579|6|
|68%|Density|.69426–.84665|.52579–.84665|8|
|68%|Earliest shortest|.68658–.72559|.50563–.71501|17|
|68%|Density hull|.70211–.87358|.59700–.87358|6|
|95%|Equal tails|.95861–.97898|.87900–.97898|6|
|95%|Density|.95303–.96557|.86754–.96557|9|
|95%|Earliest shortest|.95254–.96186|.84726–.95775|12|
|95%|Density hull|.95303–.98099|.89991–.98099|9|

With uniform priors, s=2 and constant reference error, slope at year 20 has 95% density coverage .95583 with nine points on average. At year zero the one-sided edge raises coverage to .97791 and shrinks mean count to 5.85. Reverse at year 20 has the same .95583 but 18 points. The hull covers .97791 and averages 69, exposing an internal ambiguity apart from the edge. In the plateau center the density set covers .99920 and averages 45.85 points. On reverse the earliest shortest interval covers .96186 on average but .86822 at year 100, with 47 years below nominal. Earliest tie-breaking contributes to endpoint asymmetry. With s=5, reverse and constant error, a ramp analysis of uniform years gives .50563 coverage at nominal 68% by earliest shortest, versus reported mass .69032 on average.

All combinations and all conditional rows include every true year, mean point count, envelope count and mean omitted posterior probability. A count minus one gives distance for a contiguous interval. Density count excludes gaps. The hull check is a separate larger set. Each conditional row applies to both generating priors. No inference based on an isolated rare observation.

[Calculation](../../tools/date_coverage.py) uses mirrored normal tails, a power series below four standard deviations and a continued fraction above, checked at 65 and 84 digits for the same 40-significant-digit rounded tails, with an erfc cross-check away from underflow. The discrete masses are their exact integer differences on scale 10⁵⁰⁰. No epsilon tie rule. All masses positive. Decisions and matched-prior comparisons are exact for this finite law. Printed averages are floating point. An apparent 1 can omit a tiny probability. No claim of exact Gaussian arithmetic at a rounding boundary.

## I · Did four observations miss a second period?

Let k of 24 fictional units be later. Define C(a,b)=0 when b>a. Miss means selecting **no** later unit. All k, all nuisance counts and verified limits.

* Four distinct uniform units give C(24−k,4)/C(24,4). Independent draws with replacement give ((24−k)/24)⁴. Both guarantee a miss only at k=0. At k=24 a miss is impossible.
* Choose two complete pairs out of twelve uniformly. For h occupied pairs use C(12−h,2)/66. Every h from ceil(k/2) to min(k,12) is feasible, by starting with h singles and doubling k−h. Clustering increases miss probability. Even with clustering the probability is one only at k=0.
* Four uniform draws without replacement **within** a fixed eight give C(8−x,4)/70, x from max(0,k−16) to min(8,k). A complete miss is certain if all later units are outside, possible through k=16. No probability distribution over x is assumed.
* An unspecified choice of four distinct units has no defined sampling probability. The miss indicator is 1 for k=0, either 0 or 1 for 1…20 and 0 above 20. A deterministic selection could always miss for any one such feasible k. Zero seen leaves only the logical ceiling 20.

For designs with a stated random mechanism, exclude k after a miss if its **largest** miss probability over allowed arrangements is ≤.05. Give upper limit 24 following any hit. For true k above the zero-result limit, noncoverage occurs exactly on a miss. At or below it coverage is one. Worst-case miss is monotone and exact enumeration gives

|Random mechanism|Largest k retained after zero|Worst miss at next k|Minimum coverage|
|---|---:|---:|---:|
|Four distinct|11|15/322|307/322|
|Replacement|12|14641/331776|317135/331776|
|Two pairs|16|1/22|21/22|
|Uniform within eight|19|1/70|69/70|

The last bound requires the stated internal randomization. If that fails only the logical bound applies. These are coverage guarantees over repeated fictional selections, not posterior probabilities or proposed designs.

## J · Joint events

Suppose four events each have .95 probability of falling in **their own** intervals under one joint law. The union bound on failures and any single marginal give simultaneous coverage from .80 to .95. On 20 equiprobable labels give each event one different failure label to attain .80, or use a single shared miss label for .95. Four independent labels give (19/20)⁴=.81450625. Two independent labels each shared by one pair give (19/20)²=.9025. [Exact checks](../../tools/date_population.py) enumerate joint labels, all paired occupancies, ordered draws and combinations. A single region with .95 mass on one combined event has no such four-event guarantee.

For material dates Mᵢ and individual intervals [aᵢ,bᵢ], max Mᵢ is at least max aᵢ with probability at least .95 by considering the largest lower endpoint alone. It is at most max bᵢ with probability at least the simultaneous lower bound above. These one-sided bounds can be attained with coincident intervals and all misses below or above respectively. The earliest logically possible common use with zero delays is max Mᵢ. Any use requiring all four inherits its lower bound. No upper bound on actual use follows without an upper delay or linked record. Later additions need not precede first use of a smaller core. None of the four individual 95% premises is supplied for the book.
