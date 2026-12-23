_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Why the fixed-string frame contains 209 reading records

16 December 2026 · Documentary audit only. There are **165 distinct line addresses**, 44 shared. Some omissions reflect standing holds, some protect more surrounding material than was measured, and some come from the inherited choice of line quality. The number available for any other purpose is **unknown**. No authority changes here. The submitted protocol keeps every exclusion.

## Which decision excluded what?

* **Spacing and order cohorts.** [E2392](E2392_BOUNDARY_STOCK_DECISION.md) exposed agreement in the 483-line frame. [E2401](../experiments/E2401_SLOT_SPACE.md) reused it. Its [stop rule](E2401_SLOT_SPACE_DECISION.md) “permanently closes this attempt” without a score. [E2402, opening and Allocation](../experiments/E2402_MULTISET_ROLE.md) separately says “its 483 lines stay excluded.” E2402's [completed forecast](E2402_MULTISET_ROLE_DECISION.md) itself accounts for 575 protected lines including fitting and test roles, spanning 22 fitting and 22 disjoint test sheets across the two views. These are prior exposures and inherited exclusions. No general expiry or blanket permanent ban on every surrounding row is established. The [narrow spacing cohort](NARROW_DEVELOPMENT_OPPORTUNITY.md) ended at two matched pairs lacking independent training. Its entire search universe is not another additive mask.
* **Candidate passages.** The queue explicitly keeps GC, Parisel and directional-line targets concealed. [Parisel geometry](GC_COMPULSORY_CUTS_AND_PARAGRAPH_SCALE.md) and the two paragraph screens (af0594e707, admission) explain why the strict route protects potential paragraphs on pilot and final faces, including unresolved cases. Agreement of ordinary row roles, continuity and start/end flags governs the span. The saved counts cannot locate every unused focal slot. The narrower spacing design masked affected token spans and edges before selection, a different experiment. Its 1,684 lines include 1,362 potential paragraph rows. Neither its success in isolating some words nor a completed calibration lifts the hold.
* **Starts, bodies and negatives.** [Geometry table](GALLOWS_PARAGRAPH_LAYOUT_DECISION.md) and [subsequent accounting](H003_FIRST_LINE_INDEX_LIMIT.md) give 32 red, 22 gap and 42 other page tops plus three outside the original table. The 99 starts were measured structurally. Native outcomes do not follow. The mask takes each accepted opening **through its measured continuations** plus three rows per recorded proxy sham. No exact count of distinct rows due solely to shams is published. A proxy matches occupied geometry, without certifying available width. [Directional calibration](DIRECTIONAL_LINE_CARRYOVER_CALIBRATION.md) does not establish identity of its reserved targets with all 627 row hits. No separate additive term follows.
* **Disputes and prior controls.** safe_lines (1609c84038) also subtracts E2402, the earlier GC support footprint ([46 positions](REEDS_LOCATED_READING_AUDIT.md), 44 row hits, [E2395 decision](E2395_HISTORICAL_READER_AGREEMENT_DECISION.md)), a [single nonrepeat comparison](WHOLE_WORD_COPY_DISPUTE_FEASIBILITY.md) and an early six-number range on one side with five ordinary hits. A prior sign comparison or unused control does not settle the remaining GC reservation. The early guard is explicit in code. Its separate long-term expiry is undocumented here.

## What the aggregate margins identify

[Earlier same-center screen](SAME_CENTER_OUTSIDE_CONTEXT_FEASIBILITY.md), union ordinary addresses: 2,979 − 483 − 1,779 further potential passage lines − 156 further opening/sham lines = 561. Its own stratum and joint requirements then removed 28 and 457, leaving 76. [Narrow screen](NARROW_DEVELOPMENT_OPPORTUNITY.md), same starting union: 2,979 − 483 − 517 further opening/sham − 295 structural = 1,684. Thus 361 opening/sham rows after the first spacing exclusion overlapped the candidate-paragraph screen. Only 322 of the narrow rows lay outside those paragraphs. Neither final total is a step in the other pipeline.

Independent attrition code, 20098f3c40, verified the final pre-stratum intersection. Here P means a protection hit, Q a quality rejection. Counts are **rows per reading**.

|Reading|Ordinary|P only|P and Q|Q only|Neither|After P first|After Q first|
|---|---:|---:|---:|---:|---:|---:|---:|
|IT|2978|1852|660|293|173|466|2025|
|ZL|2979|872|1640|418|49|467|921|

P has 3,875 hits on 2,512 rows per reading, 1,254 with multiple hits. Q rejects 953 IT and 2,058 ZL, with 414 and 1,587 multiple hits. The following intervals bound rows hit by that mask alone **within its own family**, before checking the other family.

|Mask|Hits IT / ZL|Only IT|Only ZL|
|---|---:|---:|---:|
|Candidate paragraphs|2140 / 2140|886–1258|886–1258|
|Opening blocks and shams|627 / 627|0–372|0–372|
|E2402|575 / 575|0–372|0–372|
|E2401|483 / 483|0–372|0–372|
|GC support, copy control, early rows respectively|44, 1, 5 each|0–44, 0–1, 0–5|same|
|Outside strict template|466 / 1880|52–351|293–471|
|Line role|602 / 593|188–487|0–178|
|Structure|407 / 408|0–351|0–178|
|Boundary|0 / 1273|0|0–178|

For x hits, family union U and multiple M, the exclusive count is at least max(0,x−M,U−sum of other hits) and at most min(x,U−M,U−largest other hit). Subtract at most the P/Q intersection for cross-family overlap and cap by the corresponding P-only or Q-only count. Thus even **226–1,258 IT** rows hit only by the paragraph precaution pass Q, versus **0–872 ZL**. This arithmetic says nothing about release, shared addresses or strata. The component bounds cannot be summed.

## Physical support

[Reproduce](../tools/fixed_scope_arithmetic.py) with `python -I -B tools/fixed_scope_arithmetic.py`. The only inputs are three SHA-pinned published numerical products. Physical grouping uses the collation spans of [the structural inventory](../tools/conjugate_evaluation_inventory.py) and its sheet convention, checked against roster membership. No older extractor or reader ran.

|View|After P and Q, lines / sides / groups / sheets|After known stratum|Loss at that last step|
|---|---|---|---|
|IT|173 / 56 / 39 / 32|163 / 49 / 35 / 29|10 / 7 / 4 / 3|
|ZL|49 / 27 / 23 / 21|46 / 24 / 20 / 18|3 / 3 / 3 / 3|
|Same address|47 / 26 / 22 / 20|44 / 23 / 19 / 17|3 / 3 / 3 / 3|
|Union|175 / 56 / 39 / 32|165 / 49 / 35 / 29|10 / 7 / 4 / 3|

The 169 sides span 74 groups and 48 sheets. Ordinary-line presence at entry is unknown on some sides. Against this outer frame at most 35 groups and 16 sheets disappear through P and Q for IT, 51 and 27 for ZL, 52 and 28 for shared addresses. At any individual exclusion step the lower bound on disappearing owners is zero and the upper bound is the smaller of that cumulative cap and the row hits (one row can remove at most one owner of each kind). For the single-side early guard cap each by one. For shared addresses use the union of possible losses in either view, capped by the smaller starting line population. Aggregate per-reading counts cannot identify common marginal losses. Same location never certifies common spelling. No effort was made to identify excluded cases.

**Documentary gap.** A dated owner disposition distinguishing still-reserved cores from inherited surrounding precautions is needed, together with aggregate survivor counts after each nested mask for ordinary lines, paired addresses, groups and sheets by witness and stratum. These are different unknowns. Neither an experimental closure nor large exclusive margins establish eligibility. This audit leaves the fixed roster and its pending review unchanged.
