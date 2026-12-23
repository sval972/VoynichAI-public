# Why a layout-only vocabulary passed the paragraph comparison

21 December 2026 · independent negative-control arithmetic. [E2414](../E2414_PARAGRAPH_DISTANCE_DECISION.md) remains closed. [Calculator](../../tools/run_position_collision.py) used only its frozen geometry and the twenty invented draws. No real words or outcome arrays.

**Question.** Could two lines share a vocabulary simply because they occupy similar places? Yes. Even when every word is drawn independently at its given position, the [specified role laws](../../experiments/E2414_CONTROL_LOCK.md) predict a large positive result in each direction.

For any independent tokens i and j with laws \(p_i,p_j\), the expected match indicator is \(\sum_v p_i(v)p_j(v)\). Averaging all cross-line pairs gives the dot product of the two lines' **average** token laws, including the fixed slot masks. Overlap between windows changes sampling variation but linearity gives the expected contrast without assuming independent windows.

The role label g combines the width bin, opening and ending flags and horizontal third. With probability 13/20 use eight equally likely words specific to g. Otherwise use 64 equally likely common words, disjoint from the role labels. For a pair,

\[
 P(\mathrm{equal}\mid g_i,g_j)=\frac{(7/20)^2}{64}
  +\frac{(13/20)^2}{8}\mathbf 1[g_i=g_j].
\]

This is the ideal independent probability model, ignoring machine rounding at the cutoff. The common term cancels. Define D as within-minus-across agreement of **role labels**, using the same denominators as the original statistic. Compute it within each window, average within each sheet, equally over contributing sheets per direction and equally across directions. The expected difference per thousand is exactly \(52.8125 D\).

|Reading and same flank|Within role agreement|Across agreement|Expected per 1,000|20-draw mean|Sample SD|
|---|---:|---:|---:|---:|---:|
|IT earlier|.127494|.003359|6.556|7.118|5.119|
|IT later|.089478|.010367|4.178|4.045|2.823|
|IT balanced|.108486|.006863|5.367|5.582|2.999|
|ZL earlier|.116449|.003109|5.986|6.272|5.754|
|ZL later|.078802|.011188|3.571|4.044|3.975|
|ZL balanced|.097626|.007149|4.778|5.158|4.009|

**Small check.** Take five six-slot rows with a mark only after the fourth, outer rows continuing beyond the window. The first and third are middles. Row five opens. Stripping slots zero and five leaves third counts 1, 2, 1. Expected within role agreement is (1+4+1)/16 = 3/8 and across is zero. The expected contrast is 2535/128 = 19.8046875 per thousand. Reflect the layout and interchange opening and closing and the other direction gives the same value. An independent enumeration of 1,280 tickets per token (104 per private word and seven per common word) verifies both matching probabilities. The calculation on saved geometry also checks histogram overlap by explicit slot pairs. An initial copied digest was one character short and refused before draw statistics. The corrected pin matches the existing 64-digit checksum.

Thus balancing directions cannot in itself remove roles. The 19 joint calls in 20 are an observed property of these inventions. Their probability cannot be recovered just from the mean difference. This calculation says nothing about how much of a manuscript word choice depends on layout.
