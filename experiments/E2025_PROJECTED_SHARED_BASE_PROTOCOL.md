# E2025 — Common retained spelling with free leading or trailing units

## Inputs and held target

Read only the strict derived E008 TRAIN archive
`results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
One producer and one auditor for this new question. The
literal history result is UNKNOWN_IN_INDEX_COVERAGE.
Reconcile E008 original units, E1367/68, E1569/70,
E2010 and E2019. Exact prior phases remain closed.

Keep E2010's original same-page parity parts, line and word
slots, full opposite-parity familiar donor set, fixed first,
interior and last roles, and other physical-group-fold typed
vocabulary. Require stable bijections for stored canonical units.
Give each law exactly the E2010 unknown-width q distribution
packed at 10^12 by E1985. Require all held familiar words to
have strictly positive probability in every relevant role.
Each model predicts the complete ordered vector of familiar
words in an eligible part once. Eligible parts are those with
at least one cross-line, different-role pair. Keep the original
30,633/220,169 pairs in 30/42 contributing physical groups for
the calibration. Hold eligibility and full-word marginals
fixed across models and unit maps. Supply the roster of
familiar slots, their roles, and the same donor spellings to
all models. Target spelling, active units, and width are held
out. Conditioning is on the same observed geometry and
familiarity across all models.

## Three complete conditional laws

IID draws full words independently from their packed q_r.
Both other laws share one latent retained-base choice within a
part. For words with three or more active units, RETAIN_SUFFIX
drops the first two units and RETAIN_PREFIX drops the last two.
For shorter words both use a separate identity containing the
full short word. The ordinary and short classes never merge.
Original typed whole-word identities and probabilities are
unchanged when the projection or edit relation uses the
stored canonical units.

For a model, let q_r(k) be the mass of retained base k in
role r. Write m(k)=min_r q_r(k), b=sum_k m(k), and R(k)=m(k)/b.
Set c to the lesser of the two rival b values in the same
part and unit map. Draw one A uniform on [0,c] and one U with
mass R, independent, within each part. Slot words are
independent given A,U, from the positive law

`q'_r(w) = q_r(w) [1 + A (I(K(w)=U)-R(K(w)))/q_r(K(w))]`.

At the endpoint it can have zeros. When c is zero both models
reduce to IID. The sum over w is one. The bound A<=b leaves
the unfavored part nonnegative and averaging U recovers q_r
for every A. The mean square of A is c²/3. The integrated
two-word joint mass is the product of their q values times

`1 + c² [I(k=l) R(k) - R(k)R(l)] / [3 q_r(k) q_s(l)]`.

Each model uses the full support of its own base map. Both
retain the same number of units at each original word,
use the same common activity range inside each unit map,
and predict complete spellings at the same supplied geometry.
One uniform strength prior and one shared anchor are fixed
conditional models. No selection of strength from target
words, page-specific retuning, meaning assumptions or
model mixing. The fixed marginals do not guarantee that
the common anchor laws match any cross-line pair event.

## Comparison

Sum joint log gains over IID by part, pool by held familiar
slot within each group and weight physical groups equally.
Score the vector only once per part per model, separately
under TYPED and CANONICAL. Do not combine opposite-parity
scores into a claim of unconditional page likelihood. The
paired primary score is RETAIN_SUFFIX minus RETAIN_PREFIX.
Also retain each rival's actual gain over IID. Use base-2
logs. Main practical margin .01 bits per familiar slot.

Calibrate exact, disjoint one-substitution and one-indel
cross-line different-role rates using precisely the E2010
pair opportunities and canonical or typed relation. Each
residual is observed minus integrated expected events per
thousand, pool opportunities within physical group and then
give groups equal weight. Margin ±1 per thousand. Preserve
each role cell, fixed-point independent expectations, observed
counts, projected capacities, part counts and mapping and
slot identity hashes. Keep both graph interpretations.

Require 5,000 pairs in 25 physical groups per witness,
50 parts in 15 groups where the rivals disagree on whether
some pair of roles' candidate spellings can share one base.
For that breadth test, a partition difference on the observed
role laws' positive support gives nonidentical forecasts
when c>0. Short singleton classes cannot create this difference.
Also require at least 50 parts in 15 groups with a nonzero
absolute observed vector score difference greater than 1e-9 bits.
The first is a model support gate; the second discloses
practical equality of evidence paths if missed. The established
geometry gate remains even for the IID diagnostics.

Use 2,000 physical-group resamples and all deletions for
every endpoint at fixed held fits, seeds 2025000 + 100 per
witness + 50 per unit map + endpoint index. A directional
gain or mismatch requires the point and all deletions beyond
the margin and the full interval on the same side of zero.
Equivalence needs point, all deletions and interval strictly
inside the stated margin. Otherwise OPEN. A panel's
calibrated winner needs directional superiority over the
other sharing law and IID, and equivalence for all three rate
residuals. A positive or negative mismatch in any event
means that model fails rate calibration in the panel.
Other nonpasses remain uncertain. All four direction-and-
calibration decisions must agree for an overall winner.
Report relative directions separately when either law misses
or remains uncertain. Insufficient frozen breadth has outcome
UNASSESSABLE. The conditional intervals omit selection and
refit uncertainty in reused TRAIN with related transcriptions.

## Numerical verification and closure

For n held slots the product of the n nonnegative linear
factors is a polynomial in A of degree at most n. Freeze
Gauss–Legendre quadrature of order ceil((n+1)/2), exact in
real arithmetic, from existing NumPy 2.3.2. Evaluate through
positive log-sums. Sum over the latent bases observed in a
target plus the probability of an unobserved base. The auditor
uses a separately written positive complement calculation
and two additional nodes, checks cross-line counts from
explicit line pairs and evaluates expected events from
directed neighbor lists rather than undirected edges.
Verify small exact rational polynomial integrations, exhaustive
full-vector normalization, centered role marginals, known
opposing edge directions, the independent limit and both
complete invented result paths. For the decision controls use 30 invented groups with two
parts each, 100 pair and 40 word slots per part, and counts
2, 3 and 4 across the three events. Plant gains of 1.5 and
0 bits per part in both orientations. Give the chosen law
exactly matching rates and all miss cases .05 for each rate.
Check that the accurate law wins, the same large score fails
when its rates miss, and the gains .015 and .012 give no
winner with practical equivalence.
Compare floats at absolute
1e-10 and require identical discrete decisions. Independent
expectation products and opportunity anchors reconcile exactly.

Use the existing local CPU runtime and freeze file identities.
Hard cap 600 seconds and 768 MiB per phase. Result and
checkpoint caps 4 MiB decoded and 1 MiB respectively.
Progress after each complete group. Retain all original
partials and retire unused passes on failure. No native retry,
old result payloads, raw source, images, external or protected
access. Verify final receipts and new numeric output only.
