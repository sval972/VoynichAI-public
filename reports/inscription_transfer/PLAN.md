_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Can isolated inscriptions improve an all-cut forecast on another sheet?


Registry, hypotheses, [literature index](../../literature/notes/research_map.md) and [evidence map](../../literature/notes/CAMPAIGN_EVIDENCE_MAP_2026-11-23.md) checked. [E368](../E368_LABEL_PROSE_SURFACE_CONSTRAINT_INVENTORY_REPORT.md) assessed cross-role overlap. E720 looked for repeats among herb labels. E1224 and E1443 addressed label/prose spelling, E1462 cross-group recurrence. E1897 tested unknown pieces, E2116 and [E2119](../E2119_CUT_EDGE_PAIR_FACTORS_REPORT.md) supplied unordered widths, and E2142 considered same-facing cuts. E2314 examined role support and E2360 visual grounding. E2401 remains closed without a manuscript score and E2417 tested trace separation for disputed divisions. No equivalent held-sheet gain found using a complete L list against a whole-word prose model across every permitted cut. A pass merits assessment of source grounding only. A miss ends this intervention.

## Intake and ownership

Run the 74-group check. Use the unchanged E2412 indexed reader for P0/P1, fixed exposure and sheet assignments for all 169 authorized panels, separate IT/ZL. L reader uses the same positive ownership, binary address ranges, immutable file identity and plan checks with only L-type records requested. IVTFF documentation, issue 2.0.2, Tables 8–9 and [earlier role review](../E369_TOP_MARK_SOURCE_ROLE_AUDIT_REPORT.md). Allow L0, La, Lc, Lf, Ln, Lp, Ls, Lt and Lz as short inscriptions. Lx explicitly identifies extraneous writing and is tallied separately. L1 and any other undocumented L code are unknown. No record body projected for these two exclusions. No claim of ownership. These labels are editorial.


[Prose and coverage](../../tools/inscribe_frame.py). All usable local interior ordinals including single letters contribute to training. Test pairs at original (1,2), (3,4), … excluding both outer slots. Both must be usable, hence the connection is certain, each length ≥2, combined length ≥5. Do not renumber gaps. Only the concatenation supplies spelling information to the forecast. Enumerate 2 through length minus two inclusive. Do not collect answer indices at admission. Exchange no data across witnesses. Keep sheets intact across the five original folds in both roles.

## Probability, reassignment and gates

Use add-one initial letters and next signs including STOP for the latter on the fixed 25-letter E2412 alphabet (lowercase ASCII excluding w). Mix S as (C + V S)/(N + V) with V fitting prose types, N fitting interior tokens. Normalize the product over cuts for p. Normalize again after multiplying by 2 for each listed proposed piece including two for identical pieces. Deduplicate inscription spellings over the other four folds. No tuning.

Stress set includes both pieces from every cut of every assessment offer. Cells by (length, first, last, floor(log2 C)), −1 for unseen. Python Random seed inscribe/20261221/VIEW/FOLD/DRAW/ followed by compact JSON array of cell values, draw numbers 0–98. Shuffle binary flags on sorted distinct types once per cell and draw. Retain fixed cells. One permutation applies consistently across all questions of the fold. No use of the true cut or subsetting to actual changes.

Count questions with nonconstant b across cuts, requiring ≥100 on ≥12 sheets, ≥20 distinct listed spellings on them, ≥5 different inscription source sheets and ≥10 distinct listed spellings in mixed cells in any fold. Report also the intersection and contributing source sheets. If thin, counts alone and entirely invented sensitivity. Otherwise before outcome join use 100 independent answer draws from each of p and q per view, seed inscribe/draw/VIEW/LAW/j, j=0–99, one uniform variate per offer in saved order. No coefficient choice.

All questions equally within sheet then average sheets equally, spending one registration only on support. Both readings need ≥.001 bits per question over prose, strictly positive after each individual assessment-sheet and source-sheet removal and strictly above ≥95 stress scores. Drop sources only from fitting lists, holding prose and offers fixed. No confirmation or causal inference. No changes after counts.
