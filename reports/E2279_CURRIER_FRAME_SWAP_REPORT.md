# Spelling preferences distinguish Currier styles even when the rest of the word is identical

## Plain-language account

Take two words from different leaves, one in Currier A and one in Currier B. Suppose their lengths, line roles and every sign except one are identical. Supply both missing signs, but hide which one goes in which word. If the styles merely use different frequencies of the surrounding spellings, both assignments have equal odds.

A rule learned from **different word frames on other physical leaves** chose the correct assignment 67.3% of the time in ZL, 67.8% in IT and 70.8% in FSG. It also assigned better probabilities than equal odds in all three. The pooled result survived omitting each physical group and each original development fold. This pins part of the observed style difference to choices between signs that recur across distinct spellings, beyond how frequently the surrounding words occur.

| Reading | Physical groups A / B | Distinct group-pair, frame and sign contrasts | Occurrence pairs | Portable accuracy / bits over chance | Also learn this frame, accuracy / bits |
|---|---:|---:|---:|---:|---:|
| ZL | 24 / 16 | 1,613 | 4,158 | 67.3% / .153 | 73.1% / .214 |
| IT | 26 / 16 | 6,079 | 27,864 | 67.8% / .152 | 71.0% / .207 |
| FSG | 26 / 16 | 11,235 | 56,186 | 70.8% / .189 | 74.2% / .254 |

Group pairs receive equal weight. The occurrence-pair counts include repeated comparisons and are not independent sample sizes. Exact-frame information improved each pooled point estimate, but no pooled reading passed every extra-gain criterion. This is distinct from the portable model's success in all three.

## Section control and limits

Requiring both the examples and the test words to come from the same illustration section changed the result. In ZL the portable classifier achieved 49.1% and remained unresolved. IT reached 60.0%, rising to 66.0% with frame-specific evidence, a qualifying addition. In FSG only the frame-specific forecast passed, at 68.9%. The section-controlled evidence therefore supplies no common three-reading conclusion. The associations do not establish that a hand or historical spelling convention caused them. Overlapping readings and repeated TRAIN investigations limit independence.

## Verification and next question

The auditor reproduced every fold and summary from five original inputs, admitted once per phase. The test used exact rational training weights and verified the conditional equal-odds reference. Freeze 00eb737d157b828978dc8149bc0f5cbd08b3c22e. Summary SHA256 52a68ec2ce6b5aa44f575e7381ffa2d4d98a2f649c04d67c5393247e7f17469a. [Frozen protocol](../experiments/E2279_CURRIER_FRAME_SWAP.md)

The model still received one A and one B observation. Next conceal both group labels and ask whether the spelling direction learned from one set of word frames predicts a second, disjoint set on the same held leaves. Use one sign per token and exact count margins, so one repeated word cannot manufacture many independent votes. Check the inferred orientation against the documented labels on training leaves before considering any wider use. This advances a mechanism test; no sign has been read as a sound or meaning.
