# E1467 — A rank bound on two-state spelling across a fixed cut

Cycle 79 block 1. A production law whose past and future
communicate only through two hidden states predicts a joint
prefix/suffix probability matrix of rank at most two. A
second-order observed-sign law with a fixed sign on either
side of the cut predicts rank one for the projection here.
A law retaining more information can exceed either bound.
E1185 counts states for a supplied documentary shelf.
E1192 compares additive and interactive next-sign fits.
This test imposes a separate necessary constraint on the
joint distribution and fits no generative model.

Use the separate E1165 derived TRAIN frames. Select words
of at least six literal signs at interior word positions.
Cut after sign three. Given the central pair (signs three
and four), tabulate sign two by sign five. Each side has
two designated literal categories plus OTHER. The prefix
restrictions involve only the first three signs. Suffix
restrictions include the fixed first suffix sign and suffix
length at least three. The joint mass sums at most two
outer products for a two-state cut, even after those
separate restrictions and normalization. A second-order
law whose stop probability is also local forgets the earlier
prefix once signs three and four are known. These statements
require a shared law across evaluated groups, with no extra
information crossing the cut or coupled admission filter.
The results refer to the admitted records and the supplied
role. Mixtures of different laws may increase rank.

Use TRAIN folds 0/1 for design and 2/3/4 for scoring. For each
central pair present in both design views, take the two row
signs and two column signs with greatest minimum occurrence
count across views, breaking ties lexically. Keep all design
margins and group counts. An anchor qualifies with at least
30 words in six groups and every projected row and column
count at least five per design view. Choose the anchor with
largest minimum projected margin across the two views, then
largest minimum word count, then largest minimum group
count, then lexical anchor. Do not select on joint rank.
If no anchor qualifies, stop. On the selected anchor each
scoring view needs 80 words, 12 physical groups and every
row and column count at least eight. Stop at a missed gate.

Form the joint probability table within each scoring group
having admitted words and average tables with equal weights.
Resample entire groups 2,000 times with seeds 1467000/1467001.
Use the 95th percentile of the Frobenius distance of a
resample from the original table as a conservative radius
for the singular-value perturbation bound. This is an
approximate cluster-bootstrap diagnostic for the reused
groups, rather than an exact test or a population guarantee.
Subtract the radius from the third and second singular
values, respectively. ABOVE_TWO requires both third-value
bounds >.005. CONTEXT_DEPENDENCE_ONLY requires both second-
value bounds >.005 when ABOVE_TWO misses. Otherwise
UNRESOLVED. Report all singular values, radii, bounds,
group margins and prespecified decisions. A miss cannot
establish a low-rank law. No threshold or anchor rescue.

Four derived TRAIN passes. No protected, original, image,
external or nested historical runner access. Audit direct
SVD versus a symmetric block-eigenvalue calculation,
independent group tabulation and vectorized resample means.
Owned fixtures verify rank after separate restrictions,
higher-rank construction, design separation and output
envelope. Per phase cap 90 seconds and 4 MiB. Preserve
failures and retire unused passes.
