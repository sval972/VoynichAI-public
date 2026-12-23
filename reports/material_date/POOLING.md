# C · Is agreement enough to call four values one event?

No. The following [planned](POOL_PLAN.md) Gaussian examples use arbitrary units. For observations X with mean μ and known covariance S, a normalized linear estimate w′X has mean w′μ and variance w′Sw. For a common mean the minimum-variance weights solve Sw=c1 and sum to one. Inverse marginal variance alone generally fails this equation. For four **distinct** true means μ=θ1+b(−3,−1,1,3), equal-item mean is θ, last event θ+3|b|. A common use requiring all four cannot precede that last event. Estimating the mean does not date such use.

|S|Optimal weights|Expected value|Variance|
|---|---|---|---|
|Identity I|¼ each|θ|1/4|
|diag(1,4,1,4)|(4,1,4,1)/10|θ−3b/5|2/5|
|I+11′|¼ each|θ|5/4|
|Two diagonal blocks [[1,½],[½,1]]|¼ each|θ|3/8|
|Blocks [[2,1],[1,5]] and [[5,4],[4,8]]|(32,8,12,3)/55|θ−83b/55|72/55|

The trend column is a sensitivity even for the last matrix. Interpreted as two actual items, the last design instead has μ=(u,u,v,v). Each pair has repeat noise variances 1 and 4, plus an independent item-level error of variance 1 or 4 shared within that pair. Precision averaging within each gives variances 9/5 and 24/5, hence expected pooled value (8u+3v)/11. The equally weighted item estimate targets (u+v)/2 with variance 33/20. Ignoring correlation gives marginal weights (20,8,8,5)/41, mean (28u+13v)/41 and actual variance 2280/1681. Four independent reads of one item with those independent noise variances estimate its one value with variance 2/5. A shared unit error adds 1 to this variance.

Grouping repeats first with their correct covariance reproduces the full solution for these blocks. For I+11′ carry the covariance 1 between pair summaries forward. Ignoring it gives 3/4 instead of 5/4. A constant bias +3 shifts every estimate by 3 without changing scatter. For a duplicate of one of three independent unit observations, use diag-blocks [[1,1],[1,1]] and I₂. Count the duplicate once, weights (1,1,2,2)/6 and variance 1/3. Four equal weights give actual variance 3/8 and would falsely suggest 1/4 under independence. No inversion of the singular matrix.

## Chance a difference escapes detection

Whiten by the known covariance and project away the common-mean direction. Under normal errors the three remaining coordinates are independent unit normals after orthogonal rotation. Their squared length has noncentral chi-square law with three degrees of freedom and noncentrality λ=minₘ(μ−m1)′S⁻¹(μ−m1). Flag above 7.814727903 (central upper 5%, unrounded cutoff used). λ=20b² for I and I+11′. For the paired correlation, within-pair squared length 4b² has eigenvalue ½ and between-pair 16b² has eigenvalue 3/2, giving 56b²/3. These are known-error calculations.

|b|Non-rejection, independent or common additive error|Non-rejection, correlated pairs|
|---:|---:|---:|
|0|.950000|.950000|
|¼|.866010|.872191|
|½|.559491|.586431|
|1|.024930|.034764|

A +3 bias leaves these values unchanged. Treating marginal variances of 2 in I+11′ as independent instead divides the true null statistic by two, giving .998649 non-rejection. This miscalibration is separate from the common error in the estimate.

[Exact weights and two numerical checks](../../tools/material_pool.py). For radius r and displacement a=√λ>0, integrating the shifted normal across circular slices gives Φ(r−a)+Φ(r+a)−1+[φ(r+a)−φ(r−a)]/a. At zero take the continuous limit. Independently use Poisson(λ/2) weights on central chi-square CDFs with 3+2j degrees of freedom and a geometric bound below 10⁻¹³ on omitted weights. Both inversions and all probabilities agree within 10⁻¹⁰. No rate transfers to historical material.
