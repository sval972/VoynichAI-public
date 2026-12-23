# E1233 proposal — Separate edge terms in the continuous directional score

Cycle 33 block 1. See
[the decision packet](20261104_CYCLE33_DIRECTIONAL_EDGE_DECISION.md).
Freeze implementation, checks, histories and exact input passes
before reading any study body.

Recreate both E1232 fits with the same off-group folds, grouped
glyphs, half-count and start conventions. In forward orientation
let A and C denote training counts of a pair as the leading and
trailing two glyphs of an interior triple. Verify A minus C equals
the first-pair count minus the last-pair count. Check mirrored
triple counts exactly. The smoothing offset on each denominator
is half the alphabet size. For a query line the reverse-minus-
forward triple score is the sum of log smoothed A on each leading
pair minus log smoothed C on the trailing pair. Rearrange this
sum into the two outer pair terms and the internal pair log
ratios. Add the reverse-minus-forward first two glyph transition
scores to the outer pair terms. The primary internal contribution
does not include the directly scored endpoint glyphs.

Verify the sum for every E1232 line and group. Primary is the
internal component in bits per grouped unit, equal physical-group
means and 2,000 paired resamples using seeds 1233000 and 1233001.
Both means above .005 and both lower limits above zero give
POSITIVE_INTERNAL_COMPONENT. Both below −.005 with negative
upper limits give NEGATIVE_INTERNAL_COMPONENT. Both intervals
inside ±.003 give ENDPOINT_ACCOUNTING. Otherwise UNRESOLVED.
Report direct and total components and all intervals. The
decomposition attributes the score for this specific law.
Even an internal component is driven by edge exposure of the
training counts. It does not establish the manuscript's reading
direction or a historical word mechanism.

Qualify the identity on short invented lines, including balanced
edge counts and deliberate endpoint imbalance. Use a direct
triple-count and a pair-marginal construction to verify the
decomposition. One pass per witness and phase on exact E1165
derived TRAIN frames and phase-matched E1232 numeric outputs.
Keep exclusions, physical identities, prior exposure and
original partials. No raw, image, protected or external source
and no reopen of an earlier scope. Retire any unused passes on
failure without a retry.

Both exact frame queries returned UNKNOWN_IN_INDEX_COVERAGE.
Manually reconciled E1182, E1228, E1230 and E1232 establish the
TRAIN frame identities and adaptive exposure. Forecast under 40
seconds and 16 MiB per phase, caps 300 seconds and 64 MiB.
