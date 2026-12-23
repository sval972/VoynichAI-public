# E1434 — Can two component contexts predict a wrapped gallows context?

Cycle 72 block 4. Select a component prediction and park retuning
flank weights. E1431–E1433 predict gallows identity given neighbors.
E1434 supplies the identity and predicts the observed neighbor.
E1405 held literal inventories fixed to predict grouping frequency.
E1192 predicts the next unit from its sequential address across the
text. Neither supplies independent component distributions for a
wrapped unit. No physical boundaries are asserted.

Use the frozen E1165 TRAIN frames, parser and line exclusions from
E1431. Within each word, consider actual neighbors only. Replace
gallows in neighbor position with G, retain all other parser units.
Define the background as the neighbor distribution of all units,
by line word role and side, with symmetric half-count smoothing over
the fixed collapsed parser alphabet. The left and right opportunities
are separate. Line word role remains first, inner, or last as in E1431.

For each held fold, gallows identity, line word role and side, match
the number of eligible off-fold side observations from plain gallows
of that identity, plain bench ch, and wrapped gallows of that identity
to the smallest pool. Use fixed SHA256 ranks by witness, source index,
word index, unit index and side. Keep the minimum-count sample for
each type. Estimate the three neighbor distributions by adding eight
background pseudo-observations to each. Estimate the component
forecast as normalized P(bench) times P(plain gallows) divided by
P(background), coordinate by coordinate. It predicts a shared
context law. The matching wrapped forecast predicts that wrapped
forms have their own law. Bench-only, gallows-only, and background
controls can distinguish the addition of both components from
copying one or relying on common neighbors.

Score all wrapped side opportunities, even where no donor exists.
Require at least 100 opportunities and 15 groups on each side in each
witness with at least 8 matched donor observations per type. A gate
failure is UNASSESSABLE_SUPPORT. Estimate group-weighted bits per
side opportunity and paired group resampling intervals with 2,000
draws, seeds 1434000 and 1434001, E1416 near-zero rule. Report each
side's descriptive mean as well. For COMPOSITION_ADVANTAGE require
the composition model to beat all four comparators by .01 bits with
positive lower endpoints in both witnesses. For WRAPPED_ADVANTAGE
require the wrapped model to beat composition and background by that
same rule. Otherwise UNRESOLVED. A positive outcome tests this one
probability rule and motivates a distinct prospective check. An
unresolved outcome closes the exact model rather than adding weights.
Neighbor distributions can reflect spelling and word roles as well
as composition. The two witnesses share one underlying manuscript.

Two exact E1165 derived TRAIN passes per phase. Read existing source
history and E1404/E1431 closure records. No images, page reading,
external sources, other corpora, protected rows or old verifier.
Budget 90 seconds per phase and 4 MiB per input/output archive.
Audit with the alternate parser, selection and rational probability
path. Test normalization, empty donor fallback, identity and side
separation, and selection exclusion on owned examples. Retain all
line identities, excluded word indices, model support and per-side
scores. Preserve original failures and retire unused passes.
