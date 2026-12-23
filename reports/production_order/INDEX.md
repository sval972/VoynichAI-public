_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Can a local crossing time the making of a book?

23 December 2026 · **Close without an experiment.** [Scope and artificial laws](PLAN.md), frozen at 1148c911d8, [source ledger](SOURCES.md), [offline checks](../../tools/order_inventions_20261223.py).

1. No separately verifiable direct observation resolving even one original writing, outline or fill crossing was established within the permitted sources. No site lookup. This is a limit of the record inspected.
2. Controlled work supports separating some materials in simulated overwrites. No transferable known-order validation for this support and these materials was verified. Visibility of one layer through another can persist under either sequence.
3. No population of eligible pages with a direction-independent reporting rule was established. No preferred order across pages follows.
4. The surviving documentary claim concerns **recorded placement**. A preplanned gap, an earlier outline and a later occupant can all yield it. Neither an editorial agreement nor a material resemblance requires a temporal sequence. A direct report discriminating the original strokes and excluding transfer or repair would change only the local assessment.

## D · Order certificates

These schedules are invented. Write W for one act of writing, O for outlining, F for fill, R for later reinforcement and G for reserving space. Arrows mean earlier than, without any required time interval.

- G → W → O → F and G → O → W → F both reserve a gap and finish with fill. Observing W beneath F alone leaves O versus W open. Knowing O → W → F rules out W → O at that contact. A report about an upper mark can mean W → O or W → R with O → R. Only the first interpretation fixes O after W.
- On page one W1 → O1, on page two O2 → W2. Concatenating the page schedules satisfies both. Forcing a single writing phase and a single outline phase creates a cycle. Conversely W → O and O → W for the same events genuinely conflict. A local W → O allows another outline stroke to precede W. It cannot settle which activity started the book.
- W → a and b → F permit b → F → W → a. If a and b really are one event, W → a → F is forced. Similar media alone do not justify merging the events.
- With campaign A supplying W → O twice in print and B supplying O → F, deleting A removes the path. Add an independent C reporting W → F and the conclusion survives any one campaign deletion. Several accounts of A still constitute one campaign.

The code treats each campaign's alternatives as whole assignments. A directed path forces precedence in a consistent assignment. With no reverse path one can add the proposed edge without making a cycle, then take a topological ordering. Order must hold across every consistent interpretation to be forced. With no consistent interpretation report contradiction. Full permutation enumeration verified closure and every answer. All 64 directed graphs on three events × six queries gave 54 forced, 54 incompatible, 42 open and 234 inconsistent queries.

## E · Reporting challenge

Four artificial pages have four, one, one and one intersections. A 1 means W precedes O at every crossing on that page. The last column bounds the fraction of all pages with that order assuming correct observations and no extrapolation. Count visible positive pages for the lower endpoint and add every unobserved page for the upper.

|Truth and visibility|Positive crossings seen / all seen|Mean over seen pages|All-page range|
|---|---:|---:|---:|
|1111 complete|7/7|1|1|
|1100 complete|5/7|1/2|1/2|
|1100 one per page|2/4|1/2|1/2|
|1100 positive only|5/5|1|1/2–1|
|1000 complete|4/7|1/4|1/4|
|1000 or 1111 first page only|4/4|1|1/4–1|
|Any, none visible|undefined|undefined|0–1|

The two first-page-only books have identical visible records and opposite page majorities. Clear positive cases alone make the balanced book unanimous among published pages. Under independent fair page inclusion conditional on any visibility, the expected observed page mean is the true page mean by symmetry. For 1100 the expected crossing fraction is 943/1575, already above half because the longer page supplies more observations. This is a change of weighting even without selective reporting.

For a common campaign error that reverses all recorded directions one quarter of the time after selection, a visible fraction p has expectation 1/4 + p/2. With no trustworthy orientation the possible page fractions are the original set **or** its reflection around half, possibly separated. For 1111 fully visible, all four pages agree even in the one-quarter of campaigns that are completely wrong. More contacts within a page do not remove shared error.

Checked all 16 truths × (5 fixed rules + 16 subsets) × 2 error states = 672 cases. Separate enumeration verified attainable bounds conditional on the observed mask, without assuming the selector is known. Integer checks recovered just 31 successes from 63% rounded to nearest percent out of 49, matching the reported numerator, with 19 possible non-success partitions. Initial test failures mixed string and tuple representations of edges and omitted a unit term in the hand sum over two-page subsets. Normalized endpoints and expanded all six terms, with the frozen laws unchanged.

