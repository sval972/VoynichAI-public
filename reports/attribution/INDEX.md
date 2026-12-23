_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Attribution support and source audit • 22 December 2026


- [E2448 decision, assumptions and certificates](../E2448_ATTRIBUTION_SUPPORT_DECISION.md) · [original lock](PLAN.md) · [limits, exact checks and synthetic design](LIMITS.md) · [synthetic results and reusable guard](CHECKS.md)
- A. [Field-level sources, inheritance and circularity](SOURCES.md)
- B. [Fourteen earlier reports and the physical unit](CROSSWALK.md)
- C. [Search lock](CATALOG_PLAN.md) · [catalog methods and exclusions](CATALOG.md) · source register
- D. [In-memory sampling rules](../../tools/profile_sampling.py) and invented checks below. No external or manuscript data path.

## D. What an eligible contribution would require

Two imaginary writers A and B and two subjects X and Y must supply AX, AY, BX and BY. In each of two volumes let there be two separate physical carriers, both names and both subjects. A list join produces all four cells in each volume. In history 1 the actual assignments are AX and BY in volume one, AY and BX in volume two. In history 2 they are AX and BY in **both** volumes. The metadata lists are identical. Only history 1 can supply even one complete allocation.

The check takes proposed *contribution links*. A locus distinguishes contributions. Require explicit scope, stable person identity across items, evidence of copying rather than authorship alone, independently grounded attribution, and subject evidence rather than work identity alone. Local numbers from separate books cannot certify a single person. An externally established alias table may canonicalize variant names. A doubtful alias retains a question mark. Explicitly incompatible evidence always excludes a link. Unknown evidence enters an optimistic upper check only. For a roster with two fully disjoint choices per cell, making just one of eight links uncertain reduces the guaranteed number of complete allocations to one while retaining two possible. Correlated uncertainties can prevent simultaneous realization, so this is a bound, not imputation.

Canonical carrier IDs denote physical sheets across all contributing records, editions, reproductions and nested foldouts. Distinct passages on one sheet still consume that one carrier. Unknown carrier or conflicting repository requires refusal until resolved. For this fixture a sheet has one repository. A book spanning several sheets can contribute several physical observations but does not become several independent books. Repeated catalog records collapse to the same evidence, and copied catalogs inherit one source root.

**Verification.** For k=1 or 2 require k distinct sheets for each of four cells, with no sheet repeated anywhere. For each subset of cells, its combined eligible sheets must number at least k times the subset size. This is also sufficient by Hall's theorem on replicated slots, since a partial subset of slots has the same neighbors as all the slots of its represented cells. Return a concrete allocation or a deficient subset and carrier list. For separated replication require in addition disjoint repository sets, disjoint original source sets, or both **between** allocations. Enumerate every first allocation and check the remaining graph after masking forbidden carriers and sources. An impossibility certificate gives the deficit for each possible first choice. Within one allocation repeated sources do not count as independent confirmations.

- Give cells AX, AY and BX access to the same five sheets, BY to three others. Every cell has at least two choices, there are eight sheets and each two-cell union is large enough. Three cells together need six sheets and have only five. One allocation is possible.
- Two clean four-cell sets in different repositories with the same source root pass repository separation and fail source separation. Conversely different origins in one repository do not meet the repository rule. Distinct repositories alone cannot exclude copies of one catalog.
- A second implementation interleaves the slots and rejects conflicts directly. It agrees on paired histories, repeated local IDs represented by unresolved identities, aliases, arbitrary identifier renaming, duplicate records, reordering, nested contributions, work-only and doubtful copying links, and 40 deterministic larger incidence designs. Independent permutation enumeration found **37,823** of 65,536 labelled four-by-four incidence patterns feasible. All patterns agreed. Adding four private carriers in a second repository and source, one per cell, yields exactly the same feasibility for two complete allocations even with both separations. Eight slots must then use all four original carriers and all four private ones. This extension is a structured test, not exhaustive over arbitrary eight-carrier graphs.

The unresolved dependency is an authenticated contribution-level writer–subject link with evidence independent of the tested cue, carrier identity and source ancestry for every occupied cell. Schema support alone leaves both histories open.

## Restart and exposure record


Only the pinned saved structural metadata and pre-exposed aggregate reports entered the design. Synthetic checks use abstract incidence or wholly invented ledgers. Documentation retrieval and index exclusions are recorded above. No corpus, manuscript illustrations, original examples, reviewers, withheld groups or historical holdings used.
