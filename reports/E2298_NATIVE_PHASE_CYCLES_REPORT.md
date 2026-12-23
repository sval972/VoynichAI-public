# The word positions contradict every nontrivial rotation of disjoint dictionaries

## Plain-language account

Suppose a writer switched to the next dictionary after every word, and a written word belonged to just one dictionary. Repeated occurrences of the same written word must then land at the same point in the rotation. We allowed every line to start anywhere in the cycle and every physical group to choose its own dictionaries and cycle length. We also removed every word repeated within its own line, so an immediate double word could not decide the test.

Across the three individual readings, at least **3.0% to 4.2% of the remaining word occurrences** must break this rule. For a stricter comparison, a word was treated as repeated only when its spelling recurred in all three readings at the corresponding rank. Even there, **at least 71 of 3,011 occurrences (2.36%)** must be exceptions, distributed over 12 physical groups. Removing any single group leaves a floor of at least 2.10%. This is a necessary constraint for every period of two or more. It uses no proposed language or plaintext.

## Occurrence bounds

| Reading | Interline-only occurrences | Groups individually forcing exceptions | Minimum for every period | Exceptions in an explicit two-phase assignment | Minimum percentage after one group omitted |
|---|---:|---:|---:|---:|---:|
| FSG | 12,244 | 40 / 45 | 509 (4.16%) | 1,436 (11.73%) | 4.02% |
| ZL | 4,651 | 18 / 43 | 141 (3.03%) | 356 (7.65%) | 2.83% |
| IT | 11,756 | 30 / 45 | 499 (4.24%) | 1,412 (12.01%) | 4.12% |
| Same ranks and unanimous word identities | 3,011 | 12 / 43 | 71 (2.36%) | 164 (5.45%) | 2.10% |

Including within-line repeated words raises the guaranteed floors to 786/13,228 FSG, 237/4,989 ZL, 756/12,665 IT, and 132/3,269 on the common rank panel. The two-phase assignments are attainable examples. The gap between necessary and attainable counts remains open. The proofs use disjoint sets of token constraints, so one failed occurrence cannot pay for several certificates. They do not uniquely identify which occurrences are exceptional.

This is a reproducible, source-independent exclusion of a deterministic word-level mechanism on these recordings. A writing rule that advances by characters, changes state according to content, permits overlap between dictionaries or uses different word boundaries can evade the assumptions. A missing word boundary can affect several downstream ranks, so the occurrence floors are not counts of physical spacing errors.

## Verification and next question

The auditor rebuilt each certificate and the complete group constraint system using a different integer-potential algorithm, checked disjointness and verified every displayed two-phase assignment. [Protocol](../experiments/E2298_NATIVE_PHASE_CYCLES.md), freeze `7dfba800334777005fa76812231c8bead2933b7c`. The [summary](../results/E2298/producer_summary.json) SHA256 is `64cfc296f0e4f5d63815ad7908bd2918f98f23c1d757d1212e0b228002214f60`. Each of four TRAIN inputs was admitted once per phase. The earlier invented-input setup failure remains recorded.

Next remove the cyclic schedule assumption altogether. If a word belongs to one dictionary and deterministically chooses the next dictionary, every observed successor of that word must belong to the same next dictionary. Test how often independent lines or leaf groups force two consecutive *different* words to belong to the same dictionary even under this more permissive rule. That directly addresses whether switching can remain frequent without a preset cycle.
