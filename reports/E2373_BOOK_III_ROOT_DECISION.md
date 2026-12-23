_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2373 decision, 27 November 2026

**Development verdict. The fifteen herbal leaves exceed the specified Book III dictionary.** Across 836 word occurrences on which IT and ZL agree, the 448 distinct spellings need at least 230 beginnings under the compound-glyph reading and 251 under raw EVA. The historical allowance was 193. Even granting 17 erroneous occurrences, the compound reading still needs at least 213 beginnings. Every single-leaf omission also cleared its threshold. Removing f17 came closest, exceeding 193 by just two.

**What was tested.** Trithemius's Book III provides a known example of hiding a message in a table of carrier words. A scribe can choose any row or column and give its beginnings arbitrary consistent names. The test asks how many beginnings are necessary if each written word consists of one such beginning plus zero, one or two ending units. Counting the least number that covers each historical column separately gives 169. Granting the absent column 24 further beginnings gives 193. Actual carrier words can be shorter or longer in other writing systems. No plaintext or row meaning was sought. [Frozen methods](../experiments/E2373_BOOK_III_R02.md)


**Audit.** The production result includes a covering set of beginnings and an equally large set of words that each require a different beginning. An independent dynamic program checked all 32 exact minima, both witness certificates, eligibility, denominators, error allowances and the decision. The target file SHA-256 is `e29f2cae6fbe4ab753bc524ce9e891d3adf68f6104c610bef4a0084bc2bf1e46`. The offline packet imports only the exact solver from tree_solver.py. Its legacy r01 verification routine was unused. Result and certificates | Independent audit

**How to read the numbers.** T is the agreed occurrence count. The allowance b is T/50 rounded up. K is the exact required beginnings. Absorbable errors means K minus 194, the largest count still guaranteeing strict exclusion under the isolated-error bound. Margin means K minus b minus 193. The compound reading has the smaller margin in every row. The omissions show how sensitive the same sample is to particular leaves.

| Omitted leaf | T | Types | b | Raw K | Compound K | Raw absorbable | Compound absorbable | Raw margin | Compound margin |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| full | 836 | 448 | 17 | 251 | 230 | 57 | 36 | 41 | 20 |
| f4 | 809 | 439 | 17 | 247 | 226 | 53 | 32 | 37 | 16 |
| f7 | 808 | 437 | 17 | 244 | 224 | 50 | 30 | 34 | 14 |
| f13 | 802 | 433 | 17 | 245 | 224 | 51 | 30 | 35 | 14 |
| f17 | 712 | 391 | 15 | 226 | 210 | 32 | 16 | 18 | 2 |
| f19 | 745 | 418 | 15 | 237 | 218 | 43 | 24 | 29 | 10 |
| f21 | 782 | 429 | 16 | 238 | 217 | 44 | 23 | 29 | 8 |
| f25 | 791 | 433 | 16 | 241 | 223 | 47 | 29 | 32 | 14 |
| f30 | 779 | 419 | 16 | 233 | 213 | 39 | 19 | 24 | 4 |
| f37 | 777 | 425 | 16 | 239 | 220 | 45 | 26 | 30 | 11 |
| f44 | 773 | 422 | 16 | 241 | 221 | 47 | 27 | 32 | 12 |
| f45 | 764 | 415 | 16 | 238 | 218 | 44 | 24 | 29 | 9 |
| f47 | 787 | 432 | 16 | 248 | 227 | 54 | 33 | 39 | 18 |
| f49 | 789 | 426 | 16 | 240 | 221 | 46 | 27 | 31 | 12 |
| f51 | 782 | 418 | 16 | 237 | 214 | 43 | 20 | 28 | 5 |
| f52 | 804 | 435 | 17 | 243 | 222 | 49 | 28 | 33 | 12 |

**Scope and next decision.** This closes the fixed-capacity, two-ending-unit claim on previously used Hand 1 herbal development material. At f17 omission, 17 isolated erroneous occurrences could erase the guarantee; 15 were allowed. The two-percent allowance is a sensitivity convention. No independently measured limit on shared IT/ZL errors exists. Systematic merged or split signs, coarser writing units, variable beginnings, longer endings, a larger inventory or a different historical table could change the conclusion. The historical print checks covered twelve selected columns of one edition; they leave the global source budget conditional on the remaining published transcription. This result supplies no language identification, reading or inference about a different hand. The four broad hypothesis ratings retain their previous values.

The next eligible question tests Averyanov's published workshop table restriction. It concerns which written strings can coexist on one line after allowing the documented spelling variation. Its nine validation leaves are disjoint from these fifteen. A four-unit Pliny passage proves that even a short line can distinguish the mechanisms. The remaining decision is whether controls discriminate at the natural table weights before approaching any manuscript outcome. [Admission evidence](../literature/notes/WORKSHOP_DIALECT_ADMISSION_2026-11-26.md)
