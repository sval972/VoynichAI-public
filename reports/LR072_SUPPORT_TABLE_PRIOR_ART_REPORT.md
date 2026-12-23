# LR072: prior art for the constraint-solving tools

## Plain-language explanation

**Question.** Are the table and bit-mask ideas in our new tools already known,
and which parts of published solvers have we actually implemented?

**Approach.** We checked primary literature and preserved both successful
delivery and access failures. A mistaken venue restriction in the first query
was corrected once through a prospective, bounded amendment.

**Finding.** Tabulating allowed assignments, filtering tables with bitsets,
and stronger distinctness propagation are established constraint-programming
ideas. Our contribution here is a checked research implementation and explicit
candidate tests, with no new general-solver novelty claim.

**Limits.** This was a short prior-art check, not an exhaustive survey,
implementation replication or native performance comparison. One paper was
available only through its indexed primary abstract because its PDF returned 403.

**Next.** Qualify the explicit source-route union using existing tools before
adding new propagation. If scaling exposes a concrete bottleneck, evaluate
established methods with new correctness tests and matched controls.

## Retrieved primary evidence

Demeulenaere et al. describe Compact-Table as a table-constraint GAC algorithm
combining bitwise support maintenance, residues and reversible sparse bitsets.
Its method text discusses updates from variable-domain changes and removal of
unsupported values. The verified venue is **CP 2016**, LNCS 9892, pp. 207–223,
rather than the initial IJCAI search assumption. [Primary method text](https://arxiv.org/html/1604.06641v1),
[author metadata](https://arxiv.org/abs/1604.06641),
[publisher proceedings](https://link.springer.com/book/10.1007/978-3-319-44953-1).

Régin's 1994 indexed primary abstract describes matching-based generalized arc
consistency for constraints requiring distinct values. The direct PDF open
returned 403; we do not claim a full-paper review or an implemented matching
propagator. [Primary PDF location](https://aaai.org/Papers/AAAI/1994/AAAI94-055.pdf).

A retrieved primary search representation of Dekker et al. (2017) describes
replacing subproblem solutions with extensional tables through MiniZinc
auto-tabling. It establishes relevant modelling prior art, not a reproduced
experiment or an installed dependency here. No separate full-paper open was
made. [Primary article](https://link.springer.com/article/10.1007/s10601-017-9270-5).

## Comparison to the project implementation

E618 uses Python integer masks for row conflicts after assignments, injective
code ownership, memoized DFS and original unused-code capacity. It does not
maintain full variable-domain consistency, reversible sparse-bitset trails,
residual-domain supports or matching-based distinctness propagation. E617's
rows can leave units unassigned; these partial-binding rows must retain their
wildcard meaning rather than be treated as fully specified tuples.

The implementation comparison comes from local source inspection. The possible
usefulness of stronger propagation is an inference requiring experiments,
not a speed claim from the papers. No current third-party software version,
historical algorithm priority beyond these sources, or generic novelty is claimed.

## Receipts and limits

Three queries and three primary opens, zero images. The initial two queries,
failed PDF open, pre-query amendment, venue-neutral third query, arXiv abstract
and method representation are preserved. The initial incorrect venue is not
silently rewritten. Source caches are exact parsed tool representations with
SHA256, not raw publisher HTTP/PDF bytes. Method excerpts do not guarantee
that every equation or figure was rendered or reviewed.

No native text, protected data, image interpretation, encoder change, solver
installation, Azure, publication or researcher contact. This literature check
does not change the manuscript results or establish a reading or decipherment.

Local sources: [protocol](../experiments/LR072_SUPPORT_TABLE_PRIOR_ART_PROTOCOL.md),
amendment,
source freeze.
