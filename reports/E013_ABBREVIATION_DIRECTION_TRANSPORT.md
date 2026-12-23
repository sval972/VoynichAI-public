_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# What changes when editors expand abbreviations?


| Collection | Eligible paired tokens (changed) | Eligible word edges | Within-word conditional entropy, diplomatic → expanded, bits | Word-edge mutual information, diplomatic → expanded, bits |
|---|---:|---:|---:|---:|
| Fontenay, 104 charters in 40 dossier groups | 18,828 (7,949) | 14,874 | 3.50770 → 3.23093 | 0.30735 → 0.20133 |

The custodian used the licensed paired readings in the TEI, preserved unchanged tokens, and broke the sequences at editorial or physical boundaries and exclusions. A separate scorer received six opaque paired sequences, called the side lower on both measures, and committed every call before receiving the key. Group membership stayed together in the ordering. The capped prefix of the French material covers part of one manuscript. The original E013 estimate used 59,158 tokens and showed decreases of 0.247 and 0.028 bits respectively. [Frozen design](../experiments/ROOT_AND_ABBREVIATION_HISTORICAL_CONTROLS.md) · [Fontenay edition, CC BY 4.0](https://zenodo.org/records/6507963) · [French edition v20, CC BY 4.0](https://zenodo.org/records/12608781)

| Control | Fontenay | BnF français 24432 |
|---|---|---|
| Two identical readings | Abstained | Abstained |
| Expanded vs artificial edits matched at the eligible abbreviation sites | Called the unmodified side expanded, differences −0.63380 and −0.04509 bits | Called the unmodified side expanded, differences −0.38168 and −0.05755 bits |

The sham preserved token lengths relative to the diplomatic reading and placed the artificial alterations at its edited sites. Two unavoidable Latin shams reproduced the actual diplomatic deletion. The other changed shams differed from the edited spelling. Both shams elicited a false attribution if the call is used as a test for an authentic abbreviation process.

**Sensitivity.** The minimum was 100 multiword runs and 1,000 word edges. The full panels contain 3,249 and 4,586 multiword runs. Both 1,000-token prefixes were too short on edges. At budgets of 5,000, 10,000 and up to 20,000 tokens the true and sham calls each recurred. The direction also survived all eight thinnings to equalize within-word pair counts, starting from 80,364 versus 90,509 pairs in Latin and 63,961 versus 68,604 in French. Only three Latin and six French groups had enough material for standalone calls. All nine selected the expanded side on both genuine and sham comparisons. Reused texts and subsamples provide sensitivity checks.

**Decision.** The historical paired direction transported to both collections. Its failure on both matched shams closes its use here for identifying scribal abbreviation from a single Voynich witness. E2359 stays closed. Original blind calls · Graded counts, source digests and family sensitivity
