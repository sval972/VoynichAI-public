# Can the editions verify where a drawing interrupts a row?

22 December 2026 · D, feasibility only. **No reliable location check from these counts.** Both inventories admit 103 of the same addresses. Nothing here compares their marker positions. Even hypothetical perfect agreement would leave room for consequential errors, especially errors inherited by both.

## Evidence and provenance

| Recorded field or rule | Evidence and limitation |
|---|---|
| IT 2a (2 February 2023), ZL 3b (13 May 2025), IVTFF 2.0 EVA | [E2416 provenance](../E2416/recording.md#provenance) and [earlier field audit](../paragraph_distance/provenance.md). IT comes through the Landini–Stolfi interlinear from Takahashi 1999. ZL revises Zandbergen's LZ/EVMT material. Zandbergen contributed to both. The source readings have distinct histories but no per-position certificate of independent observation. |
| Graphic interruption | [Logged specification](../../literature/notes/HISTORICAL_DEFECTS_AND_IVTFF_2026-11-28.md), format 2.0.1, document 2.0.2 §§6.6 table 11 and 6.7. `<->` implies separation, `<~>` adds vertical displacement. No directly adjacent period/comma under the current rule. Imposed separation is shared convention. Whether a particular anchor was observed independently or inherited is unknown. |
| Ordinary and doubtful | [E2416 field table](../E2416/recording.md), reader lines 78–100. Top-level period/comma mean certain/uncertain. Formatting whitespace disappears. The boundary vector and cleaned stream are two representations of one reading. IT's zero comma rows and ZL's 1,273 concern these stored ordinary records only. No width follows. |
| Normalized marker | E2429 assess lines 26–60 checks raw tags, flags and cleaned replacement with period, rejects displaced and multiple marks and checks a second scan. This validates parsing, not historical placement. fields lines 62–99 uses ordinary P0/P1, page and number, non-edge line and interior certain-cut rank with two same-sheet ordinary references. Shared identifiers can be standardized across versions. Neither the offset nor the rank entered this join. |

Checked against the [evidence map](../../literature/notes/CAMPAIGN_EVIDENCE_MAP_2026-11-23.md). [E739](../E739_CORRIDOR_MEASUREMENT_DEFINITIONS_REPORT.md) defines a graphic corridor via the same convention. [E741](../E741_TRAIN_GRAPHIC_GAP_SUPPORT_REPORT.md) required exact paired word and marker agreement, leaving 20 events and one local control. [E2369](../E2369_DRAWING_RESTART_DECISION.md) failed known-role recovery on 23 interruptions. The [prefix proposal](../DRAWING_INTERRUPTION_PREFIX_FEASIBILITY.md) had 15 paired sites on 13 sheets. [E2417](../E2417_TRACE_DECISION.md) ranked doubtful divisions inside mapped words with a constant word-box comparator, without independent landmarks. [E2429](../E2429_DRAWING_EDGES_DECISION.md) classified a recorded role. [E2430](../E2430_AFTER_PROFILE_DECISION.md) tested its profile and sensitivity to moves. None estimates independent physical accuracy at all aligned editorial boundaries. E741 and E2369 already require agreement in selection and cannot estimate its frequency on this broader frame.

## Mask-only flow

[Projection](../../tools/sp_location.py) pinned to the E2429 mask and exposure hashes, checking each sheet, original label and address against the authorized inventory. Only membership, eligibility, page, row, P class and metadata survive per-edition projection. No marker distance, flank or spelling field entered the join. Counts.

| Row flow | IT | ZL |
|---|---:|---:|
| Addresses |2,978|2,979|
| Ordinary accepted / alphabet loss |2,540 / 32|1,969 / 577|
| Placement / status / displaced or multiple / annotations |36 / 8 / 65 / 0|36 / 8 / 64 / 32|
| Gap alphabet loss |11|91|
| Gap before readiness |286|202|
| Unready / short reference bank |99 / 9|85 / 8|
| Eligible |178|109|
| Eligible but counterpart fails gap alphabet / readiness |61 / 10|0 / 0|
| Counterpart annotation / ordinary / ordinary alphabet / displaced or multiple |2 / 1 / 1 / 0|0 / 5 / 0 / 1|
| Common eligible |103|103|

One ZL address lacks any IT row. None is missing among targets. No duplicate keys or incompatible eligible P classes, sheets or split identifiers. For rejected rows the loss log cannot certify class agreement. The intersection spans 37 sides, 19 sheets and ten gatherings, 64 TRAIN and 39 released VAL. One sheet supplies 17 and one gathering 31. Shared admission depends on quality.

## What invented alignment and errors show

[Algorithm](../../tools/sp_align.py) · all checks. On inventions erase ordinary separators and require exactly one internal mark on each side. A vertex (i,j) is on an optimal path precisely when forward and reverse minimum unit edit costs sum to the whole optimum, by path concatenation. Keep every such j, even adjacent horizontal steps. No internal candidate means unmappable, a sole internal candidate with no other option is unique, multiple options including an endpoint are ambiguous. Only unique maps permit a documentary comparison. Exhaustive independent path search checked 3,969 ordered binary strings pairs of lengths 0–5 and transpose symmetry. Among 12,348 internal source positions there were 5,576 unique, 5,598 ambiguous and 1,174 lacking an internal candidate. In aa→aaa the middle maps to 1 or 2. Even ab→acdb with a uniquely placed two-letter insertion visits 1, 2 and 3 at the first source boundary. Reverse uniqueness need not imply forward uniqueness. No real alignment was attempted.

Artificial sheets use the 19 anonymous sizes. A fair sheet type sets binary adjacent displacement probability .1 or .2 and retention .9 or .5. Conditional on type, editors make independent errors, copy completely, or copy then flip with probability .05. Exact disagreement before retention is .25, 0, .05 and after retention .23, 0, .05 by weighting types 9:5. Over 4,000 books per mechanism simulated retained disagreement was .23050, 0, .04986, with book-level Monte Carlo errors .00085, 0, .00041. Under copying, agreement is perfect with first-editor error 19/140 on retained rows. This is distinct from genuine differences in what can be aligned.

With a fair binary truth, assign .05 to first-only error, c to shared error and .95−c to both correct. For any 0≤c≤.95 the observable diagonal cells are .475 each and off-diagonals .025 each. At c=0 average accuracy is .975, at .50 it is .475. More generally binary disagreement d and a shared-error ceiling b bound average error sharply between d/2 and d/2+min(b,1−d). Individual error can range from zero to min(1,d+b). With multiple wrong locations, disagreements may also have two errors. A cap only on identical wrong positions then gives average upper bound d+min(b,1−d). Agreement alone gives no reassuring bound.

## Resolution even with hypothetical low discordance

Invert Pr(Binomial(n,p)≤k)=.05 assuming independent identically distributed units. Cluster version grades a whole cluster as discrepant if any row differs. Its estimand is a chance per cluster, without conversion to a row rate.

| Unit | zero | one | two |
|---|---:|---:|---:|
|103 rows|2.87%|4.52%|5.99%|
|19 sheets|14.59%|22.64%|29.58%|
|10 gatherings|25.89%|39.42%|50.69%|

For k hypothetical disagreements and M original targets, treating unassessed rows as having potential discrepancies gives [k/M,(M−103+k)/M]. With zero disagreements worst cases are 42.13% IT, 5.50% ZL and 44.02% on the 184-address union. Some missing comparisons may have no defined second location at all. Even 2.87% exceeds the scale of one in 178 or two in 109. E2430's destructive adjacent changes are particular positions and directions. Other changes can leave classification intact. Neither rates nor agreement determine that change. Close this proposal without evaluating any marker or changing prior decisions.
