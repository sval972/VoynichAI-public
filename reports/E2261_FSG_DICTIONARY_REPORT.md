# E2261 | A single spelling dictionary fails on the same lines in three readings

## Plain-language account

We asked whether the earlier dictionary limit depended on the two EVA transcriptions. Friedman's First Study Group recorded the manuscript in its own notation. On 647 physical lines present in all three readings, we kept each reading's word divisions and signs. Each written word could keep its spelling or be given one canonical spelling a single insertion or deletion away. Two locally related words counted as explained if they received the same canonical spelling.

Even when given all the answers to choose its dictionary, this rule must miss at least **77 of 354 pairs in ZL, 81 of 372 in IT and 86 of 392 in FSG**. These are proven minimum losses, not guesses about a particular dictionary. In every reading, dropping any one physical group still leaves a compulsory loss above 20%. A rule explaining 90% is therefore impossible across these three separately analyzed records of the same material.

Letting a spelling offer several labels, with one consistent choice in each local context, changes the result. The matched EVA readings can explain all their pairs. FSG has one line on which at least one pair must remain unexplained even with unlimited labels. For the best possible local coverage in each of the three readings, exactly four alternatives for some spelling are necessary and a maximum of four per spelling suffices. In FSG that ceiling is **391 of 392**. This gives a specific case where the choice of transcription changes the structure of the evidence.

## Verified scope

| Reading | Records / physical groups | Pairs / distinct edges | Compulsory losses / losses in a witnessed dictionary | Smallest compulsory share after a group omission |
|---|---:|---:|---:|---:|
| Matched ZL | 647 / 43 | 354 / 161 | 77 / 86 | 20.54% |
| Matched IT | 647 / 43 | 372 / 162 | 81 / 93 | 20.80% |
| Matched FSG | 647 / 43 | 392 / 172 | 86 / 103 | 20.23% |
| All eligible FSG | 1,685 / 45 | 1,045 / 381 | 261 / 337 | 24.00% |

The loss columns bound the best single-spelling dictionary. The exact optimized loss may lie between them. Different dictionaries were allowed in each reading and each omission. Source coverage included 1,862 TRAIN metadata rows for FG, of which 101 had nonregular or uncertain strings, 42 were outside the prose types, 20 outside the word-count range and 14 linked fragments. Thirty-two of the original 679 paired EVA lines lacked an eligible FG record. Another 1,038 FG lines were outside the matched set. No missing reading was treated as zero evidence.

The study used the First Study Group reading through Reeds/Guy and the interlinear conversion. These readings share the same manuscript and may share editorial history. Native codepoints need not be equivalent physical signs. The local labels do not identify dictionary headwords, a language, subject matter or a translation. The replicated exclusion is a verifiable **intermediate structural result**. Novelty against the primary literature, independent physical interpretation and a decipherment-level breakthrough remain unestablished.

## Checks and next action

Both independent regular-string parsers and edge counters produced the same selected-FG ledger (SHA256 def2c8827ba5125664f596269873c8b1740480f08cb42a79744202b5eca86875) and complete result (SHA256 e4ce7a0155cefc9c17128d39926d4a301f9eddc2f761993c127d7442a2b1d87e). Output-only verification re-enumerated the native edges, checked every charge and feasible loss, and independently enumerated all components certified exact in each full/omitted single-label problem. The producer and auditor took 4.2 and 3.9 seconds. Freeze c9dbbe61287240476abb72f368dcdff1b9d190f6.

The query returned TRAIN rows only. No original mixed-role transcription or SQLite-wide checksum pass was performed. The derivative supplies the FG source SHA, row contents and original source-line strings. This does not independently authenticate each row against the full original file. Both new role-limited connections, split and EVA archive admissions are closed. The next action is to locate the unique FSG contradiction from the new result, test how its occurrence graph differs at the same locus in EVA and assess whether that exact ink can be inspected under a fresh bounded protocol. Preserve any closed folio or failed location without substituting a different case.
