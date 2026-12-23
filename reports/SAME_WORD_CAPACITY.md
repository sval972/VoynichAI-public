_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Same middle word, two lines | Stop before comparing neighbors

21 December 2026 · Opportunity only. **ZL permits at most 151 line-disjoint comparisons.** The planning target requires 153 informative pairs even with independent signs. Our construction has 149 before ties. IT alone has enough nominal pairs. Keep this proposal closed in both. No neighboring lengths, sign outcomes, study ID or change to ratings.

## What could have been compared

When the same word appears on different lines of one face, would the line with the longer left neighbor also have the longer right neighbor? [Selection lock](../experiments/SAME_WORD_CAPACITY.md) at d1d754d601. Eligible centers are even one-based slots in E2412 strict P0/P1 lines, with both immediate neighbors intact. Match exact center and three flags (leftmost neighbor, rightmost neighbor, first half including equality). Odd slots can contribute eligibility only. Count a line pair once. No gap closing or cross-face matching.


|View|Centers|Edges|Incident lines|Faces / sheets with edges|Upper / constructed|Largest sheet loss|Power at upper / half upper|
|---|---:|---:|---:|---:|---:|---:|---:|
|IT TRAIN|5,941|1,046|807|57 / 28|380 / 373|80|98.88% / 87.10%|
|IT VAL|3,174|469|435|27 / 16|204 / 200|59|89.07% / 64.96%|
|IT combined|9,115|1,515|1,242|84 / 37|584 / 573|80|99.94% / 96.38%|
|ZL TRAIN|2,316|166|209|33 / 20|97 / 96|23|63.17% / 39.78%|
|ZL VAL|1,229|79|116|22 / 15|54 / 53|14|42.90% / 26.93%|
|ZL combined|3,545|245|325|55 / 30|151 / 149|23|79.66% / 53.78%|

Anonymous sheet sizes and powers. Split sheet counts overlap. Each pair consumes two lines in one connected component, so floor(component size / 2) summed over components bounds any matching. A star can fall short. Augmenting paths with odd-cycle contraction produced disjoint edges, verified against exhaustive enumeration on every simple graph through six vertices. The upper bound alone suffices for the stop. Losing the largest sheet leaves 493 and 126 constructed pairs. Even keeping every sheet but losing half to ties leaves 286 and 74, ideal powers 96.09% and 53.05%. Shared hands, page styles and line selection can invalidate independent signs.

For k concordances in n informative pairs, the likelihood ratio for .60 versus .50 is 1.2^k × .8^(n−k), increasing in k. To maximize power include the largest k first and randomize on the boundary to attain exactly .05 null probability. At n=152 power is .797684. At 153 accept the alternative above 87 wins or with probability .817440 at 87, giving .800748. Exact binomial coefficients and independent integer convolution with lower-tail trimming agree from zero through the first crossing. More trials cannot lower optimal power since the test can ignore extras. All 24 planning entries also checked by convolution. This is a best-case planning law, with no test on manuscript signs.

## Same association, different causes

In an invented pair of short/long widths, a fair line state makes each word independently long with probability 1/4 or 3/4. Alternatively draw the left width fairly, then copy it to the right with probability 5/8 and otherwise take its opposite. Each yields the entire short/long table [[5,3],[3,5]]/16. For two independent lines the left-difference by right-difference table in order negative, tied, positive is [[25,30,9],[30,68,30],[9,30,25]]/256. Thus 94/128 have at least one tie and 25/34 of the rest agree. Neither number estimates manuscript behavior.

An additional distant word following the same line state agrees with the left 5/8 of the time, versus 1/2 for a fresh independent draw in the second model. This separates those specified examples only. A sequential model could generate the same three observations by using the local pair rule, then matching equal flanks with probability .7 and drawing fairly on disagreements. It exactly reproduces the joint table without a latent line state. No causal identification follows.

## Precedents checked

Counts below are IT then ZL. No equivalent length-direction comparison located in these reports or the register search for middle words, flanks and concordance.

|Earlier comparison|What was given, support and limitation|
|---|---|
|[E1396](E1396_JOINT_FLANK_RECURRENCE_REPORT.md), [E2064](E2064_REPEATED_FOCAL_BRIDGE_REPORT.md)|E1396 fixed both widths, center, roles and group to ask about both exact returns. Only 61 / 6 informative pairs on 4 / 1 groups. E2064 supplied lengths and following starts to test facing signs, 198 / 42 queries, IT penalties and ZL support failure.|
|[E1397](E1397_WORD_LENGTH_ORDER_REPORT.md)|Fixed half-line inventories, excluding first, second and last. Small adjacency residual on 6,533 / 2,368 literal edges and 6,050 / 2,332 grouped.|
|[E1398](E1398_WORD_LENGTH_RETURN_REPORT.md), [E1399](E1399_CONDITIONAL_LENGTH_ORDER_REPORT.md)|Fixed endpoint lengths and adjacent transition counts within line. Length returns on 279 / 96 variable literal lines (287 / 89 grouped) unresolved. Learned order on 733 / 255 mutable literal lines (707 / 274 grouped) missed joint win.|
|[E1400](E1400_LINKED_LENGTH_SPREAD_REPORT.md)|Adjusted for word and glyph totals. Small spread residual on 1,213 / 226 neighboring line links.|
|[E1401](E1401_CURRIER_LENGTH_COMPOSITION_REPORT.md), [E1402](E1402_MATCHED_LENGTH_UNITS_REPORT.md)|Currier and composition at fixed totals, 1,551 / 647 literal and 1,449 / 639 grouped lines. Matched coverage explained little of changed forecast. Grouping helped extent, weakened conditional benefit.|
|[E1569](E1569_JOINT_LENGTH_BODY_ORDER_REPORT.md)|Fixed both length patterns, endpoints and inventory. Order residual remained on 1,575 / 682 lines. Unit definitions affect ties and can change the ordering of widths. They do not supply extra lines under this exact center mask.|
|[E2190](E2190_LEARNED_LEXICAL_TRANSITIONS_REPORT.md), [E2412](E2412_SHEET_FORECAST_DECISION.md)|Complete forecasts, 12,676 / 5,000 page-role words and 19,502 / 7,640 uninterrupted links. Little added pair gain. Neither tests the sign comparison.|

[Code](../tools/same_word_capacity.py) at 0ae8072222. Run `python -I -B -S tools/same_word_plan.py` for [planning and examples](../tools/same_word_plan.py), and `python -I -B -S tools/same_word_capacity.py check` for all masks through nine positions, forbidden accesses, substitution, flags, duplicate edges and matching. The first draft mistyped the guard checksum, corrected against its recorded bytes before testing or intake. Completed once with `python -I -B tools/check_development_groups_20261220.py` followed by `python -I -B -S tools/same_word_capacity.py count`. No further intake.
