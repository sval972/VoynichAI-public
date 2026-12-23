# E1045 — Conditional group-invariant feature and its limits

**Question.** Does the fixed feature depend on recorded grouping, order or
retracing when the modeled union remains the same?

**Approach.** Normalize the union by the centered shared maximum extent and mark
each closed grid cell intersecting it. Keep zero-extent inputs unsupported.

**Finding — analytic argument.** Equal nonempty finite polyline unions have equal
coordinate extrema: every segment coordinate extrema occur at endpoints, and
the union's extrema are the extrema of all original points, including singleton
groups. Therefore both unions have the same extent and normalization. When the
extent is positive, the same normalized set meets exactly the same closed cells.
Repartitioning/reversing/retracing preserves the feature whenever it preserves
that set. A zero-extent union is unsupported for both. Boundary touches count
under the declared closed-cell definition, including simultaneous adjacent cells.
This is not continuity or robustness under perturbed samples or raster thresholds.

**Limitations.** The feature deliberately discards history and geometric detail.
Distinct unions can share a coarse bit plane. Its nearest-template classifier
may fail or abstain; invariance is not predictive sufficiency. The fixed square
grid and straight interpolation are models, not measured pigment, physical pen
width, authentic grouping, a script or a cipher key. Provided character/writer
labels are not independently authenticated physical truth. No native corpus or
holdout is read for this argument.

**Next step.** Qualify integer versus rational occupancy and independent exact
nearest/tie computations, then freeze the all-query development control before
execution. Finite checks corroborate code; they do not replace this argument.
Any failure remains a failure of this fixed instrument, not a tuning invitation
or a conclusion about manuscript readability. No decipherment is established.
