_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# The gathering numbers do not establish a physical conflict


**Keep the disjoint examples conditional on the published grouping.** On the natural positional correspondence, Yale XVI and XVIII line up with working groups 17 and 20. A constant shift cannot do this. The source summaries do not identify the reason for the changing shift. A stub location is not a lost gathering. Uncertain conjugacy within an assigned gathering need not invalidate separation *between* gatherings. Uncertain boundaries can. The same evidence does not independently certify a specific sheet position or a categorical assignment for physical work. No new membership or loss count is inferred.

## 4. Static software audit

|Path and scope|Convention|Check and limitation|
|---|---|---|
|[Physical split](../../tools/conjugate_evaluation_inventory.py) lines 11–15, 37–73, 83–99 with Allen scope lines 18–21|SPANS includes all numbered positions before availability filtering. For range [a,b], mate of n is a+b−n. Identifier is the smaller member m, within gathering. Numeric panel labels collapse to a leaf. The named nonnumeric spread is omitted. Split comes from the group manifest. The Allen metadata set must be homogeneous to furnish a matched label.|A single available leaf still occupies its original slot. A slot with no eligible leaves need not be a physical loss. The split roster has 74 groups but 75 numbered leaves because one group is combined. Homogeneity depends on panel coverage.|
|Crossing lines 6, 20–54 and boundary design lines 7–32|Same SPANS by import. Sheet ordinal min(n−a,b−n)+1 equals m−a+1. Crossing has an explicit spread convention and keeps numeric subpanels, then applies its own hand and matched-label rule. The boundary check selects ordinary unsuffixed faces at adjacent numbered positions before assessing proximity.|Names differ, physical grouping agrees given those spans. Boundary comparisons with no eligible endpoint are unavailable. Nearest remaining panel cannot replace a missing position.|
|Saved-scope verifier SPAN and lines 31–54, E2448 scope lines 18–45|The second literal span list agrees through all twenty ranges by inspection. It computes m on the split group and checks the displayed ordinal and membership of each page. The combined group is one two-slot span. E2448 verifies the 74-group restriction, recorded sheet and original split, then retains the classified intersection.|A single sheet cached per group would fail if a group straddled sheets. Example AB in ABCD versus AB alone. This is a risk for a changed collation, not a discrepancy in that two-slot span. Code exclusions cannot demonstrate what unaudited records contain.|
|Contribution lines 12–37, 78–90, omission lines 29–41 and [support assignment](../../tools/disjoint_profiles.py) lines 79–139|Numbered leaf comparison needs ordinary paired faces, with a separate mapping check for the narrower panel inventory. E2448 removes **all** occurrences of one sheet or gathering at a time. Its follow-up obtains carrier incidence from whole-unit count losses and forbids carrier reuse between samples.|The layers ask different questions. No allocation step can independently authenticate its carrier. Invented catalog tests additionally impose a one-slot-per-sheet rule across all cells, unlike the internal symbolic support check. No actual mapping is imported into those fixtures.|

Across these paths the scope difference matters first at roster or category admission, before any contrast. The [original collation report](../CONJUGATE_SHEET_SPLIT_FEASIBILITY.md) explicitly supplies its Allen source and leaf criterion. The [crossing audit](../HAND_SECTION_SHEET_CROSSING.md) separately documents exclusions for hand assignment. A leaf with two ordinary panels and a mixed attached panel can have a label in a restricted list and fail the full-panel rule. Equating those classifications would be an error. There is no demonstrated cross-study relabeling. A change to the mate formula could affect even the original split inventory. A one-to-one renaming propagated to every table preserves all partitions and support counts, although a literal key comparison across versions needs a concordance.

[Artificial span tests](../../tools/check_artificial_spans.py) assume complete even slot lists with paired ends only when explicitly specified. A marked loss or known remnant occupies a slot, never an available partner. Unknown slot positions, incompatible pairings and impossible regular nesting fail closed. Without a nesting premise only a declared pair suffices. Singletons can be recorded without assigning a mate. The ordinal-distance formula and an independent depth criterion agree on 7,380 patterns over sizes 2, 4, 6, 8. Unequal ranges, repeated panels and a combined-group counterexample are checked separately. No production code or source constants were changed or executed.

## 5. Smallest discriminating evidence

|Live ambiguity|Smallest separating public fact, on the same dated physical scope|
|---|---|
|Two internal ordinal mappings given the conditional anchors|A keyed concordance for the intervening entry, or a dated rule explicitly enumerating which positions each system counts. A second index copied from the first adds no independent observation.|
|Counting absent units versus subdividing or merging live ones|A structural description specifying the status of the intervening unit and its two boundaries, including whether it contains an independent gathering. A remnant count alone is insufficient.|
|Physical center versus a numbered interval|A certified attachment or conjugacy statement for the affected remnant and gap, plus the convention for numbering folded panels when it changes that interval.|
|Same sheet versus different sheets within one grouping|One explicit pairing or an unambiguous nested slot list covering the disputed positions. To show separation between the two supports, only a boundary certificate separating their occupied units and assigning contributions to the respective sides is required.|
|Present arrangement versus writing chronology|Evidence independent of the present grouping, specifically dating attachment or production relative to rearrangement. None follows from the available positional agreement.|

**Small synthetic separating set.** Four binary facts in order denote altered enumeration, changed remnant position, changed boundary combining two groups, and documentation of an extra counted unit. These are attributes of an invented description, not a model of a particular missing gathering. For a baseline 0000, four alternatives 1000, 0100, 0010, 0001 and a different writing history with the same 0000 description, all four facts are necessary to separate every distinguishable pair. Each baseline versus singleton pair forces its one differing fact. Exhaustive enumeration of all 16 fact sets confirms that these four together suffice and are minimal. The two 0000 histories cannot be separated by these observations.

**Restart and audit.** All five internal steps complete. Run only these in-memory tests.

```
python -I -B -S tools/concordance_toys.py
python -I -B -S tools/physical_counterexamples.py
python -I -B -S tools/check_artificial_spans.py
```

