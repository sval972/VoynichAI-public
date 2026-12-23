_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can two matching word pairs locate a different middle word on another sheet?

**15 December 2026 · Hold the correspondence route.** The published results establish no qualifying case. They do not establish that the count is zero. A distinct parchment sheet, a different numbered leaf, an agreed location in two transcriptions and a genuinely corresponding word are four separate requirements.

For this check a window is five uninterrupted words inside one line. The consecutive two on the left and two on the right must agree in order between the two locations in each reading. Each center must be uniquely located with its content hidden. The shorter and longer center must differ, with the direction agreeing in both readings. The narrower H003 edit replaces one literal unit by two to four at a unique site and retains at least one other unit. One pair of five-word windows is one comparison, counted once without direction. No reading or window may supply another independent observation of the same physical event.

## Exact results with a different scope

- [E2294](E2294_WHOLE_LINE_RECURRENCE_REPORT.md) exhaustively tested 118,494 unordered cross-group pairs of 501 retained TRAIN line tails in 38 folio groups. Zero whole-tail matches in each reading. Each tail omitted its first word, and all three readings had to pass the length and diversity filters. The [cutoff](../experiments/E2294_WHOLE_LINE_RECURRENCE.md) for unit edit distance after removing spaces was floor(3L/20) for longer length L. **Consequently**, on those tails only, if everything else in a reading is identical, a one-code-point to two- or three-code-point replacement costs at most three edits and is excluded at L ≥ 20. A one-to-four replacement costs at most four and is excluded at L ≥ 27. This includes a five-word window exhausting both retained tails. At 20–26 characters the four-cost bound alone cannot decide. Different surroundings or units defeat the inference.
- [E2295](E2295_PHRASE_EDGE_REWIRING_REPORT.md) found no cross-group triples of three distinct words in either EVA reading on those tails. On the larger individual rosters it counted 12 matching IT occurrence pairs and zero ZL. **None** of the three internal triples of a five-word template with a changed center has to repeat. Each contains that center. Thus even zero triples allows a perfect four-flank match.
- [E2297](E2297_ROTATING_PHRASE_CODE_REPORT.md) counted **353 IT and 327 ZL** matching adjacent-word occurrence pairs on that 501-line roster. The [direct count](../src/statistics/rotating_phrase_code.py) requires three distinct words for triples, with no such restriction for pairs. Each qualifying comparison consumes two different pair matches per reading. For cases with no word reuse there are at most min(floor(353/2), floor(327/2)) = 163 before checking address intersection. This is **not** an estimate of 163 cases. Requiring no reused folio group lowers the ceiling to 19. Even if left and right texts are the same, the two positional pair matches differ. A count of overlapping five-word matches cannot generally be bounded by halving bigram matches.
- [E2302](E2302_RENAMED_PASSAGES_REPORT.md) tested the last six retained words of two consecutive lines under renaming. Only 31 IT and five ZL frames met its internal repetition screen. No cross-leaf match. [E1173](E1173_LOCAL_COMPOSITION_PHRASE_REPORT.md) counted repeated bigrams within a leaf. [E1396](E1396_JOINT_FLANK_RECURRENCE_REPORT.md) conditioned on the same center inside a group, with only eight informative IT and two ZL cells. [E1825](E1825_MIXED_PHRASE_RECURRENCE_REPORT.md) had no verified manuscript estimate. [E2279](E2279_CURRIER_FRAME_SWAP_REPORT.md) matched flanks inside words. None supplies the missing joint count.

## Physical ceilings under explicit rosters

| Prior universe | Rigorous interval for sheet-disjoint cases | Reason |
|---|---:|---|
| E2294/E2297 common TRAIN tails with distinct groups | 0–19 | 38 folio groups, potentially fewer sheets |
| Strict ordinary lines surviving [the E2359-based screens](SEPARATED_LINE_CAPACITY.md), allowing missing strata | 0–15 | At most 49 ZL lines. Of these, 28 shared herbal lines occupy 10 sheets. Even 21 other different sheets give at most 31 sheets |
| Same screens, known common strata only | 0–13 | 44 shared loci including the same 28. At most 10 + 16 sheets |
| Shared hand 1/A/herbal subset | 0–5 | 28 lines on 10 sheets. Only 21 have equal word counts |

The [sheet census](CONJUGATE_SHEET_SPLIT_FEASIBILITY.md) documents 15 TRAIN/VAL sheet crossings. Original split labels do not separate parchment. The [line-width comparison](LINE_WIDTH_DELETION_BENCHMARK.md) verifies 28 corresponding addresses, with no token identity guarantee. A stricter reserve, minimum window length, direction check, context uniqueness or reuse restriction can only decrease each upper bound within its own universe. These are different rosters. The common 501 tails do not bound all development material. Five cases in the herbal subset would require a perfect pairing of all ten sheets before any additional independence checks.

## Minimal missing measurement


For capacity only, count aligned windows, distinct undirected pairs, differing centers, consistent short/long direction, and unique-site H003 edits separately. Remove within-sheet and within-group pairs. Collapse reverse duplicates and parallel edges. Compute maximum matching on the remaining sheet graph, one edge per case. If excluding reused contexts, folio groups or other shared dependencies imposes additional conflicts, solve the corresponding set packing problem. Verify a feasible packing and an equal upper bound or give an interval. Return aggregate counts and unresolved losses only, without texts, locations, handles or reusable fingerprints. Selecting on an observed difference can assess capacity but cannot supply a blind grade. Even a structural match is vulnerable to [compensating edits](PSALM_FOCAL_BLIND_ALIGNMENT.md).

This is a specification of what is missing. No projection, roster join or new manuscript access was performed or authorized.
