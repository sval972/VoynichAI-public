# When can both spelling directions detect the same association?

**Identical sample and mark counts permit anything from no power to 97.8% in the examples.** A one-direction success need not give the other direction a chance. These are exact results on inventions only, 19 December 2026. No roster, spelling, closed result or new observation was used.

## What was varied

Use the [previous definitions and precedent check](TWO_SIDED_EDGE_FEASIBILITY.md). Each labeled edge carries a left flag Y and a right flag Q. Fix their separate totals on their own vertices. Write T for the number of edges marked on both sides. A joint benchmark assigns each admissible **vector pair** probability proportional to r^T. Equal overlap counts get equal per-assignment weight, even when the counts have different numbers of realizations.

Fix Y. At each right vertex with n edges, m right marks and h left flags, the overlap polynomial has coefficient C(h,t) C(n−h,m−t) at t. Under the benchmark multiply this coefficient by r^t and normalize over t. The normalizer factors across right vertices since each edge belongs to just one, and T adds. Interchange left and right for Y given Q. Neither conditional requires a random opposite vector. At r=1 these give the two original null laws. Compute each inclusive upper tail **at r=1** using the current opposite vector. Require both ≤1/20. This tests the union of the two conditional nulls because a joint rejection implies rejection of any true one. The benchmark is only a way to compute chances under specified alternatives. A simultaneous shuffle or product of p-values changes the question.

Each side has N/2 marks. A parallel block has one vertex on each side. A six-edge star has three marks at its center and three fixed marked singleton leaves. Opposing stars reverse the center side in half the blocks. Every cycle has alternating vertex banks of degree two with one own mark per vertex. Mixed blocks are one six-cycle and six parallel edges. Repeat the 12-edge design with distinct vertices at larger N, except for the single parallel bank. These are graph opportunities, without eligibility assumptions about actual pages.

## Exact joint rejection probabilities, rounded

Each cell gives r=1 / 2 / 4. Labels refer to edges, including parallel occurrences.

| Topology | 12 | 48 | 96 |
|---|---|---|---|
| Single parallel bank | .04004 / .13528 / .32024 | .02111 / .20738 / .64561 | .03282 / .44653 / .93804 |
| All centers left | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Opposing stars | .00250 / .01612 / .06824 | .00077 / .02735 / .23199 | .00095 / .08537 / .59995 |
| 12-cycles | .00049 / .00327 / .01541 | .02005 / .19721 / .62657 | .03102 / .43041 / .93040 |
| 4-cycles | .00195 / .01303 / .05943 | .01954 / .20325 / .66721 | .02813 / .42184 / .94007 |
| Mixed | .01563 / .05644 / .14886 | .02504 / .24283 / .70727 | .03289 / .46758 / .95015 |
| Parallel sixes | .04750 / .16125 / .37531 | .03089 / .29218 / .77457 | .04583 / .56955 / .97787 |

In the 96-edge left-centered case, left alone has probabilities .04583 / .56955 / .97787. Fixed right leaves give p=1 on that side always. Reversal swaps these conclusions. Opposing stars have no edge movable at both ends, yet independent blocks can carry the two decisions separately. For 12 edges each side needs a perfect three-of-six match (exact .05 under its null), giving .0025 together at r=1. For a single parallel bank both tests are identical. With one 12-cycle at r=1 only two of 64×64 vector pairs pass. Graph size does not measure independent replication or imply monotone power in every design.

## Verification and decision

[Script](../tools/invented_edge_power.py), `python -I -B -S tools/invented_edge_power.py`. Enumerate component assignments, verify each tilted conditional histogram against explicit opposite-fixed assignments, group by T and both complete null polynomials, and convolve components before testing the total. For one parallel bank of even size N choose one vector then count compatible vectors by C(N/2,t)². Verified this shortcut at sizes 2,4,6,8. Independently scanned bit vectors under the vertex constraints and ranked complete overlap matrix rows and columns on all seven 12-edge examples. Exact integer and fraction checks passed including exchange of banks, total multiplicity, size and inclusive equality. Full directional probabilities print with the joint values.

The most useful missing evidence remains the actual **joint** topology and own margins under a safe prospective selection. Individual opportunities cannot supply these. Vertex margins can themselves give away singleton flags. No such access proposed here. Unobserved shared states, selection or repeating the same mechanism can produce a strong association without either mark causing the other. No change to E1447 or a historical claim.
