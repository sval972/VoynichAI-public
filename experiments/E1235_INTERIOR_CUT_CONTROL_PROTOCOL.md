# E1235 proposal — Change the fitting cuts while preserving the glyphs and edges

Cycle 33 block 3. See the
[decision packet](20261104_CYCLE33_INTERIOR_CUT_DECISION.md).
The proposal and invented checks open no study payload.

Keep the grouped glyph sequence and physical identity of every
E1234 line. Freeze salt `E1235-interior-length-order-v1`.
Sort the interior word-length indices by SHA-256 of their
compact JSON identity [salt, witness, group, source index,
interior index], breaking ties by the original index. Keep the
opening and terminal word lengths and every interior length.
Apply the new lengths to the unchanged string. Reflect the same
cuts for the mirrored fit. Retain every unaltered line, including
single interior words and tied lengths. Before scoring, require
at least 100 changed lines and 15 affected groups in each view
and 60 changed training lines in each fitting fold. Otherwise
UNASSESSABLE_CUT_SUPPORT with no predictive scores.

Fit the pooled local law in each direction on the permuted
annotations of the other physical folds. Use the same priors,
half-counts, cap, opening mixture and shared leaf count law.
Every evaluated line supplies just the E1234 endpoint pairs and
length. Compute its full unspaced likelihood and the probability
of its endpoint event, with all cuts and counts hidden in both
calculations. The primary comparison uses the original E1234
word-model conditional score and the new control conditional
score on the same lines and folds.

Primary: original-annotation reverse-minus-forward gain minus
the permuted-annotation reverse-minus-forward gain, in bits per
original grouped glyph, equal physical-group means. Use 2,000
paired draws, seeds 1235000 and 1235001. Both means above .005
and both positive lower bounds give CUT_PLACEMENT_CONTRIBUTES.
Both below −.005 and both negative upper bounds give
CONTROL_STRENGTHENS_ASYMMETRY. Both ranges within ±.003 give
DIRECTIONAL_GAIN_EQUIVALENT. Otherwise UNRESOLVED. Report each
direction's original-minus-control prediction gain and the
permuted fit's directional contrast. This evaluates one frozen
intervention and cannot identify the historical segmentation
or reading direction.

Qualify the length inventory, invariant edge words and counts,
reflected placement, support gate, fold membership and full
likelihood normalization on invented examples. Use exact
E1165 derived TRAIN frames and the phase-matched E1205 and E1234
archives, one pass each per view and phase. No raw, image,
protected or external source and no reopening of earlier scopes.
Both frame-history checks missed the bounded index. Manually
reconciled E1182, E1205, E1230 and E1234 establish the same TRAIN
frame identities and prior adaptive exposure. The maximum
line length is 512 grouped glyphs as in E1234. Forecast under
six minutes and 32 MiB per phase, with caps of 900 seconds and
128 MiB. Start the audit only after the producer completes.
Preserve original partials and close unused passes on failure.
