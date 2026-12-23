_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Could a recurring spelling change reveal an abbreviation?


## What is observable

Suppose an anonymous word has one symbol that could instead be written as two to four symbols. Keep everything on either side unchanged, including at least one symbol in total. The two retained pieces are a frame. One word ending can supply many distinct frames. Those frames need not belong to different linguistic families.

In an invented example, two different initial symbols each occur with either a single ending symbol or the same two-symbol ending. A third initial symbol occurs with the double ending elsewhere. Given the third initial followed by the single ending, the two other frames license just one longer spelling under this rule. It retains the initial and gives both missing symbols in order. In one history the scribe compressed a fixed ending. In another the same three stems occur with two ordinary grammatical endings and no abbreviation. Every observable token, repeat and order can be identical. Even a unique written alternative does not identify which history occurred.

The [invented checks](../tools/h003_fit_frames_check.py) retain both possible sites in the two-identical-symbol to three-identical-symbol case. Repeating a lone supporting frame fifteen times still gives one frame. Missing evidence gives no option, and two supported alternatives leave a choice. A bijection preserves flank equality, lengths, and counts, so it carries the entire set of explanations along with it. All 720 permutations of the six-symbol example agreed. Exhaustive checks covered 15,876 ordered short-word pairs, plus 305 independent group-removal calculations.

## What the archive permits


The [freeze](../experiments/H003_WRITTEN_FRAME_CAPACITY.md) and [custodian](../tools/h003_fit_frames.py) were committed at `1c56943e9a` before counting. The existing fitting-only receipt and the exact group complement were reproduced. The two genuine containers combine folds. Custody checked whole-file hashes before and after, sought group headers and parsed only allowlisted word arrays. It aligned 1,954 Latin and 2,722 French fitting runs by group, run order and token position. An invented unreadable excluded row verified the skip. No held word arrays were decoded, no held answers joined and no new source was opened. The anonymous handles preserve literal code points, including separate combining characters.

The written relation index receives only written types and their groups. The separate counting step asks which **editorial answers** can meet the requirements, giving it information unavailable to any future reader. The answer must also be written unchanged elsewhere outside the query group. Two different frames other than the query frame must each show the same replacement in both a short and a long written word outside that group. The two spellings may occur in different groups. No editor label defines a supporting relation. Each pair must have a unique site. An ambiguous site is different from multiple possible longer words for one query.

| Fitting-only opportunity | Fontenay | BnF |
|---|---:|---:|
| Word occurrences | 9,420 | 10,103 |
| Editorial spelling differs | 4,039 | 1,787 |
| Permitted single replacement | 1,816 | 1,225 |
| Unique site / multiple sites given this particular answer | 1,816 / 0 | 1,225 / 0 |
| Answer independently written unchanged in another group | 723 | 623 |
| Also supported by two other frames | 496 | 422 |
| Groups with supported occurrences | 20/20 | 6/6 |
| Distinct short / full spellings | 142 / 137 | 115 / 108 |
| Distinct short–full pairs / group–short pairs | 142 / 341 | 115 / 175 |
| Distinct frames / local rules | 136 / 22 | 111 / 18 |
| Largest input type / largest rule / largest group, in occurrences | 34 / 131 / 113 | 70 / 114 / 136 |

Allowing ambiguous support pairs and then ambiguous query routes added zero opportunities. This says nothing about how many rival expansions a blind reader might find. One rule alone contributes 26.4% of supported Latin occurrences and 27.0% of French ones. In French one short form contributes 70 of 422. Leaving each group out of the entire calculation gives ceilings of 11.05–12.28% in Latin and 18.96–20.44% in French. All counts

## Closest previous tests

I found earlier uses of the same local rewrite, but no earlier measurement with these combined information restrictions and support exclusions.

| Earlier evidence | Information supplied and actual coverage |
|---|---|
| [E2036](E2036_HISTORICAL_REPLACEMENT_IDENTITY_REPORT.md), [E2039](E2039_HISTORICAL_REPLACEMENT_EXTENT_REPORT.md) | Of 558 local replacement pairs, 131 shared an editorial expansion. Comparing short forms with supplied answers localized 9,231 one-to-two sites. |
| [E2047](E2047_FIXED_MARKER_INVENTORY_REPORT.md), [E2048](E2048_BLIND_SITE_TRANSFER_REPORT.md) | Native edge and supplied-relation site tests used 30,633 ZL and 220,169 IT opportunities. There was no independently graded missing string. |
| [E2050](E2050_SEPARATE_WORD_SITE_REPORT.md) | Of 9,231 marked queries, 4,031 had local longer relatives and 1,123 a literal answer match. The primary site comparison withheld literal matches. |
| [E2168](E2168_HELD_ABBREVIATION_CONTEXT_REPORT.md), [E2198](E2198_HISTORICAL_SPAN_EXPANSION_REPORT.md), [E2256](E2256_EXPANSION_ENDPOINT_CODES_REPORT.md) | The first supplied candidate readings for 553 occurrences of ten forms. The second compared written and expanded stream predictability at 9,426 unfamiliar positions. The third had 39 positive pairs sharing one expanded spelling. |
| [E2362](E2362_BAR_TRANSFER_DECISION.md) | The supplied bar and site allowed 707 unfamiliar forms. Context recovered 340/636 and 11/71, behind position in both. The grade was editorial. |
| [New-stem pilot](NEW_STEM_EXPANSION_PILOT_DECISION.md) and [protocol](../experiments/NEW_STEM_REWRITE_HISTORICAL_PILOT.md) | Closest antecedent. Unpaired written evidence already supported the same rewrite search with grouped units and a minimum three-unit input. It supplied **three** longer alternatives per query. One verified family per collection, both genuine calls abstained. |
| [Phase 1](PHASE1_PRODUCTIVE_EXPANSION_FEASIBILITY.md) and [modal-mark practice](MARK_IDENTITY_FIT_DECISION.md) | Aligned fitting answers defined marks and replacements. The first made 191 Latin and zero French proposals on unfamiliar skeletons, with correctness sealed. Modal practice used 1,059 and 616 fitting sites and failed the Latin gain over copy. Neither failure bounds a search over naturally written unpaired words. |

## Is there a different answer source?

**Yes for a documented scribal comparison, with an independence limitation.** The published [Psalm 101 comparison](PSAUTIER_LINE_FINAL_VARIANTS.md) identifies verse 28, word 9 in two manuscripts. Douai 182 has a line-final abbreviation at `zone-w_PsautierIMS-05-10_312`. Paris BnF latin 765 independently writes the full word inside its line at `zone-w_PsautierIMS2-01-02_678`. This supplies a separate ink witness, beyond the editor's restoration. No reading of either token was needed here.

The earlier 255 even-verse position switches include 50 with only the final word abbreviated and 13 with only the interior word abbreviated. These 63 contrasts reuse copies and addresses. They are not 63 independent words or confirmed examples of the present one-to-two-through-four edit. [Admission](PSALTER_FINAL_AND_LOCAL_BUDGET_RULES.md) used numbered verse and word rank plus agreement of the entire normalized **expanded** sequence, including the answer. [The metadata record](PSAUTIER_RECIPROCAL_ROOM_INVENTORY.md) documents editorial alignments and separately linked physical zones. Thus the historical correspondence is documented independently of a proposed decoder, but no released count establishes alignment with the focal answer hidden. The [address-only control](PSALTER_ADDRESS_DISK_DECISION.md) found only 61 of 98 triple-verses equal in expanded wording. An answer-blind check would need a correspondence anchored independently of the withheld word and a separately verified full written form. No such unrestricted grade roster is established here.


## Each fitting group in turn

Numbers are local anonymous group ordinals. The first count uses the named group only as queries. The second removes it entirely, including its evidence for all remaining queries. Each denominator counts changed occurrences. There is no accuracy estimate in this table.

| Group | Own possible / changed | Remaining possible / changed | Ceiling | Remaining groups with support | Rules |
|---|---:|---:|---:|---:|---:|
| Latin 1 | 27/185 | 467/3854 | 12.12% | 19 | 22 |
| Latin 2 | 12/61 | 468/3978 | 11.76% | 19 | 22 |
| Latin 3 | 43/301 | 430/3738 | 11.50% | 19 | 19 |
| Latin 4 | 4/35 | 491/4004 | 12.26% | 19 | 22 |
| Latin 5 | 17/158 | 429/3881 | 11.05% | 19 | 21 |
| Latin 6 | 42/454 | 426/3585 | 11.88% | 19 | 22 |
| Latin 7 | 4/54 | 484/3985 | 12.15% | 19 | 21 |
| Latin 8 | 42/256 | 437/3783 | 11.55% | 19 | 22 |
| Latin 9 | 20/213 | 456/3826 | 11.92% | 19 | 21 |
| Latin 10 | 67/489 | 396/3550 | 11.15% | 19 | 20 |
| Latin 11 | 42/358 | 445/3681 | 12.09% | 19 | 21 |
| Latin 12 | 113/1001 | 345/3038 | 11.36% | 19 | 15 |
| Latin 13 | 9/49 | 487/3990 | 12.21% | 19 | 22 |
| Latin 14 | 5/39 | 491/4000 | 12.28% | 19 | 22 |
| Latin 15 | 15/84 | 481/3955 | 12.16% | 19 | 22 |
| Latin 16 | 5/57 | 480/3982 | 12.05% | 19 | 22 |
| Latin 17 | 13/74 | 458/3965 | 11.55% | 19 | 20 |
| Latin 18 | 7/85 | 478/3954 | 12.09% | 19 | 22 |
| Latin 19 | 4/36 | 484/4003 | 12.09% | 19 | 21 |
| Latin 20 | 5/50 | 485/3989 | 12.16% | 19 | 22 |
| French 1 | 37/169 | 330/1618 | 20.40% | 5 | 15 |
| French 2 | 48/182 | 328/1605 | 20.44% | 5 | 16 |
| French 3 | 118/287 | 292/1500 | 19.47% | 5 | 17 |
| French 4 | 22/88 | 344/1699 | 20.25% | 5 | 15 |
| French 5 | 136/693 | 223/1094 | 20.38% | 5 | 12 |
| French 6 | 61/368 | 269/1419 | 18.96% | 5 | 14 |

