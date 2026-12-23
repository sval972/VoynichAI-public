# E1232 proposal — Test the reversed word model against a word-free control

Cycle 32 block 6. See
[the decision packet](20261104_CYCLE32_WORD_FREE_DIRECTION_DECISION.md).
Freeze code, qualification and exact pass identities before using
study data.

Retain every E1231 line, grouped unit, group and fold. For the
control, erase all breaks before fitting or scoring and use the
23 grouped units. Fit an order-two next-glyph table with one
start symbol, used twice before the first glyph. The same
half-count smoothing across 23 candidate glyphs applies to
every reachable row. There is no terminal transition or end
prediction. With each length supplied, each row sums to one
and so does the resulting probability distribution over all
strings of that length. Apply the identical recipe to the reversed
sequences, holding all physical folds fixed. The retained
word-model scores are the E1231 conditional likelihoods using the
same observed length vector per leaf and the same grouped strings.

Primary: the word model's reverse-minus-forward gain less the
continuous model's reverse-minus-forward gain, in bits per
grouped unit. Average physical groups equally. Take 2,000 paired
draws with seeds 1232000 and 1232001. Both means above .005 with
positive lower bounds give WORD_MODEL_ASYMMETRY. Both means below
−.005 with negative upper bounds give CONTINUOUS_ASYMMETRY.
Both ranges within ±.003 give DIRECTIONAL_EQUIVALENCE. Otherwise
UNRESOLVED. Report the separate directional gains and the
word-versus-continuous score in each direction as diagnostics.
The two fitted procedures differ in parameterization and treatment
of line edges, so the result does not isolate one causal difference.

Check exact forward and mirrored input, normalization including
start and previously unseen rows, absence of off-fold fitting,
and the archived word-model totals and group identities. Audit
with a separate count construction and scoring loop. Use one
pass per phase and view on exact E1165 TRAIN frames and phase-
matched E1231 outputs. Preserve all exclusions. No raw, image,
protected, external or reopened scope. Preserve original partials
and retire unused passes without a retry on failure.

Both exact frame hash queries returned UNKNOWN_IN_INDEX_COVERAGE.
Manually reconciled E1182, E1228, E1230 and E1231 identify the same
frames and past adaptive TRAIN exposure. The new passes are
limited to the stated comparison. Forecast under 40 seconds and
16 MiB output per phase, caps 300 seconds and 64 MiB.
