# The spelling rule transfers to additional IT lines, with too few unfamiliar targets

## Plain-language account

We applied the same spelling-change rule to a different set of manuscript lines, leaving its training examples and settings fixed. Where FSG had a one-character change that the IT reading did not, the rule predicted **190 of 312** complete target spellings. Hiding the changed FSG signs reduced this to 37. Whole-word lookup got 207 right. The sign-based prediction therefore carries to these other lines, but knowing previously seen words still accounts for much of the available accuracy.

Only **22** directed IT cases had a target FSG word absent from the fitting pages. The sign-aware rule got 17 right, versus two for the sign-blind rule, one for repeating the anchor and zero for lookup. The fixed minimum was 30. The separate ZL-only roster contained no discordant pair at all. The unfamiliar-word question remains open. The original and additional panels use different discordance definitions and overlapping physical groups; adding their denominators would not be the registered comparison.

## Coverage and verification

The IT-exclusive roster had 814 locations with both IT and FSG. There were 533 equal-count lines across 41 groups, with 281 lines refused for unequal counts. The ZL-exclusive roster had two equal-count lines across two groups. No missing reading was imputed. No evaluation line or other fitting line of its physical group taught the model.

| Reading and cases | Directed predictions | Sign-aware | Sign-blind | Copy anchor | Whole-word memory |
|---|---:|---:|---:|---:|---:|
| IT, all FSG substitutions | 716 | 570 | 273 | 18 | 557 |
| IT, FSG substitution absent in IT | 312 | 190 | 37 | 18 | 207 |
| IT, same discrepancy and unfamiliar target | 22 | 17 | 2 | 1 | 0 |
| ZL, all FSG substitutions | 8 | 8 | 4 | 0 | 8 |

The 312 discordant directions involved 121 target types across 31 contributing groups. In 100 cases sign-aware prediction and memory disagreed. Only the former was right in 23 and only memory in 40. The unseen subset covered 21 target types and 14 groups. These are outcomes about transcribing a word when its FSG spelling, the related FSG spelling and the latter's EVA reading are already supplied. No historical interpretation or new language evidence follows.

Producer and auditor agreed on every hashed output and the complete disposition ledger. Summary SHA256 1a9f59cf1519c7f3b6983a58371d3be3c94d0f7e21c253316ee9f94576de2d8d. Freeze 81bd2f6b2fef9af08ec45847cc0ad47b8ae9b98f. All six scoped input admissions closed. This ends the expansion of the cross-notation spelling test. [Frozen protocol](../experiments/E2267_EXCLUSIVE_RANK_TRANSFER.md)

Next test a different external constraint available on TRAIN: which recto and verso actually belong to the same physical leaf. Determine whether whole-word vocabulary can recover that pairing even among nearby leaves with the same recorded hand, illustration class and Currier category, and beyond the information in word endings and lengths. The original image exception is separate and pending.
