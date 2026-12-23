_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1123 — Matched cut probabilities leave only a small coupling advantage

30 October 2026. CRITERION_NOT_MET; independent projection audit PASS. No new fit,
raw source, image or protected evidence. E1122's original positive result stands.

## Plain-language explanation

**Question.** Did the successful state model help because it linked cuts together,
or mainly because it assigned better probabilities to individual cut positions?

**Approach.** Keep every individual cut forecast from E1122, but place the cuts
independently. This preserves individual-cut accuracy and the expected word count.
Compare complete spacing probabilities, then separate the score for the number
of words from the score for their placement once that number is known.

**Finding.** The coupled model adds a small positive placement advantage, but
neither transcription reaches the registered .005-bit-per-gap margin. Its total
advantage is about .0036/.0037 bits per gap; ZL's total resampling range crosses
zero. The word-count-probability component is slightly negative in both views.
The registered stronger coupling claim therefore fails.

**Why it matters.** The earlier STATE-versus-GAP4 win cannot be treated as strong
evidence that cut coupling itself is required. An independent law using the
same marginal forecasts is a close competitor. The earlier models differed in
how they estimated those forecasts as well as in their dependence assumptions.

**Limitations.** This does not prove independence, zero placement information,
or absence of meaningful language. Positive placement ranges remain visible;
their point effects are below the frozen practical margin. The independent law
inherits forecasts based on the whole supplied glyph line, so it is stronger
than the earlier locally fitted GAP4. These are reused TRAIN and related witnesses.

**Next step.** Compare the existing stopped-word line process with a generic
continuous character/space process under complete line probabilities. This can
test production beyond supplied glyphs, with conditional spacing diagnostics
retained. Use one fixed comparator, not a context or prior search.

## Frozen comparison and accounting

[Decision packet](../experiments/20261030_CYCLE5_CANDIDATE_DECISION.md),
[protocol](../experiments/E1123_MATCHED_MARGINAL_PROJECTION_PROTOCOL.md),
[registration](../data/metadata/E1123_preregistration.json),
code freeze.

COUPLED is immutable E1122STATE_FREE. PRODUCT uses the exact same predicted cut
marginals independently. It receives no observed count in forming forecasts.
All binary masks and all count-polynomial coefficients are predicted before
actual cuts/count are read for scoring. Stable log posterior normalization
evaluates this projection; no old E1122 output is changed or repaired.

The two laws have identical marginal Brier predictions and expected counts
in definition. Both identities were verified numerically. Count distributions
can nevertheless differ: equal means do not imply equal probabilities for the
particular count observed. Conditioning PRODUCT on a count also induces a
constraint; it is not an assertion of independence after conditioning.

STATE's complete-mask probability is reused from E1122; its placement-given-count
probability is reused from the independently checked E1121 law. Their ratio gives
STATE's count probability, independently verified with the old count-augmented
graph control. PRODUCT's full count polynomial supplies its corresponding value.
For every line, total gain equals placement gain plus count-probability gain.

## All registered effects

Positive values favor COUPLED. Bits per available gap are aggregated within
physical group and then equally over groups. Ranges use 2,000 paired fixed-score
whole-group draws per view, with no refit or population-confidence claim.

| View | Total gain [range] | Placement given count [range] | Count-probability gain [range] |
| --- | ---: | ---: | ---: |
| ZL EVA | .003618 [-.001636,.010650] | .004798 [.000274,.011359] | -.001180 [-.002934,.000202] |
| IT EVA | .003671 [.001021,.006851] | .004346 [.001778,.007542] | -.000675 [-.001668,.000214] |

Both total and placement endpoints require point gain>.005 and lower range>0
in both witnesses. Neither point criterion passes. ZL total additionally fails
the lower-range criterion. Do not round .004798 up to the threshold or replace
the registered margin with a zero-effect test. The count component cannot rescue
the failed conjunction.

Pooled total/placement/count gains are .002532/.002756/-.000224 ZL and
.003334/.003522/-.000188 IT. Negative-group counts are10/11/20 of43 ZL and
13/14/23 of45 IT respectively. All original lines, groups and contributions remain.
There is no outcome-selected subset, new smoothing or model fit.

The count component's negative point estimates have ranges crossing zero. The
positive placement ranges do not establish the stronger predeclared magnitude.
The result therefore narrows interpretation without claiming that all dependence
is useless or that the independent projection describes the historical writer.

## Verification and preservation

Six scientific tests qualify exact exhaustive tiny masks/marginals/count masses,
conditional normalization and conserved decomposition; independent-teacher
identity; coupled and reverse expected-score signs for total and placement;
target-noninput/rare-log stability; identity refusals; and paired group/fold
accounting. Existing source and count-control instruments are reused by hash.

Independent native audit uses a normalized filter/smoother and balanced polynomial
convolution, not producer projection/count/score functions. It checks2,257 original
derived identities,99,948 cut posteriors,102,205 count coefficients,2,257 same-k
baseline controls and4,000 paired draws. Baselines remain byte-identical.

Maximum differences:1.817e-13 in marginals,1.137e-12 in log probabilities,
2.416e-13 in gain bits,3.962e-13 in Brier identity and1.745e-12 in expected-count
identity, all below frozen limits. Maximum production line accounting residual
is3.581e-15bits. No clamp, post-native tolerance change, partial backfill or old
producer replay. Program agreement verifies this calculation, not physical truth.

The same682ZL/1575IT TRAIN lines and43/45 physical groups remain, with28,991/70,957
gap opportunities. Supplied glyphs, eligibility selection and witness correlation
still limit inference. Original source verification is reused; no new raw body.

Computation/checkpoint receipt110.97seconds, exit with hashing126.98; audit27.11.
alphabet change, contact, cloud, push, publication, reset or scheduled resumption.
Exact projection diagnostic closes. No certified intermediate breakthrough,
language, word meaning or decoded passage follows.
