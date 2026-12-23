# Even the best single alphabet rename leaves a Currier B positional spelling deficit in three readings

## Plain-language account

Suppose the two recorded spelling styles used the same preferences for signs at each position, but gave the signs different names. We supplied word lengths, positions and terminal-word roles. We then gave the competing style every possible one-to-one renaming of its alphabet. We even let it choose a different key for each test leaf **after seeing all the correct answers**. An integer certificate proves that no other key can improve the calculated score for that leaf.

When predicting Currier B from Currier A across illustration sections, the best possible renaming still trailed predictions learned from other B leaves by **.256, .246 and .286 bits per sign in ZL, IT and FSG**. All three met the predeclared margin and omission criteria. Giving a separate renaming to each individual length, position and line role removed the loss in all three. These very flexible keys saw the answers. They show that keeping the key consistent across positions costs predictive accuracy on these samples. They are not independently learned historical keys.

| Target and reading | Groups / signs | Loss of best single key, bits/sign | 95% fixed-score group range | Loss with a separate key per cell |
|---|---:|---:|---:|---:|
| B, ZL | 16 / 18,464 | .256 | .188 to .320 | −.259 |
| B, IT | 16 / 47,081 | .246 | .192 to .303 | −.159 |
| B, FSG | 16 / 39,802 | .286 | .231 to .342 | −.132 |
| A, ZL | 24 / 5,135 | .072 | −.037 to .163 | −.745 |
| A, IT | 26 / 14,584 | .234 | .162 to .296 | −.541 |
| A, FSG | 26 / 14,896 | .266 | .226 to .302 | −.457 |

The reverse direction passed in IT and FSG but remained unresolved in ZL. Restricting training comparisons to the same illustration section left only **five physical B groups** in each reading, below the required eight. For A targets, same-section losses of .233 in IT and .294 in FSG passed; ZL's .075 was unresolved. The fully replicated, section-controlled criterion therefore remains unmet.

## Scope and cycle 32 review

This identifies a limit of the **specified positional probability laws** on the admitted TRAIN material. The earlier two-start local search could have missed a better key. The new bound eliminates that computational explanation for the pooled B result. It still permits differences in which words are used, register, subject, hand, transcription or a more complex correspondence. The three transcriptions are dependent. The result is a reproducible mechanism constraint within its scope; independent confirmation, historical meaning and external novelty remain unestablished.

This cycle also established a restricted readable-text advantage for contextual word identification after matching several learning opportunities. Width matching and the direct layout intervention lacked common support. Park further recovery/layout refinements. The positional sign experiment gives the stronger manuscript-internal lead.

The next question is whether the styles favor different completions **when all the other signs in the word are identical**. A shift in the frequency of whole spelling frames can affect positional letters without changing how the same frame is completed. Compare that explanation to a style preference that predicts completions on other leaves, allowing for both general positional preferences and changes specific to a frame. This asks about the source of the difference and keeps all observed word boundaries fixed.

## Verification

All horizons use equal effective donor counts, whole-group exclusion and normalized sign probabilities. Quantization error in a score difference is at most one millionth of a bit per sign. Every optimal key came with feasible row and column upper bounds equal to the attained integer score. Independent probability arithmetic, transposed optimization and group checkpoints matched. Eight derived source admissions closed. Summary SHA256 6c1cb9b1f268137ac0e7922ac7dd7743d5f85f9f8da7a9d4cbdae991a46afd3e, freeze 0055defb2cd69faa546ec0bcd1ffa687eb66ae21. [Frozen protocol](../experiments/E2278_CURRIER_KEY_CEILING.md)
