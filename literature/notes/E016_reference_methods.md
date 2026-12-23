# E016 methodological source note: reference dependence and predictive follow-up

Reviewed 2026-09-19 while the frozen E016 numerical run was executing. These sources did not change its protocol, source selection, units, references or endpoints. No corpus was downloaded or new Voynich holdout exposed. This note is a targeted methodological check, not a complete novelty review.

## Plain-language explanation

A statistical pattern can look larger when there are more distinct symbols or fewer observations. Comparing it with scrambled versions helps answer a specific question, but the scrambling rules matter. Established research already studies these difficulties, so simply finding a reference sensitivity is not automatically a new scientific discovery. A useful next check is whether the pattern improves prediction on source pages that were excluded from fitting.

## Primary sources and scope

1. Liam Paninski (2003), *Estimation of Entropy and Mutual Information*, Neural Computation 15. The [author's research page](https://sites.stat.columbia.edu/liam/research/info_est.html) links the paper; the [author-hosted abstract](https://sites.stat.columbia.edu/liam/research/abstracts/info_est-nc-abs.html) and a [primary-paper copy](https://www.cco.caltech.edu/~theory/paninski.pdf) describe the results. It analyzes estimation bias and regimes where conventional corrections or error intervals can be misleading. Application here: do not call our finite-sample reference difference an unbiased estimate or its resampling spread a population confidence interval. We have not implemented Paninski's estimator or verified every theorem condition for these text samples.

2. Nguyen Xuan Vinh, Julien Epps and James Bailey (2010), *Information Theoretic Measures for Clusterings Comparison: Variants, Properties, Normalization and Correction for Chance*, JMLR 11, 2837–2854. [Publisher page](https://jmlr.org/papers/v11/vinh10a.html). The authors study chance adjustment for clustering comparisons, particularly sparse data relative to category counts. E015/E016 use custom grouped endpoint references, not their normalized clustering measure. The general need to specify a randomness model is relevant; their conclusions must not be transferred wholesale to manuscript causation.

3. Simone Romano, James Bailey, Vinh Nguyen and Karin Verspoor (2014), *Standardized Mutual Information for Clustering Comparisons: One Step Further in Adjustment for Chance*, ICML/PMLR 32(2), 1143–1151. [Publisher page](https://proceedings.mlr.press/v32/romano14.html). Their abstract addresses selection tendencies that can remain when comparing many clusterings with differing category counts or sample sizes. This reinforces retaining all fixed alternatives and avoiding a post-hoc winning representation. We have not implemented their standardized measure, and E016 has no p-values or winner selection.

Searches used: `Paninski 2003 Estimation of Entropy and Mutual Information original paper pdf`; `Vinh Epps Bailey 2010 Information Theoretic Measures for Clusterings Comparison correction chance JMLR`. The additional Romano paper was followed from those results. Publication years above come from the actual papers/publisher records; search-engine crawl/relative-age metadata is not an event date. Abstracts and author/publisher pages were read through the web tool; no full-review claim or quotation is made.

## Independent algebra for a predictive diagnostic

This paragraph is our derivation, not a result attributed to the papers above. Let X be a preceding edge, Y the following edge, and C a declared control context. Let p be the evaluation distribution, q0(Y|C) a fitted baseline and q1(Y|X,C) a fitted contextual predictor, with positive probabilities. The expected held-out log-score gain is:

G = E_p[log2(q1(Y|X,C) / q0(Y|C))]
  = I_p(X;Y|C)
    + E_C KL(p(Y|C) || q0(Y|C))
    - E_(X,C) KL(p(Y|X,C) || q1(Y|X,C)).

Insert and subtract the log true conditional probabilities to obtain the identity. Consequently, held-out gain is not automatically true conditional MI or a lower bound: baseline and contextual approximation errors differ. However, a properly separated, fixed comparison directly tests whether a specified simple predictor improves excluded-page scores. Positive gain does not establish grammar, semantics, the source language or a historical production mechanism.

A follow-up can match training/evaluation word-window budgets across the fixed native and historical sources, separate physical source groups, freeze smoothing/control choices, and inventory unseen units/context support. It should preserve all failures rather than tune until the historical and target scores separate. Exact design remains to be frozen after E016; no new predictive experiment is executed by this note.
