_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2400 decision. Retaining half the observed signs in strict rotations costs more than 10% in exceptions

Even with unlimited unseen partners, half the agreed writing cannot follow fixed sign cycles with exceptions at 1% of the original sign count. The independently checked lower bounds also exceed the 5% and 10% sensitivity budgets. In the literal reading at least **3,541 of 25,095 signs (14.11%)** must be set aside. In the compound reading at least **3,988 of 22,438 units (17.77%)** must be set aside. Real constructions reach the half target with more exceptions. The exact minima remain between the bounds below.

## How much room remains between proof and construction?

Each interval bounds the smallest number of deletions sufficient to leave at least half of the **original** signs in non-singleton cycles. The lower endpoint comes from a certificate that applies to every allowed assignment. The upper endpoint comes from a complete set of cycles, phases and charged positions that the independent checker replayed. “Visible” requires partners to occur in the observed alphabet. “Permissive” also allows any number of never-observed partners.

| Agreed reading | Partner scope | Original signs / half target | Direct certified interval | Interval after scope inclusion | Retained by the construction giving the final upper bound |
|---|---|---:|---:|---:|---:|
| Literal | Visible | 25,095 / 12,548 | 3,517–4,252 | **3,541–4,252** | 13,159 |
| Literal | Permissive | 25,095 / 12,548 | 3,541–4,251 | **3,541–4,251** | 13,160 |
| Compound | Visible | 22,438 / 11,219 | 3,985–5,349 | **3,988–5,349** | 12,207 |
| Compound | Permissive | 22,438 / 11,219 | 3,988–5,361 | **3,988–5,349** | 12,207 |

The permissive lower bound also holds for the smaller visible-only search. Conversely, the visible compound construction is available in the permissive model and improves its direct upper by 12. The permissive model's own construction retained 11,683 at cost 5,361. Each transfer was checked on identical source and target bytes within a representation. The two conventions represent the same words in different units.

| Reading | Primary 1% allowance | 5% sensitivity | 10% sensitivity | Decision in both partner scopes |
|---|---:|---:|---:|---|
| Literal | 250 | 1,254 | 2,509 | Excluded at all three budgets |
| Compound | 224 | 1,121 | 2,243 | Excluded at all three budgets |

## What the comparison establishes

These 4,718 words occupy 737 jointly certain stretches on 637 lines across 25 development sheets. IT and ZL each contribute the same 25,095 literal or 22,438 compound units by the enrollment rule. Their shared lineage and identical input preclude counting them twice. Space allows a cycle to continue. Every class gets a free starting phase at each existing barrier. An exceptional occurrence costs one original position and neither advances nor resets its class. Unassigned signs are free and contribute nothing toward half. The search permits as many disjoint classes as the alphabet supports. [Registered methods](../experiments/E2400_CYCLIC_EXCEPTION_COST.md)

Every larger cycle restricts to disjoint pairs, or to pairs and one triple, while preserving the order of retained members. The independent auditor checked every option's cost and retention inequality: 2,470 and 2,490 options for literal visible and permissive, and 4,900 and 4,925 for compound visible and permissive. It also checked the upper witnesses position by position. The lower bounds exclude sparse exceptions under this intervention. The constructions show what is possible after larger deletions. They do not identify actual scribal errors or a plaintext key. Repeated copying can itself generate exactly cycling sequences. Missing writing and alternative unit boundaries require a separate denominator. [External controls](CYCLIC_EXCEPTION_COST_FEASIBILITY.md) · [Missing-interval proof](CYCLIC_MISSING_INTERVAL_BOUND.md)

## Review and replay


| Replay | SHA-256 of charged physical transcription offsets |
|---|---|
| Literal visible | `817f1b5f9992695aae4bbaa88efd6024a8c7630037ea2b20ba6c8991ffffd2be` |
| Literal permissive | `e94fddf454215a1ef91d9cb4762b42b5d610280f168db6a914669e2110b0e330` |
| Compound visible | `0c20c6b45180e02114e3e52528bada9d7cecc03546be747461887f25f5e90768` |
| Compound permissive, direct witness | `a90138eaff677c44f3768a51f067c8d196ce10a39c2042ce6fba8e4eb0378061` |

The transferred compound upper uses the visible witness with SHA-256 `47c0e44f8eb1bbeb5b993ee922e91343b948e6250aedd756a7b6fa8af98d05ca` and the compound visible offsets above. Each offset specifies the line, word rank and half-open literal interval. They locate the construction in the transcripts. E2400 is closed at the registered budgets.
