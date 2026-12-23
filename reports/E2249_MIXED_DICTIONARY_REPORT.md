# Choosing a favorable reading at every record still forces 87 spelling conflicts

## Plain-language account

We let each of 679 training records use whichever of the two transcriptions best helped a proposed spelling dictionary. We also let the dictionary pick a canonical spelling for every written word. A word could keep its spelling or gain or lose one letter. Even with both freedoms, at least 87 nearby spelling pairs must have different canonical forms. A saved dictionary and a concrete choice of readings attain exactly 87 conflicts. The minimum **count** is therefore known exactly.

The number of pairs changes when a reading changes. Across all choices the best possible percentage of pairs that the dictionary can explain is between **77.69% and 78.36%**. Every physical-group omission also ruled out 90%. A related word-network pattern can therefore be real even though this particular normalization rule cannot explain all the links. It gives no word a known meaning. The next useful control is a readable historical text with enough annotated headwords to determine whether the same limitation arises among demonstrably related words.

## Certificate

The two readings yield different weighted pair tables at 47 of the 679 records. Other spelling or word-order differences can be invisible to this observable. Across the records, 353 weighted pairs at 157 distinct edges in 36 physical groups are guaranteed for every complete-record selection. Even the exact best dictionary on just these guaranteed pairs incurs 87 losses. No complete-record selection has more than 402 pairs (the minimum possible total is 359). Thus all selections and dictionaries have a loss fraction of at least 87/402 = 21.64%. An explicit pooled-data dictionary with 652 ZL and 27 IT record choices loses 87/390 = 22.31%. These distinct denominators explain the small remaining gap for the optimal percentage.

| Dictionary optimized on | Exact fit loss / fit pairs | Attainable loss / pairs after choosing favorable complete records |
|---|---:|---:|
| Guaranteed edges | 87/353 | 90/377 |
| Pure ZL | 92/371 | 88/383 |
| Pure IT | 96/390 | 89/386 |
| Combined weights from both options | 188/761 | 87/390 |

The last fit pool double-counts alternatives only while constructing a candidate. Evaluation selects exactly one alternative per record. Each dictionary holds fixed across all selected physical groups. Every returned choice has zero total residual in the fractional optimization check. Exact pure-reading optima establish that E2246's explicit assignments attained the exact pure-reading maximum coverage: 279/371 in ZL and 294/390 in IT. These are the lower ends of E2246's earlier coverage brackets.

On 43 completely recomputed group omissions the universal lower loss ranged from 20.24% (68/336 without f108) to 22.03% (87/395 without f95). The separately attained loss fraction ranged from 20.80% to 22.72%. No claimed probability distribution over these choices. The guarantee concerns weighted occurrence pairs by type and record on these two EVA character readings. It does not match individual strokes, resolve shared transcription errors or cover an alternative alphabet.

## Verification

Frozen commit e3d7a7b249955eb1076716111a84ed823f7ce19d. Producer, auditor and new-projection checker returned SHA256 e1cff35d5cf73a9361e5d0681715ca8ece80a8c259bd916a76d2385ac37ed82b. Their times were 11.71, 12.99 and 10.91 seconds. Results preserve both edge ledgers, full and omission support, global assignments, candidate masks and fractional checks. Two parent TRAIN admissions and two split decodes closed; checker used the new derived edge and role copies. No protected or external access. The result strengthens a narrow, falsifiable structural limit. The broader historical cause, independent novelty and semantic reading remain unestablished.
