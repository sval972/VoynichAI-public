# E051 v1 - Exact marginal expectations for order-invariant repetition

Frozen 2026-09-22 before new multiplicity aggregates. Native-only diagnostic motivated by H011c; no language comparison or replication of Hauer-Kondrak's Currier input. Use every E049 original occurrence in the same four source/panel configurations; preserve all positions, lengths and physical groups. Main holdouts remain unopened.

## Statistic and references

For a unit word w, define its multiplicity partition as the descending list of positive unit counts. Define C(w)=sum_u choose(count_u,2), the number of equal-unit position pairs. This statistic is invariant to bijective symbol renaming and within-word permutation, unlike exact-order feasibility. ABAB, AABB and ABBA share partition(2,2) and C=2. Arbitrary anagrams preserve it; they are neither supported nor rejected simply by this invariance.

Stratify by physical-folio group and exact number L of panel units. For n words, M=nL positions, pooled unit counts c_u and column counts c_ju:

POOL is uniform permutation of the M distinguishable unit slots among all word slots. E[sum C] = n*choose(L,2)*sum_u c_u(c_u-1)/(M(M-1)) when M>=2, otherwise0.

COLUMN independently permutes each position column among the n words in its stratum. E[sum C] = (1/n)*sum_{j<k} sum_u c_ju*c_ku. Equal columns are independently permuted; sampling within a column is without replacement, but two different columns are independent. If n=1 COLUMN exactly preserves the word and supplies no counterfactual freedom.

Both references preserve folio, exact unit length and pooled unit inventories; COLUMN additionally preserves positional unit frequencies. The references are artificial conditional arrangements, not historical text models. Shuffled STA sequences may not be canonical encodings. No synthetic word is decoded or filtered, and no null arrangement is interpreted as possible handwriting. Exact first moments suffice for this question, so no Monte Carlo run, random seed search, null variance, tail probability or significance threshold is introduced.

## Frozen aggregation and diagnostics

Primary: for each physical group, sum observed C and reference E[C] over its length strata, divide by that group's token count, then average equally across physical groups. Report observed minus each reference; also COLUMN minus POOL expectations. Secondary: pooled totals divided by total tokens. These are descriptive effect contrasts with identical lengths within each comparison; no cross-representation absolute strength ranking.

Retain every occurrence's original units, partition, C and repeated-unit flag. Preserve every stratum's word IDs, length, n, pool and column margins, exact rational expectations, observed C and partition counts. Preserve per-length observed partition histograms and repeated-word counts, and per-folio observed/reference scores, both residual signs and the complete leave-one-folio-out primary residual range. No winner-selected length cutoff or common-partition subset.

Report support explicitly: number of singleton strata and tokens; strata/tokens with n>=2; number of columns with at least two distinct unit values; tokens and unit positions in strata with at least one such variable column (COLUMN can change assignments); tokens in strata with L>=2 and at least two variable columns (necessary, not sufficient, for changing multiplicity). Fixed-marginal references may still preserve C even when positions move. All singleton/uninformative strata remain in the primary denominators.

## Verification and inference

Before native execution, exhaustively enumerate tiny pooled permutations and independent column permutations to verify exact expectations. Include identical/repeated units, one word, one unit per word, renaming, arbitrary anagrams, same partition/different order, multi-character labels and invalid unequal-length groups. Test synthetic cases with zero residual and with positive/negative residuals.

Independent native verifier derives C by explicit pair comparisons, partitions by grouped counts, expectations by separate slot-pair/count arithmetic, and reconstructs every stratum, length, folio and global denominator. Check fractions exactly and primary floats within1e-12. All previous seals must pass; preserve failures. No language acceptance/rejection criterion. Residual dependence beyond these margins is not semantics; lack of residual is not proof of independent writing.

Local CPU, target under one minute and<30MB. Plain-language report must distinguish observed patterns, artificial references, unit sensitivity and missing known-language calibration. Next step determined from the audit without extending this statistic into an uncalibrated language ranking.
