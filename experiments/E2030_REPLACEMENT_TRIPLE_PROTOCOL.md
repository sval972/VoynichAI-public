_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2030 — A centered three-word replacement pattern at fixed role marginals

## Exact input and opportunities

Read only the strict derived E008 TRAIN corpus
`results/E008/v1/converted_loci.jsonl.gz` at SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
One producer and one auditor for the new question.
Literal lookup UNKNOWN_IN_INDEX_COVERAGE, reconciled with
E008, E1367/68, E1569/70, E1985, E2019 and E2029.
No previous result body, images, raw corpus, external,
other witnesses or protected data.

Retain E2019's complete original held part frame, held
physical group folds, broad first, interior and final
roles, fixed familiar vocabulary, and full opposite-
parity familiar donors. Reproduce the 30,633/220,169
cross-role possibilities and the original 75,910/1,422,324
triples in 27/38 physical groups. Each triple uses one
slot per role and three distinct physical lines. Apply
E2029's replacement-only relation G in the same separate
typed and canonical units, where one continued local
span replaces a short unit with two, and a pure one-
unit insertion cannot yield the longer spelling.
No actual target lengths are supplied. Fit positive whole-
word marginals q from the same available data, with the
10^12 exact integer packing.

## Two distinguishable predictions

For an event G and roles r,s with distributions q_r,q_s,
double-center the event:

`H_rs(x,y) = G(x,y) - E_qs G(x,Y) - E_qr G(X,y) + E_qr,qs G(X,Y)`.

For a triple and middle role s, form
`T_s(x,y,z) = H_rs(x,y) H_st(y,z)
                 - E_qs[H_rs(x,Y) H_st(Y,z)]`.
Take the mean T of the three choices of middle role.
The integrated subtraction matters when the outer
two slots are the single coupled pair. For any slot
T has zero mean over its given marginal with the other
two slots fixed. This follows by direct centering for
the middle slot and from the separately centered H
for each outer slot. The result holds for every center
and for their equal-weight mean.

Under arbitrary isolated links with at most one
partner per slot, independent blocks, and the specified
q conditional on geometry and placement, any triple
has at least one independent given marginal. Each
expected T is zero. The prediction holds with unequal
placement probabilities and arbitrary two-slot
couplings preserving q. The alternative can preserve
all pair marginals yet give positive T. One explicit
law assigns triple mass `q_r(x)q_s(y)q_t(z)(1+T/16)`.
Because each |H|<=2 and |T|<=8, this is nonnegative,
normalizes and preserves every pair marginal. Its
expected T is E_IID[T²]/16 if T varies on the support.
This provides a known positive control, without any
historical mechanism or fixed size assumed on Voynich.
A robust negative result also excludes isolation.

Count raw chains for the three centers on the same
triples. A raw chain has replacement-only edges from
the center to each other slot. This is support and
a companion observed rate, without independent-pair
interpretation. Three raw replacement-only edges on
one triple are impossible since all three widths cannot
differ by exactly one pairwise. Preserve all three
raw and centered orientation numerators.

## Exact arithmetic, gates and outcomes

Use Q=10^12 and integer H at scale Q^2. The exact
integrated outer kernel and empirical corrected
numerator use Q^5. Sum the three corrected numerators
and divide by 3 Q^5 and the full number of eligible
triples. Within a group pool by triple opportunity,
then weight groups equally. Rescale to events per
million triples. Report the original orientation
numerators, raw chains, marginals and pair and triple
identities with distinct producer and auditor receipts.

Require >=5,000 triples in >=20 physical groups in
each witness and map. For direct support of this
replacement event also require >=50 raw chains in
after outcomes. Use 2,000 fixed-fit group resamples
and all group deletions, seed 2030000+100 per witness
+50 per map. A signed exclusion requires point and
all deletions beyond ±100 per million on the same
side, with the interval wholly on that signed side
of zero. Practical equivalence requires point,
deletions and interval strictly inside ±100. Require
same signed exclusion in both maps for a witness
and both witnesses for a full robust exclusion.
Insufficient support averages no evidence claims
into another panel. Otherwise OPEN. This measure
cannot establish historical partner identities or
semantic content.

## Qualification and resource limits

Accumulate by center slot and partner line in the
producer, using exact same-line subtraction. Compute
the integrated outer correction from sparse common
neighbors and marginal moments. Use directed exact
triple enumeration in the auditor and an independently
expanded sparse increment to integrate the outer
correction. Known-answer checks enumerate all words
in small stocks to verify zero along each axis,
zero under arbitrary isolated pairing and positive
under a normalized three-way law. Exercise source-
bounded full invented paths with all three roles,
raw chains and overlap. Retain all original failures.

Local CPU cap 600 s and 768 MiB per phase, decoded
output 4 MiB, journal 1 MiB. Checkpoint each physical
group. Final verification uses new numeric output
only. No native retry. Retire unopened phases after
a failure and preserve partials.
