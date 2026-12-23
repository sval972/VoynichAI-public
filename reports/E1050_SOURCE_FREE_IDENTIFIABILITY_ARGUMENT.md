# E1050 — What the incidence graph can establish

## Plain-language explanation

**Question.** When can separate label and position effects give indistinguishable
additive predictions on all observed records?

**Approach.** Join each observed label to its serialized rank. An unchanged
prediction requires the change in the label parameter to cancel the change in
the rank parameter on every edge.

**Finding.** Along any path, all label changes must equal the same constant and
all rank changes its opposite. Each connected component has its own freely
chosen constant. Conversely those changes cancel on every edge. Therefore the
number of independent freedoms equals the number of connected components.
Removing one global offset leaves components-minus-one additional freedoms.
This applies to the declared finite additive design, including its fixed roles.

**Limitations.** This is not a causal model of handwriting. Serialized position
is not authenticated acquisition time. A connected design would remove these
particular algebraic aliases without establishing physical causation, randomization,
glyph identity or manuscript meaning. A perfect label/rank mapping would show
complete aliasing only for these two descriptive factors. Shape features and
all non-additive models are not rejected. Same-source code agreement is not
independent empirical evidence.

**Next step.** Test implementations on finite graphs and exact matrix rank,
then apply the frozen metadata-only calculation. Preserve all graph memberships
and the source ordering. Do not reorder actual records to manufacture or remove
an alias, infer fatigue or open a holdout. No language/key/decipherment follows.
