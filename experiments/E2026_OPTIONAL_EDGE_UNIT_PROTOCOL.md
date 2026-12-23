# E2026 — An optional recorded unit at one word edge

## Input, admission and held information

Read only E008's strict derived TRAIN conversion
`results/E008/v1/converted_loci.jsonl.gz` at SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
One producer and one auditor for this new question.
Literal history UNKNOWN_IN_INDEX_COVERAGE, reconciled
with E008, E1367/68, E1569/70, E2010 and E2025. Use
their authored scopes, without rereading result bodies.
Exact former phases stay closed.

Use E2025's roster and calibration geometry unchanged.
Use the same far-fold training vocabulary, held page
parity, full opposite-parity familiar words, original
first/interior/last roles and original line positions.
Take the positive packed role law q at denominator
10^12 from E1985 and E2010. Hold per-slot spelling, width
and projection unknown. Each candidate must assign a
normalized probability to every complete vector of
familiar words in parts with at least one cross-line
different-role pair. Preserve the 30,633/220,169 pairs,
99/150 active parts and 3,725/11,085 scored familiar
slots in 30/42 physical groups. Preserve the reversible
E008 typed and canonical unit maps at identical word IDs.

## Mechanisms

IID remains independent draws from the supplied q. Both
new models draw one shared retained piece U per part.
A word has probability one half of using its full spelling
as the piece and one half of using the spelling obtained
by dropping one unit from its proposed edge. A one-unit
word must use its full spelling. ADD_LEADING drops the
first unit, ADD_TRAILING drops the last. The retained
pieces are literal nonempty unit tuples in one common
namespace per model. Dropping a unit may connect a long
word to a shorter actual word. This is the specified
optional one-unit operation. Give both sides the same mass
for taking it. There is no per-word selected operation.

Write pi(k|w) for those two projections. With
d_r(k)=sum_w q_r(w) pi(k|w), M(k)=min_r d_r(k),
b=sum_k M(k) and R(k)=M(k)/b, define

`f_r(w|U) = q_r(w) pi(U|w)/d_r(U)` and
`g_r(w) = sum_k R(k) f_r(w|k)`.

Given U and A, independent slots of role r draw from
`q'_r(w) = q_r(w) + A [f_r(w|U) - g_r(w)]`.
Since g_r(w) <= q_r(w)/b, it is a probability law at
A <= b and averaging U recovers q_r for each A. The two
projections use integer levels at denominator 2*10^12.
Compare the two fixed predictive laws using U~R and a
uniform A independently on [0,c], where c is the smaller
b across both mechanisms within part and unit map.
An absent common mass reduces to independent words.

The joint expectation of two-word event indicator sums
the independent product plus its centered correction.
At words w,v, the correction to the ratio of joint to
independent probabilities is E[A²] times

`sum_k R(k) pi(k|w) pi(k|v)/(d_r(k) d_s(k))
  - (g_r(w)/q_r(w)) (g_s(v)/q_s(v))`.

For each part use its original role-cell weights. On
each event also compute the best possible rate under
any independent distribution of A on [0,b] for its
own law, potentially different for each observed part.
Its second moment ranges from zero to b². Maximize
the summed event rate within each part at one of these
two endpoints, then pool parts by physical group. This
liberal event-by-event upper envelope tests necessary
capacity. It supplies no coherent fitted vector law or
simultaneous sufficiency across events. Keep the frozen
uniform predictive law separate.

## Observable and decisions

Keep exact, substitution and total indel rates over
the original cross-line different-role pairs. Split one-
indel edges into FIRST_ONLY, LAST_ONLY, BOTH and NEITHER
according to which named endpoint deletion of the longer
form exactly yields the shorter one. Keep both eligible
operations when they give the same spelling. All four
classes are disjoint and sum to the original indel count.
Each map uses its own units and the same original words.
A length-different indel pair can share a retained piece
only if the shorter word equals the result of deleting
the model's named edge from the longer word. Positive
covariance is impossible on the other edge-only class
and on NEITHER for that model. Verify that rule at
every role cell. It is possible to have positive covariance
on permitted edges, as verified on owned examples.

Use E2025's physical-group weighting, 2,000 fixed-fit
whole-group resamples and all deletions. Give scores in
bits per familiar slot and rate residuals in counts per
thousand original eligible pairs. Compare ADD_LEADING
minus ADD_TRAILING and each over IID with margin ±.01
bits. For the three primary rates and all placement class
residuals use ±1 per thousand pairs. Signed departures
require mean and all deletions outside margin and the
full interval on the same side of zero. Equivalence needs
all values strictly within margin. Otherwise OPEN.
Use seeds 2026000 + 100 per witness + 50 per unit map
+ fixed result index. The full-vector score difference
requires at least 50 differing parts in 15 groups with
absolute difference >1e-9 bits. Overall support is at
least 5,000 pairs in 25 physical groups. Location-specific
verdicts require at least 50 observed events in 15 groups;
otherwise report counts only. Give the same gate to the
two named inaccessible unions, LAST_ONLY plus NEITHER
for ADD_LEADING and FIRST_ONLY plus NEITHER for ADD_TRAILING.
For those unions compare the observed rate to IID, the
best possible rate under each excluded location. Also
give the whole-indel upper-envelope deficit.

A calibrated predictive winner needs the proper score
direction over the other mechanism and IID, and equivalence
for its three primary rate residuals. Concordance across
both unit maps of both witnesses is required for an
overall winner. Placement and activity envelope deficits
are separate conditional tests and cannot rescue a score.
Retain per-panel results if the overall decision stays
OPEN or coverage fails. Marginal or score success concerns
spelling probabilities with line geometry and donors given.
It supplies no language interpretation.

## Qualification, verification and resources

Integrate the positive conditional product using the exact
degree in mathematical real arithmetic. Use E2025's
NumPy 2.3.2 Gauss–Legendre rule with ceil((n+1)/2) points,
and two more with an independently implemented positive
complement and regrouped latent factors in the auditor.
The capacity control uses two role cells of 100 pairs each,
IID indel rate .04 in each, and signed maximal rate changes
+.02 and −.03. The same part may never exceed 8 expected
events. On separate parts the ceiling is 10, using separate
strength choices. The two original fixed-law means agree.
Check exhaustive vector normalization and anchor mass with
exact small cases, known opposite score directions and
positive permitted indel lift. Independently tally paired
observations and integrate the event law. Exercise both
full invented source-bounded paths before registration.
Audit floats within 1e-10 and require exact codes, opportunity
counts and verdicts. In addition to part results, preserve
each phase's numeric group summary, journal and source digest.
Use local CPU, estimate four to ten minutes per phase,
hard 900 s and 768 MiB, 4 MiB decoded results and up to
1 MiB per progress journal. Checkpoint each complete physical
group. No native retry, preserve original partials and retire
unused passes. Final verification uses new results only.
