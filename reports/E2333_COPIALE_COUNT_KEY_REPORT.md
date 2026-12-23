# Paired line counts recovered all 44 documented single-letter Copiale codes

## Plain-language account

We hid the published key to a historical cipher and used only counts from corresponding lines. For example, the learner knew how many times each cipher sign and each German letter occurred on a line, but saw neither order nor any sign-to-letter links. It made its predictions before opening the documented key.

On two separate halves of the 60 training pages, **all 44 documented codes with one unambiguous letter value were recovered correctly**. The two fits covered 14,768 and 15,988 occurrences of those codes on the opposite page halves. Deliberately pairing the wrong lines on the right page recovered zero of the 44. Giving the learner only page totals recovered four values in one fit and three in the other. The full-page test has far fewer equations; the difference cannot be attributed to ordering alone.

| Pages used for fitting | Matching lines | Wrong lines | Page totals | Held lines with the complete letter inventory correct |
|---|---:|---:|---:|---:|
| Even pages | 44 / 44 | 0 / 44 | 4 / 44 | 22 / 509 |
| Odd pages | 44 / 44 | 0 / 44 | 3 / 44 | 12 / 508 |

These two successes concern the same set of code types and should not be counted as 88 independent discoveries. Across the key and input inventory, another 26 codes represented spaces in the supplied key, five had alternatives, three had multiletter values, one was contextual, and 47 lacked a supplied entry. The one-output model still made 0.11–0.12 letter-count errors per actual letter on held lines. Even a perfect score on the documented single-letter subset fell far short of reading complete lines, and no order or spacing was decoded.

This is positive calibration on a genuine historical cipher, using known corresponding German lines. We have no comparable German or other plaintext for Voynich. It supports testing actual code values when external clues exist and leaves the manuscript language open. The newly authorized physical line and catalogue checks are the next opportunities for independent documentary information.

## Verification

Both solvers agreed on every discrete assignment. The 1,017 source records were individually authenticated against the E684 training manifest before parsing. Only the 722,857-byte compressed prefix needed for pages 1–60 was consumed. The E683 79-code conditional relation was read only after saving all fit predictions. Older source versions, ambiguous entries and all held provider pages retain their roles. Full results are in results/E2333. Freeze `a62833a9bd78b3a7fd6ddcf83c3d325af9b02be6`; summary SHA256 `daa6fac6701f1a74baea855d4a8e56900cf1ccf0c14aec38a3695199b03ac32e`.
