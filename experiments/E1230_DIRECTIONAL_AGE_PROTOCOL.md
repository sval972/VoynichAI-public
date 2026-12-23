# E1230 proposal — Does the fully unspaced age gain depend on direction?

Cycle 32 block 4. See the
[decision packet](20261104_CYCLE32_DIRECTIONAL_AGE_DECISION.md).
This proposal and its invented checks open no research payload.
Freeze the implementation, exact passes and resource limits before
execution.

In both views retain the E1228 admitted lines, grouped alphabet,
off-group folds, age cap, stopped-word law, shared count prior,
and the common pooled opening mixture in each direction. The
reverse fit mirrors whole lines in grouped units, preserving units
such as sh and cth. In training, each direction uses its own
directional word breaks to define the age of each emitted unit.
The reversed opening is the last recorded forward word, so reversing
changes which edge word lies outside tail training. This comparison
tests the whole mirrored procedure rather than isolating edge
direction while holding every training event fixed.

Fit POOLED_FULL and AGE_SEP in reverse using the exact E1192,
E1193 and E1198 fitting recipes on the new directional event order.
The corresponding sealed forward E1228 scores remain frozen.
In both directions the query models observe all glyphs, with no
first word, no counts and no spaces. The recorded forward and
reverse cuts enter audit identities and diagnostics only. Reverse
count priors are identical because the number of words per fitting
line is unchanged. Integrate all possible openings, subsequent
cuts and counts using the original leaf law. Verify the unrestricted
forward gain against the sealed archive and preserve all original
exclusions. Exclude no query lines on the basis of either score.

The primary contrast is forward age gain minus reverse age gain
in bits per whole-line grouped unit, computed within each physical
group. Use 2,000 paired group resamples, seeds 1230000 and 1230001.
Require means above .005 and both lower bounds above zero for
FORWARD_AGE_GAIN. Require means below −.005 and both upper bounds
below zero for REVERSE_AGE_GAIN. Require both ranges inside
[-.003, .003] for AGE_GAIN_EQUIVALENT. Otherwise UNRESOLVED.
Report raw directional differences and the two separate age gains
as diagnostics. An asymmetry constrains these directional local
models. The score does not establish historical reading direction,
a physical sign inventory, or meaning.

Qualify grouped-unit reversal and involution, equality of count
and role identities, absence of off-fold events in the fit,
equivalent fitting recipes, preserved structural-zero rows, and
the original unspaced likelihood checks. Use different reverse
event constructions and different prefix/suffix line solvers in
the two passes. No protected or raw input, no image reading,
no external source, and no reopening of earlier study scopes.

Use one pass per view and phase on the exact E1165 TRAIN frames and
on the phase-matched E1205 count and E1228 likelihood archives.
The two frame-hash lookups returned UNKNOWN_IN_INDEX_COVERAGE.
The exact frame identities and prior exposures are reconciled in
E1182, E1205, E1228 and E1229. Reuse of these TRAIN frames gives
adaptive evidence. Earlier passes remain closed. Forecast under
180 seconds and 32 MiB per phase, with caps of 600 seconds and
128 MiB. Preserve original partials and retire unused passes on a
failure without a retry.
