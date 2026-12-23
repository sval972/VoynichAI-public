_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can repeated phrases erase the junction excess? | 19 December 2026

**In ZL a positive descriptive excess survives this deletion. IT is unresolved.** This is conditional on the documented continuity of the earlier TRAIN tokens. It is a retrospective bound on existing totals, with no new word lookup, score or significance test.


## Which occurrences count?

* [E1109 producer](../tools/run_E1109.py) and [audit](../tools/audit_E1109.py) use the complete E030 native strict TRAIN lists. The [E030 protocol](../experiments/E030_positional_protocol_v1.md), [builder](../tools/run_positional_inventory.py) and [verifier](../tools/verify_positional_inventory.py) trace these to E008 v1 converted loci by view and locus, with manifest checks, strict token and membership equality, page, source and split checks. The builder preserves the token list. The [placement code](../src/statistics/q_prefix_conditioning.py) takes every noninitial target with nonempty base, second word taking precedence over last, then last or interior. Use EVA only. There were no empty-base losses here.
* [E1569](E1569_JOINT_LENGTH_BODY_ORDER_REPORT.md) [pins](../tools/E1569.py) the same named E008 v1 conversion to SHA-256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`. Its [projection](../tools/E1569_projection.py) verifies source, alphabet, TRAIN, fold and strict-v1 membership. Page comes from the locus prefix. It drops exactly the first original word, checks ordered tail and whole token digests against E1504 states and augments lengths without collapsing word identities. [E1571 bindings](../tools/E1571.py) and [E1587](../tools/E1587.py) take the E1569 JOINT records with source checks. Grouped lengths do not define equality. All 682 ZL and 1,575 IT lines survive, with 5,000 and 12,676 tail words respectively, matching the original boundary totals.
* [E1587's table](E1587_PHRASE_ORIENTATION_REPORT.md) reports **46 and 220** same-order occurrence matches. The [counting code](../src/statistics/crossline_pair_orientation.py) excludes identical-word pairs from matches. It multiplies within-line multiplicities across different lines on one page, counting each unordered line pair once. The support check for possible orientation changes does not filter the pooled totals. The denominators of 220,125 and 1,457,940 cross-line comparisons on 73 and 88 pages include opportunities even when a pair is ineligible to match. Use neither reverse matches nor adjusted rates. [E1173](E1173_LOCAL_COMPOSITION_PHRASE_REPORT.md) uses a different, leaf-based comparison.

The lineage supports this correspondence more strongly than sizes alone. E030 relied on its then-current manifest. No earlier artifacts were opened to prove that its bytes equal the later pin. The inference requires faithful continuity of strict tokens, page and line identities, and the old integrity checks.

## Removal and recalculation

For each page and each ordered pair of **different entire words** beginning at word two or later, retain all occurrences on one arbitrary line containing it. Remove its junction observations on the other lines. Fix one retained occurrence as anchor. Each removal uses a distinct same-order cross-line occurrence match against that anchor. A junction has only one ordered pair, even when adjacent junctions share a word. Thus the cost is at most the reported number of matches, for any choice of retained lines. For multiplicities 3 and 1, retaining the latter costs three removals. One distinct phrase or one line pair would undercount.

Leave every first junction and identical-word pair untouched. No word changes, new neighbors, role changes or within-line deduplication. Recompute the expectation with the surviving margins. For binary preceding and opening indicators with totals j,k and joint count a, the centered cross-product is C = a − jk/n, zero for an empty stratum. An initially constant margin remains constant wherever data remain.

### Loss in one stratum

Delete t of n slots, retaining r = n − t. For nonempty parts write p,q for the two deleted indicator means and z,w for the retained means. Expanding C gives

    C_before − C_retained = C_deleted + (tr/n)(p−z)(q−w).

By 2|xy| ≤ x²+y² applied to centered observations and then to the between-part term, absolute loss is at most the average of the two variance losses. For one indicator put h = max(p,1−p). Its loss is bounded by

    t p(1−p) + (tr/n)(p−z)² ≤ t [h − (t/n)h²].

On [1/2,1] the maximizing h is 1 when 2t ≤ n and n/(2t) otherwise. Thus the bound is n f(t/n), where f(u) = u(1−u) through 1/2 and 1/4 thereafter. Zero deletions cost zero. Exhaustion leaves only the original C, bounded in magnitude by n/4. Deleting all joint ones from otherwise joint zeros attains the first branch. Beyond half, start with joint zeros and joint ones as evenly divided as possible. Remove all joint ones (the smaller class if unequal) and enough joint zeros to reach t. Odd n incurs integer rounding.

### Pooling without locations

Let N,S be the original slots and strata with both indicators variable. Of T deletions in those strata, at most min(T,S) strata can be touched. Every untouched variable stratum takes at least two slots. Hence touched size M ≤ U = N − 2 max(S−T,0). Concavity of f (slope decreases to zero then stays zero) gives total loss ≤ M f(T/M) by size weighting. This grows weakly with M at fixed T, with derivative (T/M)² or 1/4. It also grows weakly with T at fixed feasible M. Therefore B(T) = U f(T/U), defined as zero at T = 0, is nondecreasing. Use the entire match count as a generous upper bound on T, even though many removals may be impossible or outside variable strata.

| TRAIN reading | N / S | Observed − expected | First T with adequate bound | B(T−1) / B(T) | Matches | B(matches) | Conservative residual floor |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL | 420 / 94 | 728 − 685.159295 | 51 | 42.469880 / 43.212575 | 46 | 3197/81 | 3.371568 |
| IT | 1,598 / 273 | 1,600 − 1467.221130 | 150 | 132.554815 / 133.357988 | 220 | 69960/373 | −54.781453 |

The thresholds hold across ±0.0000005 around each displayed excess. Floors round down. At the two match ceilings U is 324 and 1,492 respectively. The thresholds are necessary under this relaxation. They do not establish attainable deletion patterns. In particular the IT floor does not show that the effect can be erased.

## Checks and decision

Run `python -I -B -S tools/phrase_deletion_bound.py` from project root. The [independent checks](../tools/phrase_deletion_bound.py) verified 26,788 page and retained-line choices on three five-word binary lines up to line permutation, plus adverse examples. They checked all 125,969 four-cell table and subdeletion combinations through size 12, including 57,072 negative starting excesses and 1,819 exhausted cases. For 23,750 pooled shapes of up to four variable strata of sizes two through six, summing the actual maximum losses per shape checked every underlying table combination. Integer examples also confirm that the relaxed bound can allow sufficient loss at both thresholds without constraining the original margins or phrase locations.

