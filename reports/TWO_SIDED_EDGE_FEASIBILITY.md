_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can both one-sided spelling explanations be challenged on the same junctions?

19 December 2026 · **The rule is mathematically valid under its stated conditional laws. Practical support is unknown.** Moving both flags together can reject even when one spelling explanation fits exactly. The two separate tests avoid that mistake. They cannot identify influence between the words.

## Prior work and closure

The mirror experiment **was attempted**. [E1447's protocol](../experiments/E1447_TERMINAL_Y_PLACEMENT_PROTOCOL.md) and [implementation](../tools/E1447.py) move terminal y within exact preceding remainder, page and following role while fixing initial q. They use every eligible within-line junction, compare uniform assignment with odds doubled and require support, likelihood and adjusted-tail checks. [The producer hit its output cap](E1447_TERMINAL_Y_PLACEMENT_FAILURE_REPORT.md) before saving any support or score. Its passes are spent and the unused audit retired. No rerun, estimate of its hidden outcome or recovery of that branch.

* [E1109](E1109_Q_PREFIX_REPORT.md) moves q given right spelling, on all eligible junctions. The proposed subset and two-null decision differ. The sign direction of an association cannot substitute for testing the other conditioning law.
* [E1114](../experiments/E1114_TWO_SIDED_REMAINDER_PROTOCOL.md) holds **both** spelling contexts together while moving q. It removes the last left unit even when it is not y. Its [zero ZL and 17 IT variable literal slots](E1114_TWO_SIDED_REMAINDER_REPORT.md) do not bound the present separate vertices. [E1248](E1248_Q_LINE_MARGIN_REPORT.md) adds line counts and [E1249](E1249_Q_FLANK_DIRECTION_REPORT.md) contrasts flanks of a q target.
* [E1448](E1448_NOVEL_BASE_TERMINAL_Y_REPORT.md) predicts terminal y on unfamiliar left bases. [E1449](E1449_RECOMBINED_BOUNDARY_COUPLING_REPORT.md) compares fitted joint probabilities for new combinations of familiar bases. Neither uses these exact conditional assignments. [E1378](E1378_SAME_WORD_EDGE_COUPLING_REPORT.md) concerns two edges of one word. [E1461](E1461_YQ_CONTACT_PANEL_SELECTION_REPORT.md) selects a contact panel. [E2072](../experiments/E2072_MIRRORED_EDGE_ROOTS_PROTOCOL.md) concerns mirror copy edits. These are different targets.

I found no completed project decision requiring both conditional tails on one nonoverlapping roster. This is a distinction in the estimand. It gives no entitlement to revisit E1447, and no claim of wider novelty.

## Fixed pairs and support

On each supplied line number words from one. Pair 1–2, 3–4 and so on **before stripping**. Leave an odd tail unused. Remove at most one terminal y from each left word and one initial q from each right word. Exclude the whole pair for either empty remainder, never close gaps or change roles. A vertex is (side, page, exact remainder, following original word role). Second takes precedence, otherwise last if at the end, otherwise interior. An occurrence is a labeled edge, even for parallel edges with the same endpoints.

A nonempty left remainder still ending in y forces the left flag to be one. Without the removed y the purported unmarked form would itself have been stripped. Symmetrically a right remainder beginning in q forces q. Every incident edge then carries that mark and fixed totals force all of them. All other nonempty remainders round-trip with either flag. Concatenating the optional sign at its own edge and applying the original strip recovers exactly the input. This is closure for the stipulated token representation. Additional eligibility predicates involving word length, total line length, text quality or neighboring spellings need their own invariance proof. The statistic does not reapply those filters.

## Conditional experiment

Let Y and Q be the left and right flag vectors, T=ΣYᵢQᵢ. Fix the graph. Under the right null, conditional on Y and each right vertex's Q total, allocate those marks uniformly over incident slots and independently between right vertices. The left null interchanges Y and Q. In each moving vertex of degree n with m marks and h opposite cues, the number of assignments contributing t is

    C(h,t) C(n−h,m−t),    max(0,m+h−n) ≤ t ≤ min(h,m).

The count follows by choosing the marked cue and noncue slots separately. Multiply the generating polynomials across vertices including constants. The inclusive upper tail p is mass at T and higher divided by the product of C(n,m). A deterministic distribution gives p=1. This also handles no surviving pairs.

For either true null the rejecting scores form a suffix of support with probability at most .05 in each conditioning cell. Average over those cells to retain the bound. Reject the **union** only if max(p_right,p_left)≤.05. Under either null that event is contained in rejection of the true one, regardless of correlation. Multiplying p-values has no justification. Whole-experiment random mixtures of valid null distributions inherit the size bound by averaging. A process choosing different mechanisms for different edges need not obey either full-vector law. This argument gives no calibration after choosing favorable subsets or analyses from outcomes.

Moving both flags independently with both sets of own totals fixed imposes a uniform product on the two assignment spaces. Both one-sided conditional laws then hold. Conversely if both laws hold on the same graph, within any supported pair of margins, one supported joint assignment forces its entire row and then its entire rectangle to be supported and equally probable by conditional uniformity. This uses the full Cartesian support allowed by the token rule. An interaction or additional selection constraint could invalidate it. The simultaneous tail assesses that stronger model and can be obtained by averaging a conditional **distribution** across opposite assignments before applying the observed threshold. It is not a test of the union.

## What the inventions show

All examples count labeled occurrences. Any invented graph below can place each edge in its own line at the same role on one page using non-forcing remainders. In the cycle and unequal examples each successive digit of L,R identifies a vertex on that side.

| Graph and flags | Right p | Left p | Simultaneous p |
|---|---:|---:|---:|
| Six parallel edges, Y=Q=111000 | 1/20 | 1/20 | 1/20 |
| Same margins, complementary flags | 1 | 1 | 1 |
| Eight left singletons, one right vertex, Y=Q=11110000 | 1/70 | 1 | 1/70 |
| Reverse that star | 1 | 1/70 | 1/70 |
| Cycle L=00112233, R=01122330, Y=Q=10101010 | 1/16 | 1/16 | 1/128 |
| L=000011122, R=011011012, Y=101001011, Q=111001000 | 3/10 | 1/6 | 47/180 |

In the star the singleton-side null permits the observed perfect relationship with certainty, even if the other vector is fixed deterministically. Simultaneous randomization would reject it. In the cycle there are 16 assignments per bank but only two common alternating assignments, giving 2/256. Two disjoint stars with opposite orientations can also give both tails 1/20 without any edge movable on both sides. A shared roster does not imply a shared source of evidence.

**Shared cause.** Use six parallel slots with a preassigned hidden state 111000. Draw the two flags independently given each slot state, each matching the state with probability .99. With probability at least .99¹² ≈ .8864 all match, giving both tails exactly .05. Neither flag has to cause the other.

**Selection.** Hold Y=111000 fixed, draw Q independently and fairly, and give each three-word line one of two unused final words according to whether its flags agree. Keeping only lines with the first annotation forces agreement. Conditional on keeping all six lines, the perfect-match result is certain even though the original Q law is uniform given its count. This event has probability 1/64 before selection. The example illustrates a conditional failure, not a claim of that unconditional rejection rate. A cut fixed by index alone cannot protect against information in the rest of the selected line.

[Reproduction](../tools/invented_two_sided_edges.py) with `python -I -B -S tools/invented_two_sided_edges.py` checked every pair of endpoint partitions through four edges, 24,057 margin cases and 59,268 labeled joint assignments. The polynomial laws matched direct enumeration, including averaged simultaneous distributions. Every fixed opposite vector satisfied the conditional size bound. Larger examples exercise nontrivial rejection, equality and competing rules. Additional tests cover strip round trips, repeated marks, gaps, unpaired words, pages and roles.

## What opportunity is still unknown?

Conditional on the [published strict-frame continuity](E1449_SOURCE_TABLE_LIMITS.md), a line with k words supplies floor(k/2) pre-exclusion pairs. Across L lines with B original junctions there are B+L words. The number of offers is between ceil(B/2) and floor((B+L)/2). At most the full-frame empty count can be lost.

| Reading | B / L | Before empties | After empties | Ceiling on right variable slots / vertices / groups |
|---|---:|---:|---:|---:|
| ZL | 5,000 / 682 | 2,500–2,841 | 2,495–2,841 | 420 / 94 / 16 |
| IT | 12,676 / 1,575 | 6,338–7,125 | 6,307–7,125 | 1,598 / 273 / 26 |

These bounds assume only the original eligibility plus disjoint selection and empty removal. They precede any additional veto. Restricting an E1109 vertex without merging classes can only decrease min(m,h,n−m,n−h), its overlap width. Thus a fixed vertex stays fixed and the right ceilings follow. At most 210 and 799 units of width follow from variable slots. A further joint arithmetic constraint comes from the [E1109 audit](../tools/audit_E1109.py), which summed **1,132 global support points** over four configurations. Each polynomial has consecutive positive support and the report specifies identical variable tables in EVA and STA per reading. Thus the two original widths sum to 1,132/2−2=564. At least 94 and 273 respectively are needed on the original rosters. The restricted IT width is therefore at most 470 and ZL at most 210, with sum at most 564. These are bounds on possible changes in a count, not independent sample sizes. No positive lower bound on either direction's movable evidence follows here. The mirror failure contains no saved support count. Do not substitute a different population.

## Missing evidence and gate

* A geometry-only ceiling would need eligible pair multiplicities and side degrees by exact page, remainder and role, with original empty and forced status accounted for. A bank with product C(n,floor(n/2)) below 20 cannot attain a .05 tail, even allowing favorable mark counts. Forced vertices contribute factor one. Clearing this count alone is insufficient.
* A given conditional distribution needs (n,m,h) per moving vertex and the product assumption. To assess **both** decisions prospectively, the two endpoint partitions on the same labeled edges, parallel multiplicities and own flag margins would allow enumeration of the feasible assignments under any explicitly specified joint generating law conditional on those margins. Recompute the opposite cue counts for each draw. Neither one-sided null alone supplies a unique power against an unspecified alternative. No alternative or effect size was selected here.
* Even counts can reveal outcomes. Exact remainders are derived from spelling, and forced statuses reveal flags. A singleton's own margin reveals its bit. With arbitrary vertex degrees and both margins, the graph can fix overlap outright. Publishing opposite-cue counts as well can expose complete allocations on sparse graphs. Conversely the parallel example shows that identical margins can permit either extreme. A future decision would need permission and advance disclosure analysis for any internal structural computation, with aggregate output vetted across all possible outcomes. No reader, extraction or data request here.

