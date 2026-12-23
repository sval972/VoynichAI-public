_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2424 · Do shared endings predict a new spelling?

**21 December 2026 · Retire this rule.** Giving extra weight to spellings that shared a known ending improved IT slightly over equal votes and hurt ZL. Both versions with votes lost to a forecast based on spelling alone. The apparent IT improvement reversed when a sheet with one eligible token was left out. Neither reading beat enough reassigned controls. No contextual proposal, confirmation or rating change.

## What was forecast

Take an intact interior word with at least five characters. Hide the last two, supply the beginning and specify that the complete spelling is new to the fitting vocabulary. The beginning itself must be familiar. Try every one of the 625 literal pairs except endings already seen with this beginning. The terms *base* and *ending* describe the division we made. No grammatical function is assumed.

The spelling-only forecast **F** learns how often each ending follows shorter and longer contexts up to three recent characters and a joint length, first-sign and last-two-sign context. It then rules out the known endings. Each other fitting base with the same final two signs can contribute one vote divided equally among its still-possible endings. The equal-vote forecast **p** gives F half the probability and those votes the other half. The proposed **q** doubles a donor's vote if it shares any known ending with the supplied base, keeping the same half for F. With no available donor both return F.


## The fixed decision

| Requirement or diagnostic | IT | ZL |
|---|---:|---:|
| **Gain q over p, required ≥+.001 bits/token** | **+.003596** | **−.003062** |
| q over F, required positive | −.042261 | −.069879 |
| Positive after every assessment sheet omission | 41/42 | 1/42 |
| Wins over original-size controls, required ≥95 | 32/99 | 85/99 |
| Wins over remaining-size controls, required ≥95 | 68/99 | 29/99 |
| Positive + negative contributions to q over p | +.034906 − .031310 | +.027318 − .030380 |
| Single sheet omission range | −.003777 to +.006067 | −.006692 to +.000068 |
| Gathering omission range | −.003232 to +.006600 | −.009068 to +.000476 |
| Positive after gathering omission | 14/15 | 1/15 |
| Central 95% fixed-fit sheet resampling range | −.010768 to +.023070 | −.017072 to +.010374 |
| Loss F / p / q, bits | 5.33324 / 5.37910 / 5.37550 | 4.96738 / 5.03420 / 5.03726 |
| First-choice credit F / p / q | 33.02% / 33.37% / 33.58% | 37.95% / 38.92% / 38.51% |

All requirements applied jointly in both readings. There were no tied control scores. First-choice ties received fractional credit. IT had none, ZL had one for F and two each for p and q. Only 17 of 42 sheet means were positive in either reading considered separately. The largest IT mean was +.305887 on one token. The largest ZL mean was +.145797 on five. A sheet retains its full weight even if sparsely represented. The 2,000 resamples keep training fixed. These ranges and reassignment counts cannot supply a significance test.

### Where probability was lost

When donors were available but none offered the actual ending, both p and q allocated exactly half the F probability there, costing one bit. That happened on **214 IT and 170 ZL tokens**, accounting for −.238410 and −.223483 bits per token with the full sheet weights. The 766 and 668 tokens actually offered by donors contributed +.196148 and +.153603 versus F. The remaining 31 in each reading had no donor and lost nothing. The average benefit where a donor could help did not cover those penalties.

This differs from the lack of overlap. The extra vote did nothing when no donor overlapped (70 IT, 73 ZL), when every donor overlapped (70, 98), or when their distributions agreed despite mixed flags (5, 4). Along with the 31 each without donors, these are the unchanged forecasts. Of the 835 and 663 changed forecasts, 144 and 92 still assigned the same mass to the recorded answer because donors never offered it. No case was removed on that basis.

### Diagnostics with the original fits

For each subset below, weights are recalculated within represented sheets. Common position means a matching address, line kind, slot, sheet, fold and split. It need not be the same word. Repetitions use the same base in the same fold. No subset can replace the decision.

| Diagnostic | IT tokens / sheets / gain over p | ZL tokens / sheets / gain over p |
|---|---:|---:|
| Original TRAIN | 628 / 32 / +.009800 | 541 / 32 / +.011470 |
| Common position | 603 / 40 / −.009171 | 603 / 40 / −.012163 |
| Strict row | 1,000 / 42 / +.003305 | 381 / 39 / −.016296 |
| Repeated base and fold | 456 / 37 / +.001791 | 379 / 40 / +.009629 |
| Single occurrence of base and fold | 555 / 39 / +.003983 | 490 / 38 / −.007502 |

### Admission and exposure


| Stage | IT | ZL |
|---|---:|---:|
| Outer / masked interior / short intact slots removed | 5,953 / 2,544 / 5,702 | 5,955 / 5,571 / 4,381 |
| Intact interior tokens of sufficient length | 11,524 | 10,269 |
| Whole spelling familiar / base unfamiliar | 9,037 / 1,476 | 8,127 / 1,273 |
| Eligible tokens / distinct spellings | 1,011 / 917 | 869 / 787 |
| Sum of distinct spellings per sheet (range) | 967 (1–98) | 827 (1–94) |
| Distinct bases / base-fold keys / repeated keys | 395 / 732 / 177 | 358 / 642 / 152 |
| Changed tokens / distinct bases / sheets | 835 / 351 / 41 | 663 / 288 / 41 |
| Candidate donor links removed as empty | 24,742 | 20,675 |
| Eligible links / with overlap | 22,453 / 8,942 | 19,104 / 8,079 |
| Changed bases movable at fixed original / remaining size | 191 / 328 | 158 / 275 |

Each link counts a donor once per distinct query and fold. The same donor can enter many predictions. The number of known endings removed per query ranged from 1 to 28 in IT and 1 to 25 in ZL. There was no supplied answer menu.

### What the controls could change

The two control families shuffle the original overlap flag separately within donor inventory size T or within remaining size A, using the same assignment for each occurrence of a query in a fold. Fixing both sizes would determine the flag exactly. Each entry below counts movement compared with q, over all 99 draws, including fixed cells in the denominator. A flipped flag is one donor changing status, counting both directions.

| Reading and size held | Movable links / keys | Flags flipped | Keys with flips | Keys changing forecast | Tokens changing forecast |
|---|---:|---:|---:|---:|---:|
| IT T | 3,538 / 291 | 1,082–1,216 | 245–271 | 245–270 | 318–350 |
| IT A | 16,272 / 565 | 5,112–5,394 | 513–536 | 471–500 | 638–698 |
| ZL T | 3,492 / 232 | 1,018–1,132 | 199–218 | 199–218 | 250–282 |
| ZL A | 13,861 / 464 | 4,492–4,678 | 423–446 | 382–411 | 511–555 |

The [full results](ending_transfer/result.json) retain all 198 relative scores per view and each omission. Donors can share a remaining distribution even when their flags switch.

## What remains possible

[Conditional sensitivity and bounds](ending_transfer/CHECKS.md). Even if q itself generated the answers, the full screen passed only 15/100 IT and 4/100 ZL simulations with independent draws. Sharing one draw for all uses of the same base and fold gave 5/100 and 3/100. The maximum possible probability mass moved by doubling is about 8.58%. This weak sensitivity precludes a broad exclusion.

In contrast, all 20 invented stocks with simple spelling classes and no grammar beat every member of both control families. None of 20 uniform stocks met both control ranks. A success could reflect shared spelling restrictions alone.


## Reproducible close

Admission 7a120a9abd, method eaa771ed92, forecasts and conditional checks sealed in aad16ba5dd before grading, sole comparison and [audit](ending_transfer/audit.json) b2e238d004, inventions and capacity ee8371c616. Independent calculations expanded all spelling contexts, enumerated tiny shuffles, rebuilt grades, checked movement, gains, top ties, omissions and the decision. One initial invented input lacked page metadata and was completed before intake. No change to the scientific rule.

