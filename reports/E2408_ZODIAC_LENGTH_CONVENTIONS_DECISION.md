_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2408 | Counting caption length under alternative sign conventions

The 30-slot length obstruction depends on the units used to count a caption. On the same 92 agreed single-word captions in eight panels, the independent disk audit verified a 27-slot assignment under the most permissive documented parsing rule. Complete inverse v101 also admitted an assignment, with 28 slots. Literal EVA required 34 and FSG required 31. [Registration](../experiments/E2408_ZODIAC_LENGTH_CONVENTIONS.md) · Independent audit

Each caption needs a separate slot within its panel. Panels can omit entries and permute slots. The test permits all signs to collapse and asks only whether slot lengths fit. The checked lower bounds count unavoidable slots. The upper bounds come from verified assignments. Neither feasible interval establishes that its lower endpoint of 25 can be attained. The eight panels belong to two physical groups.

| Convention | Decision on 30 slots | Checked lower bound | Checked assignment size | Stop | Checkpoint | Nodes offered | Search attempted | Wildcard rows |
|---|---|---:|---:|---|---:|---:|---|---:|
| Mixed | Feasible | 25 | 27 | complete | 1 | 1,400 | Yes | 0 |
| Literal EVA | Excluded | 34 | 34 | bounds | 2 | 1,400 | No | 0 |
| STA, integrity replication only | Excluded | 32 | 32 | bounds | 3 | 1,400 | No | 0 |
| Complete inverse v101 | Feasible | 25 | 28 | complete | 4 | 1,400 | Yes | 0 |
| FSG | Excluded | 31 | 31 | bounds | 5 | 1,400 | No | 0 |

Mixed gives each caption its most favorable independent choice among the documented v101, FSG and E008 STA edges, literal fallback and the j option. The construction removes only the length obstruction. It does not establish consistent use of a convention or its historical use. A mixed exclusion would have applied only to the documented edge set. The separate position comparison remains closed.

All five checkpoints reached the full-budget pass after all five baselines were sealed. None remained at baseline only. The audit recorded no producer fault and no storage marker. The three processes exited successfully in registered order. Measured CPU seconds and peak working-set bytes were 0.6875 and 31,961,088 for custody, 0.0625 and 29,028,352 for the producer, and 0.015625 and 29,184,000 for audit. Each had 120 CPU seconds and 512 MiB. The 14 execution files occupy 12,874 bytes under the 20 MiB retained-artifact limit and each is below the 4 MiB limit. Custody resources · Producer resources · Audit resources

