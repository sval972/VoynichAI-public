_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Do local spelling rules explain the width-103 dictionary?

**E2391 closes with the question unresolved in both unit conventions.** The three dictionaries that cover all 1,733 observed spellings miss some strings permitted by their local adjacent-sign rules. Another width-103 cover could still work. The alternative inventories we constructed preserve every adjacent-pair count but none yielded a proof that more than 103 entries per role are necessary.

| Agreed sign convention | Distinct strings permitted by the local rules | Width of the original inventory, E2389 | Certified interval for the largest width required by an exact-margin inventory | Verified dictionary sizes covering the entire graph, beginning / middle / end |
|---|---:|---:|---:|---:|
| Literal | 209,127 | 66–103 | **74–534** | 156 / 534 / 182 |
| Compound | 130,422 | 67–103 | **69–445** | 147 / 445 / 132 |

Every alternative has exactly 1,733 distinct types, the original number of types at each length, the same endpoint counts, and the same multiplicity of every adjacent pair at its position. Each lower bound proves that at least one such inventory needs that much capacity across all possible divisions of its words. Each upper bound comes from an exhibited dictionary covering every path through the local spelling graph, so it also covers every exact-margin alternative. The same intervals bound the minimum width for the full graph. Neither interval determines on which side of 103 the maximum lies.

### How far did the counterexamples get?

| Fixed seed | Literal types changed | Certified lower | Compound types changed | Certified lower |
|---|---:|---:|---:|---:|
| 239101 | 1,089 | 73 | 967 | 68 |
| 239102 | 1,070 | 74 | 973 | 67 |
| 239103 | 1,087 | 73 | 983 | 67 |
| 239104 | 1,066 | 72 | 952 | 69 |

The strongest alternatives would need a certified lower bound another 30 entries higher in literal units or 35 in compound units to exclude width 103. A higher lower bound than E2389's original lower bound does not establish which particular inventory is harder to cover. All ten proposals finished within the registered limits.

### Checks and decision


After release, a separate verifier reconstructed all margins and every minimum-charge inequality, counted the graph paths, and checked the coverage of the fixed-cut stocks. A dictionary-trie verifier also confirmed that the original stock sizes of 102/102/103 miss graph paths in each convention. Replay reproduced the result file byte for byte. [Released results](../results/E2391/result.json) · [Audit and proof digests](../results/E2391/audit.json)

To settle the question prospectively, one sufficient observation would be a width-103 dictionary covering the full graph, or a different 1,733-type inventory with the exact margins and a verified lower bound of at least 104. The four constructions provide existence bounds only. E2389's original bounds and E2390's predictive failure stand. These calculations assign no word divisions or readings.
