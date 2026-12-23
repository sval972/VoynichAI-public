# E1040 — Conditional component model argument

**Question.** What does an intersection graph tell us about the components of
the specified finite group model, and which transformations preserve that result?

**Approach.** Treat consecutive points as closed straight segments, including
zero-length ones, and a singleton group as a point. Do not close an open path.
Each group set is a nonempty compact connected set. The model is a mathematical
construction between samples, not an observation of physical ink or contact.

**Findings — analytic argument.** Along a graph path, successive group sets
intersect, so their union is connected. Every graph component therefore gives a
connected union. Different graph components have disjoint group unions. Those
unions are finite unions of compact sets, hence compact; disjoint such compact
unions in the plane are separated by positive distance. They cannot belong to
one connected component. Thus the union components are exactly graph components.

An invertible affine map sends each closed segment to the segment between mapped
endpoints and preserves all set intersections in both directions. It consequently
preserves the full group-intersection graph and its components. This includes
translations, reflections, nonsingular scaling and shears. It is not a claim
about singular projections, rasterization, tolerance, thick ink or measurement.

**Limitations.** This proves a conditional model property, not physical stroke
or pen-contact identity, source calibration, sampling adequacy, script or meaning.
Straight interpolation can create an intersection away from every stored point.
Two crossing sampled paths need not establish simultaneous or actual pen contact.
No actual dataset or native source is read for this argument.

**Next step.** Qualify independent exact orientation/parametric predicates and
union-find/traversal graph partitions on owned exhaustive/degenerate controls.
Keep finite corroboration separate from this argument. A singular-map control
must demonstrate the premise boundary. Any actual source-model evaluation still
requires its completed frozen release; no language/key/decipherment follows.
