# Can recalibrating E1833 change which spelling comparison won?

20 December 2026 · **No.** A common change can improve both forecasts against the baseline on these same observations. It cannot change any direct preference between them. The old decision remains unresolved. This is arithmetic on published TRAIN summaries and inventions. No historical predictions, resamples, ledgers or source observations were accessed.

[E1833 report](E1833_INITIAL_Q_SUCCESSOR_TRANSFER_REPORT.md) · [frozen rules](../experiments/E1833_INITIAL_Q_SUCCESSOR_TRANSFER_PROTOCOL.md) · [method](../tools/E1833.py) · [subsequent review](RESEARCH_REVIEW_20261108_EDIT_FORECASTS_AND_ROLE_ALLOCATION.md) · [reproducible checks](../tools/successor_calibration_limits.py)

## What cancels exactly

E1833 takes two consecutive noninitial words, predicts the entire successor or one unknown category and matches donors in other folds. ALT toggles one initial q on the predecessor, excluding lone and repeated initial q. SHAM uses a one-substitution neighbor of ALT with the required flags, widths and roles. Group matching and the four-per-arm per-group cap leave equal sample size n for the two arms **within each query**. The successor text does not set selection priority.

Let B be BASE, U the union of offered successor words, b=B(U), H the observed hit indicator and X either donor law. With the 25-observation prior, X(w)=[25B(w)+count_X(w)]/(25+n), and p=X(U)=(25b+n)/(25+n). The shared positive baseline includes a possible unseen successor outside U. Hence 0<b,p<1. In bits,

    log₂ X(w)/B(w)
      = H log₂(p/b) + (1−H) log₂[(1−p)/(1−b)]
        + H log₂[X(w|U)/B(w|U)]
        + (1−H) log₂[X(w|outside)/B(w|outside)].

The last term vanishes. Outside U both arms simply scale BASE by 25/(25+n). Inside U the **conditional** laws can differ. Replacing p by any common interior value for that query while preserving both conditional distributions adds exactly the same term to each arm. ALT/SHAM therefore stays identical for every observation, every equal-group mean, every omission and every resample of the same groups with the same weights, even for query-dependent calibration or recalibration inside an omission. Endpoint values that assign zero to the observed event make a log comparison undefined. Changing eligibility, smoothing within U, folding or weighting would be different questions.

| Reading | Queries / groups | Hits | Unequal observed probabilities | Tied hits | Known misses | Unknown misses | ALT−SHAM bits, group range |
|---|---:|---:|---:|---:|---:|---:|---|
| ZL | 937 / 36 | 93 | 87 | 6 | 670 | 174 | +.084024 [−.004743, +.243051] |
| IT | 2,855 / 43 | 381 | 342 | 39 | 2,018 | 456 | +.013578 [−.058723, +.102378] |

Only hits with unequal donor counts can contribute to this direct log contrast. A tied hit has equal **positive** counts. The unequal counts do not reveal the direction of each contribution, how many hits occurred in each group or whether both arms offered every such hit. At least one ALT advantage is necessary for each positive mean. Raw hit rates 9.93% and 13.35% cannot be subtracted from equal-group predictions to reconstruct calibration. For example, groups with 1/1 and 0/9 hits give equal-group 50% versus pooled 10%.

Preference required more than .02 bits against each rival in full and every deletion and positive lower endpoints, plus calibration within .08. Both ALT−SHAM lower endpoints fail. IT also fails the point threshold. The reverse full means are negative. A common recalibration cannot make either preference pass, even if it fixes every calibration error.

## What can improve together?

Apply a common additive intercept t to the **natural** log odds of p. Use the same within-group query means and equal weights on groups throughout. The mean natural log score change is

    G(t) = mean[H t − ln(1−p+p exp(t))].

All conditional terms and reference scores cancel. With g=mean(p−H), G(0)=0, G′(0)=−g, G″(t)=−mean[pₜ(1−pₜ)] ≥ −1/4. Thus G(t) ≥ −gt−t²/8. For positive g the intercept must move down. The fitted maximum gains at least 2g²/ln 2 bits, by trying −4g. Both hits and misses exist, so the unconstrained intercept has a finite optimum. To protect six-place display rounding, use g₀ equal to the displayed gap less a full .000001. At −4g₀ the same lower bound with g₀ holds. The script bounds ln 2 from above by the positive atanh series and a geometric remainder, then rounds improvements down.

| Reading | Published g | Trial t | Improvement at least, bits | Published ALT loss to B | Implied SHAM loss to B |
|---|---:|---:|---:|---:|---:|
| ZL | .123455 | −.493816 | .0439759 | .079949 | ≈.163973 |
| IT | .201869 | −.807472 | .1175816 | .265747 | ≈.279325 |

The lower guarantees are smaller than the losses. They give no upper bound on attainable improvement and do not settle post-fit adequacy versus B. A full-sample intercept need not calibrate every deletion. This is an in-sample diagnostic, with no proposed change, refit or validation.

## Why the gain conditional on a hit is missing

Subtracting binary log terms requires b, p and H together under the right weights. A mean calibration difference does not supply them. Even the sign of the within-hit comparison to BASE is not determined by this reporting scheme.

For a concrete check use two equally weighted queries with empty layout counts. On each, both arms offer the first two of three known categories once each. BASE on those three and unknown has probabilities (4,x,35−x,1)/40, from role counts (3,x−1,34−x,0) and add-one. Observe the first category for one query and unknown for the other. Assign x=3 and 10 respectively, or reverse them. Both assignments give full likelihood product versus BASE 875/729, summed gap −79/216, identical event counts and identical ALT−SHAM results. The hit's conditional ratio versus BASE changes from 49/51 to 49/43. Appending two common misses with x=10 makes the mean gap positive in both without changing the reversal. Identical contributions from distinguishing donor queries can also be appended. This example demonstrates information loss, without attempting to reconstruct the historical rows or their exact margins. A separately reported equal-group binary log contrast to BASE would suffice for subtraction.

## Related denominators

* [E1578](E1578_REMOTE_CONTEXT_REPORT.md) assigned two nonadjacent positions on a page using exact versus edge-variant anchors. Of 92/564 selected pairs just 2/14 were informative in 2/8 groups. No performance comparison followed.
* [E2244](E2244_ANNOTATED_LEMMA_REPORT.md) compared any single insertion within Latin sentences at matched candidate POS. The [counter](../src/statistics/lemma_control.py) groups by shorter **occurrence** and longer POS, then averages within informative 100-sentence blocks and equally over blocks. Of 490,597 candidate strata, 2,137 had both kinds of candidates in 225 of 228 blocks, covering 251 different shorter forms. Pooled shared-lemma rates were 3,104/11,705 = 26.52% and 7,793/625,529 = 1.25% overall, 1,098/2,664 = 41.22% and 108/3,120 = 3.46% on the matched subset. Those subsets are already included. Published 43.4% and 4.0% use the block weights. No conditioning on a successor, no successor comparison by lemma class.
* [E2245](E2245_RELATIVE_CONTEXT_REPORT.md) used 679 first-word-omitted records per reading. From 4,968/5,023 retained words subtract 679 last words to get 4,289/4,344 positions with successors. Remove 3,254/3,342 familiar queries, leaving 1,035/1,002 unfamiliar. Another 1,004/972 had no matched donors. Only 31/30 positions, all different forms in 16 groups each, against 200/50 forms/20 groups required. The [code](../src/statistics/relative_context.py) supplies the actual following width and predicts only the following initial. **Vector** differences above tolerance occurred at 28/24 positions in 16/14 groups versus 100 in 15 required. This differs from E1833's observed-category differences. No aggregate performance or annotated headword grade.
* [E2246](E2246_CANONICAL_FAMILY_REPORT.md) bounded conflicts for one fixed dictionary on 371/390 occurrence pairs, each with 168 distinct edges. It forced 82/84 misses within that model, without measuring headwords. The [cycle review](RESEARCH_CYCLE20_REVIEW_20261123.md) keeps these three claims separate.

None supplies the missing binary component of E1833 or a joint successor-versus-headword calibration. See the [separate Irish control](IRISH_SUCCESSOR_CONTROL.md).
