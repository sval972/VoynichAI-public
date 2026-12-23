# E1209 — Do line word inventories explain both repeat deficits?

Cycle 28 block 4. Registered before implementation and new input reads.

E1208 found too few repeats at distances one and two under the same local
spelling model. E1207 did not distinguish an immediate duplicate route from a
two-back route. Test whether supplying the exact line vocabulary accounts for
the missing repetitions, and whether any remaining effect needs word order.
E712/E713 used whole-word shuffles for neighboring glyph association. E1173
tested repeated ordered pairs across lines given local composition. This test
concerns within-line equality and preserves every individual junction's two
endpoint glyphs in its stricter reference. No earlier shuffle grid is reopened.

Use the exact two E1165 TRAIN frames and each phase's respective E1208 numeric
outputs, one pass per named file and phase. Frame hash lookup missed the index.
Manually reconcile E1165, E1182 and E1208 identities and closed uses. Keep the
same grouped units, original physical folds, admission and f2/f7 exclusions.
No protected data, raw source, new fit, new count model, or manuscript images.
Verify all E1208 line identities, event hashes, observed matches and target
opportunities. Both distances target the third through last tail words.

## Fixed references

INVENTORY assigns the same multiset of tail words uniformly to all tail
positions within each line. ENDPOINT assigns words uniformly among positions
with the same ordered pair of first and last grouped glyphs. The latter keeps
the complete inventory and every observed junction's adjacent glyph pair.
For an eligible pair of positions in the same class of size n, the exact
expected equality indicator is `sum_w c_w(c_w−1)/(n(n−1))`. For ENDPOINT,
positions from distinct classes have probability zero. No random permutation
or replacement word is needed. Do not hold the identity of either endpoint
word fixed beyond its observed first and last glyphs.

Add expectations at both lags separately. Record the exact decomposition of
observed minus E1208 expectation into inventory minus E1208, endpoint minus
inventory, and observed minus endpoint. This attribution is conditional and
does not give a generative probability for the supplied inventory or endpoints.

The primary score is the combined lag-one plus lag-two observed-minus-ENDPOINT
count per eligible line, then equal physical groups. A mutable opportunity has
exact equality probability strictly between zero and one. For an order decision
require at least 20 mutable opportunities across at least eight groups per
witness. Otherwise record exact counts and `UNASSESSABLE_ORDER_SUPPORT` without
an order effect decision. `EXCESS_AFTER_ENDPOINTS` requires mean >.01 and
positive lower paired bound in both witnesses. `DEFICIT_AFTER_ENDPOINTS` uses
the opposite criterion. `WITHIN_MARGIN` requires both intervals within
[−.01,.01]. Otherwise unresolved. Preserve per-lag results and all zero cases.
Use 2,000 paired leaf draws with seeds 1209000 plus view index.

Qualify exhaustive small allocations, rational endpoint probabilities,
matched lags, deterministic and mutable cases. Audit by counting eligible
labeled-word pairs independently, then check every line and paired draw.
Forecast under one minute per phase and 8 MiB output, hard caps 600 seconds
and 128 MiB. Preserve partials and close consumed or retired passes without
retries. Neither outcome identifies a historical order, writing process,
language, or physical glyph interpretation.
