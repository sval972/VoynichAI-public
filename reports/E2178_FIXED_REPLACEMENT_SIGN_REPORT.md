# E2178. Word context improves prediction of a replacement sign

## Plain-language summary

The previous study showed that some positions are more likely
than others to change when nearby words differ by one sign.
Here we gave every model the actual changed position and every
other sign of the earlier word. One model used the frequency of
signs at that position. Two others also used the rest of the
word. Both context models predicted the replacement sign
substantially better than the position frequencies in both
transcriptions. The comparison between typed-sign context
and context built from groups of signs remains inconclusive.

The result constrains a spelling-change explanation. The new
sign depends on more than its ordinary role, length and position
frequencies under this comparison. Most observed replacements
were in spellings familiar to the fitting folds. The unfamiliar
cases are too few to assess. This gives a structural result
without an established writing operation or reading.

## Frozen comparison

Read original E2177 windows. A qualifying observed event is
one changed typed sign between same-shape endpoints separated
by one different shape. The actual changed site and all other
signs of the anchor are supplied. Every arm normalizes over
exactly the same 23 to 25 legal different signs. POSITION fits
role, width and position counts with one-half smoothing. TYPED
and GROUPED use E2090's complete word laws with their common
unconditioned width and familiarity budgets, then normalize
on the same legal candidates. Score the actual word conditional
on this list, with original held groups and frozen fits.

| Active comparison | ZL bits and group interval | IT bits and group interval |
| --- | --- | --- |
| Typed minus position frequencies | 1.685 [1.314, 2.050], positive | 1.525 [1.193, 1.837], positive |
| Grouped minus position frequencies | 1.798 [1.371, 2.220], positive | 1.508 [1.124, 1.846], positive |
| Grouped minus typed | 0.113 [−0.078, 0.372], open | −0.016 [−0.184, 0.109], open |

All 64 ZL and 170 IT observed variants are active in 21 and 32
physical groups. The positive context gains exceed 1.43 bits
after dropping any one group. Within-line outcomes preserve
the same direction in both recordings. Only two and eight
active targets are unfamiliar, below the stated companion
support. The comparison cannot select variable-width grouping.

## Verification and limits

Classify BOTH_CONTEXT_LAWS_GAIN. Equal role and position
frequencies with the same candidate set do not explain the
observed sign choice as well as the tested whole-word laws.
The evidence conditions on site and a change and does not
estimate absolute mutation rates or allowable original
segmentation. The paired recordings share manuscript pages.
No intermediate breakthrough has been certified. The next
work checks whether the original role callable can repair
the source-free spacing implementation without altering its
scientific question. The original native scope is closed.

Both precise E008 strict reads completed and are closed.
The audit maximum difference was 9.24 × 10⁻¹⁴. An independent
output reconstruction checked exact role counts, normalization
inputs, support, and every group inference. Native compute
was 14.20 and 16.32 seconds. The original invented output
duplicated arrays and exceeded the cap. The original attempt
is retained. The final output uses counts and log weights
that reconstruct the same probabilities.

[Protocol](../experiments/E2178_FIXED_REPLACEMENT_SIGN_PROTOCOL.md) ·
Closure
