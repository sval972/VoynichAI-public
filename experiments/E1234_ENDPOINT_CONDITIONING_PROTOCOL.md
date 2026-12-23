# E1234 proposal — Predict the interior at matched observed endpoints

Cycle 33 block 2. See the
[decision packet](20261104_CYCLE33_ENDPOINT_CONDITIONING_DECISION.md).
Freeze code, exact input identities and resource limits before access.

In both directions supply the exact length and first and last two
grouped glyphs of each line. Keep E1231's word models, shared count
prior, mirrored fits and the whole original cohort. The endpoint
event is the same under reflection. Compute its joint probability
per physical group by summing over every hidden word count, break
and unconstrained glyph. Subtract that normalizer from the
corresponding E1231 joint score. Confirm that the joint sequence
score is bounded by the endpoint probability, which is bounded by
the length probability. Preserve word-count dependence between
lines, including when the endpoint pairs identify every glyph.

Also compute the corresponding conditional E1232 word-free scores.
Given the first two glyphs, the last two have a probability from
the finite pair-state chain. Include the first-pair probability and
subtract the resulting endpoint log mass from each archived score.
Verify this calculation in opposite propagation orders. For lines
of three or four glyphs the endpoint pairs determine the entire
line, so the word-free conditional log probability is zero. For the
word model those lines still affect the shared count integral.

Primary: reverse minus forward conditional word-model score in
bits per original grouped glyph, equal physical-group means.
Use 2,000 paired draws, seeds 1234000 and 1234001. Both means above
.005 with positive lower bounds give REVERSE_INTERIOR_GAIN. Both
below −.005 with negative upper bounds give FORWARD_INTERIOR_GAIN.
Both ranges within ±.003 give ENDPOINT_CONDITIONAL_EQUIVALENCE.
Otherwise UNRESOLVED. Report the word-free reverse gain, excess
word-model gain, and the contributions of the endpoint event in
each procedure as diagnostics. A retained gain concerns what the
fitted procedures predict about the unseen glyphs. It does not
determine textual direction or isolate one difference in their fits.

Use exact E1165 derived TRAIN frames and phase-matched E1193,
E1205, E1231 and E1232 numeric archives. Use one pass per input,
view and phase. Reproduce exact folds, prior rates, counts, units,
group identities and exclusions. Independently compose constrained
word kernels in forward and backward order. Check exhaustive small
strings, a word spanning both edges, and overlapping endpoint
pairs. No raw, image, protected or external input, and no reopening
of previous scopes. Preserve original partials and retire unused
passes on failure without a retry.

Both frame hash checks returned UNKNOWN_IN_INDEX_COVERAGE. Prior
TRAIN identities and exposures are manually reconciled from E1182,
E1228, E1231, E1232 and E1233. A source-free 60-line benchmark at
31–60 glyphs and full alphabet ran in .98 s for the forward
construction and 2.19 s for the backward construction. The study
requires finite positive mass for every compatible count, and
accepts at most 512 grouped glyphs per line. Forecast under six
minutes and 32 MiB output per phase, with caps of 900 seconds and
128 MiB. The independent pass starts only after producer completion.
