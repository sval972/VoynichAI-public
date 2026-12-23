# How much can a row-wide blank count tell us?

21 December 2026 · Inventions only · [Decision](../WHOLE_ROW_FEASIBILITY.md)

## Binary counts

There are N potential blanks between marks. Each of c ordinary true gaps shows a large blank with probability a and each ordinary nongap with probability b. At one further site the lower-count row has probability b and the higher-count row has probability t. For equal-strength real gaps t=a. Independently within a row, the other sites sum to

\[
 D=\operatorname{Bin}(c,a)+\operatorname{Bin}(N-c-1,b).
\]

Convolve the two mass functions. For threshold h, the chance of at least h large blanks with special probability u is \(P(D\ge h)+uP(D=h-1)\). Coupling the two versions using a shared uniform at the special site gives a difference of \((t-b)P(D=h-1)\). Binary paired credit with ties half is \(1/2+(P_{\rm high}-P_{\rm low})/2\), since simultaneous positive calls cancel. This last equality requires no independence between rows. Coupling calculates the marginals and makes no assumption that the two physical rows are copies.

For t>b the best binary count threshold is one plus any mode of D. At equality all thresholds tie. For t<b a constant call gives .5 and any informative increasing threshold does worse. For the same direction and an arbitrary binary rule of the count, the signed mass difference at h is \((t-b)[P(D=h-1)-P(D=h)]\). D is unimodal because convolving with each Bernoulli preserves the single change of sign in successive differences (each new difference averages two neighbors). Thus an upper threshold also captures all positive differences when t>b.

**N=35, c=5, a=.85, b=.04.** Threshold six is optimal for t>b. The low-count probability is .462881. The two final columns concern direct ranking of the sixth widths in independent rows. The first assumes continuous widths, the last the integer renderer's latent law.

| t | High-count probability | Binary credit | Continuous | Integer |
|---|---:|---:|---:|---:|
| .85 | .715973 | .626546 | .648327 | .639832 |
| .50 | .606612 | .571866 | .584235 | .579411 |
| .20 | .512875 | .524997 | .529299 | .527621 |
| .04 | .462881 | .500000 | .500000 | .500000 |
| 0 | .450383 | .493751 | .492675 | .493095 |

For continuous widths define a(z), b(z), t(z) as survival probabilities at z. The same convolution with these three functions gives the survival of the h-th largest width. Integrating the high-row survival against the low-row rank distribution gives the independent-row win probability, adding half ties at atoms when needed. In the table ordinary and large components have the same respective continuous laws across rows with all large values above all small values. Condition on the two large counts. If the compared ranks occupy different components the result is fixed. Otherwise compare the r-th and s-th descending entries of two independent samples of sizes n and m in the same component. The first wins exactly when at least r of the top r+s−1 pooled ranks belong to the first sample. This is a hypergeometric tail. For integer widths uniform on 0–3 or 6–10, difference successive rank survivals to get masses and sum wins plus half ties.

**Opportunity bias.** Equal opportunity counts with equal independent laws give .50 by symmetry. Giving one nominally positive row 45 opportunities against 35 but keeping only five gaps raises its binary probability to .576065, binary paired credit to .556592 and integer-rank credit to .565089. The realized length control in the challenge moved the other way. One hundred trials cannot establish equal chances. More opportunities, slower scanning or different spatial scale and different numbers of required gaps are separate problems. Comparing rank three with rank six on identical widths 9, 8, 6, 5, 3, 2 gives 6 versus 2 by construction.

**Right answer for the wrong reason.** Suppose both rows have five clear true gaps of width eight. The higher-count row's extra true gap is one pixel wide. An unrelated opening within a written body is seven pixels wide there. If every other opening on both rows is at most two pixels, the sixth rank picks the higher-count row and counts exactly six large openings. It missed the additional true gap completely. Sorting destroys the information needed to detect this error.

[Exact convolution and enumeration](../../tools/whole_math.py) tested all c at N through seven over four special rates. [Separate checks](../../tools/whole_verify.py) enumerate ranked permutations and integer width tuples. Parameters describe invented observations only.

## Ordering is a joint constraint

Use one-based indices. For N source rows and M=N+k observed tracks with extras only, strict monotonicity gives \(\binom{M}{N}\) embeddings. Row i can land at any u in [i,i+k]. There are \(\binom{u-1}{i-1}\binom{M-u}{N-i}\) such assignments. For i<j forced to u<v the number is

\[
 \binom{u-1}{i-1}\binom{v-u-1}{j-i-1}\binom{M-v}{N-j}.
\]

Out-of-range binomial factors are zero. In particular v−u must be at least j−i. Each factor chooses tracks in one open interval. Additional fixed anchors simply split intervals, requiring consistent order and identity. For four rows in six tracks none of 15 assignments maps 2→3 and 4→4. For five in seven, four of 21 permit 2→3 and 4→6.

With one missing row and one extra track at equal total N there are N² alignments under exactly that error model. Choose the missing source and the unused track. For each missing source, shrink later row indices by one, retain a distinct unassigned state and apply the same interval products. With the first and last rows independently anchored to the first and last tracks, only (N−2)² alignments remain. These counts are possibilities, not probabilities.

* Five rows, seven tracks, endpoint anchors. Compare rows 2 and 4 using widths [0,8,3,5,2,2,0]. Separate ranges 2–4 and 4–6 admit a loss at tracks 3 and 4, but leave nowhere for row 3. All ten jointly feasible assignments win. Replacing each value v by 9−v makes all ten lose. Separate bounds are [0,1] in both examples. No editorial hint was used to choose an alignment.
* Five rows, five tracks, endpoint anchors, one missing and one extra. With three identical interior tracks scored six, three of nine alignments assign both targets, all ties. Six leave a target unassigned. Widths [0,7,5,3,0] give wins in all three assigned cases, yet the full worst-to-best interval is still [0,1]. A duplicate track with an indistinguishable raster supplies no new independent anchor. Known order alone cannot identify which target is gone.

[Exact solver](../../tools/whole_embeddings.py) caps enumeration at ten rows, twelve tracks and at most one missing row. It verified 560 joint count tables against explicit choices through seven rows and three extras, with and without endpoint anchors. Synthetic wrong identities, split and merged tracks, duplicates, ties and measured zeros have separate tests.

For W wins, L losses, T ties and U unknown or wrongly assigned pairs among n, the no-assumptions envelope is \([(W+T/2)/n,(W+T/2+U)/n]\). Known alternatives on one page can tighten it by minimizing and maximizing the **sum** over one compatible embedding for the page. Nine wins, four losses, three ties and four missing give [.525,.725]. With fixed observed margin five, adding a fifth missing pair can permit equality. Six can permit reversal. Neither a wrong row that happens to win nor an abstention may be dropped.
