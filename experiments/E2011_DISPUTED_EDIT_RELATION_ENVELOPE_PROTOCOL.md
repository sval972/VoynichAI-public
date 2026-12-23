# E2011 — A lower bound over disputed one-edit classifications

## Frozen input and observables

Use the E008 derived strict TRAIN archive at SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
One producer and one auditor pass. The literal history
lookup returns UNKNOWN in the bounded index. Reconcile E008,
E1991, E1997, E2003, E2009 and E2010 authored records and
their closed scopes. No earlier result bodies, new
mapping files, raw, external, image, other witness or
protected input.

Recreate E2010's exact roles, word identities, target and
donor parities, other-fold fitting, codepoint-derived width
probabilities, canonical mapping and original packed q.
Both typed and canonical one-edit graphs stay distinct.
Edges shared by the two count as near in every admissible
relation. Edges absent from both never count as near.
An edge present in exactly one may be counted or dropped,
independently of the other disputed edges. Each edge is
an unordered pair of distinct typed forms. Equality is
unchanged and stays disjoint from the near relation.
Compute the lower bound allowing a separate decision in
each page parity. A coherent relation fixed across the
whole manuscript is contained in this larger envelope.

Require the E2010 support of at least 5,000 cross-role
opportunities from 25 groups and 50 observed discordant
matches from 15 groups per witness, with all contributing
parts retained. Verify original 30,633/220,169
opportunities in 30/42 groups, with 403/2,341 affected
pairs in 23/38 groups. Reproduce the published typed and
canonical excess points at displayed precision, and
preserve each original witness outcome. Do not read their
archived result bodies.

## Exact minimization

Work in integer numerator units of Q^2, with Q=10^12 and
n opportunities per part. For edge e=(a,b), let d_e be its
observed count times Q^2 minus its expected count numerator.
The expected count uses every fixed cross-role opportunity
weight and both directions of the role product. Let
c_e=2*n*m(a)*m(b), where m is the original minimum packed
word mass over roles. This is the amount by which including
the edge lowers the untruncated favorable cap numerator.

Let V be the near lift over shared edges minus the exact
lift. Let W be n times the exact common-mass square sum
minus the common near products on shared edges. For any
subset S of disputed edges, the excess beyond its own
favorable two-spelling cap is

    V + sum(d_e for e in S) − max(0, W − sum(c_e for e in S)).

The expression is the smaller of two affine functions of
the chosen edges. The minimum over all S is therefore

    min(V + sum(min(0,d_e)),
        V − W + sum(min(0,d_e+c_e))).

The sums in the two terms are over disputed edges. Choose
edges with negative coefficients to attain each affine
minimum. The smaller candidate is the exact per-part
minimum. Retain negative values and values in both cap
regimes. The two original graphs are admissible subsets,
so the lower bound must lie at or below both original
excesses in every part. Sum the part minima before
dividing by fixed group opportunities; this gives a valid
lower bound for any consistent choice across parts. It
does not assert that independently optimized assignments
can all be realized by physical sign choices.

## Decision and verification

Weight physical groups equally. Fix 2,000 resamples and all
single-group deletions with seeds 2011000 and 2011100.
A robust exclusion through the envelope requires a positive
group range and a mean and every deletion above one per
thousand for each specified witness. Report both, IT only,
ZL only or OPEN. An open bound supplies no coherent rescue,
and a lower bound within a margin is not equivalence.
Unsupported results keep coverage and both fixed endpoint
arithmetic but never change the exact previous verdicts.

Use independent cross-line exact counts and packed masses.
Check the affine minimum against exhaustive small graphs,
confirm sharpness by evaluating both branch minimizers,
and reconcile observed membership and fixed endpoints.
Qualify both full invented pipelines and relevant tests.
Store per-part signed sums, fixed coefficients and digests,
not reconstructed text or an exponential assignment list.
Verify only new outputs and receipts.

Serial local CPU cap 600 seconds, 512 MiB peak working set
and 4 MiB uncompressed results per phase. Checkpoint after
fold and physical group. One attempt per phase. Preserve
original preparation failures and any native partial. No
retry, backfill, protected material or alternate roster.
