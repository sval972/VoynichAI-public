# Can the locality comparison tell the direction of an effect?

## Plain-language account

We built three collections with the same size as the manuscript training cohort. In one, each physical group used internally consistent spellings. In another, conflicting spellings deliberately clustered in the same group. The third contained no conflicts anywhere. The test identified both directions and withheld a claim on the neutral collection. Each comparison kept record sizes and related-pair opportunities matched across 199 rearrangements. Only the registered next study uses manuscript training records.

| Constructed case | Recovered result | Actual losses / median rearranged losses / total pairs (ZL and IT agree) |
|---|---|---:|
| coherent | PHYSICAL_GROUPS_MORE_CONSISTENT | 0 / 119 / 679 |
| clustered | PHYSICAL_CONFLICT_CONCENTRATION | 215 / 2 / 679 |
| neutral | UNRESOLVED_LOCALITY | 0 / 0 / 679 |

Both independent calculations and the emitted-record checker agreed exactly on all 200 allocations in each scenario. Exact search was checked separately against enumeration of canonical images and exhaustive edge subsets. Eighteen focused tests passed. All three experiments used two invented source reads each and a new derived-table reconstruction, with zero native or protected reads. Largest observed phase 3.02 seconds; largest sampled working set 42,807,296 bytes.
