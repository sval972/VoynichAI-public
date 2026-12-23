# Can a recurring three-sign order distinguish rotation from local copying?

**The search recovered a planted rotation in both witnesses in 59 of 60 trials. It also admitted the same oriented triplet in 26 of 60 trials after intact neighboring word pairs were rearranged.** The latter exceeds the 5% ceiling for a rival to continuous rotation. The transfer stops at calibration. These controls establish a distinction between predicting the next sign and inferring how that predictability arose.

## What the search could see

E2361 tested a supplied pair. Here discovery tried every triplet of opaque identifiers occurring at least four times each and both possible cyclic directions. A triplet needed 18 transitions between different words. Its rank was the one-sided Wilson lower limit of the proportion predicted correctly. A tied best rank or direction produced an abstention. Signs inside words updated the last-seen state. Only a transition to a different word counted. A missing word, uncertain sequence or new line reset the state. Given that the next sign belonged to the triplet, the test forecast its identity. It did not predict when the triplet would next occur.

Held sheets compared that forecast with the fitted frequency, position and local spelling/copy predictors. A pass required five sheets with at least three observations each, at least 18 observations overall, 65% mean sheet accuracy, a ten-percentage-point gain over the strongest comparator and a positive gain after every sheet omission. Ten layout-selected lines per sheet supplied 12 training and eight disjoint validation sheets. Only reliable slot positions were projected. When IT and ZL had unequal word counts, the simulation omitted that line in both. Historical word lengths were retained. This reproduces word-slot availability and gaps, not native sign-length distributions. Projected witnesses share each simulated source, key and seed. The original four-seed rehearsal with separate projections and its eight-seed paired replacement remain archived. [Procedure](../tools/opaque_triplet_controls.py) · Eligible layout only

## Solved example

The authors' printed Z408 key and sign alignment agree over 390 positions and 54 signs. The last 18 positions have no established plaintext. The first 14 occurrences for E reproduce the two illustrated seven-sign cycles. Words had to align completely with the published account and fit within one 136-character part. That retained 115, 111 and 110 sign positions. With names concealed, the first two parts selected three different signs that all decode to I. On the third part, the next sign was predicted correctly twice in six cross-word opportunities. The alternatives each earned one correct equivalent. All three signs earned known-key credit. One held part and six predictions provide little evidence about persistence of the order. Word boundaries here come from the exposed published solution. [Oranchak, Blake and Van Eycke, figures 4 and 14](https://arxiv.org/html/2403.17350v1) · Source receipts · Replay

## Fresh simulation results

Commit `09af7cf945` preceded 60 fresh seeds per regime. Four exposed historical works supplied 15 seeds each. For the noisy generator an occurrence had a 20% chance of drawing its variant uniformly. The independent homophone generator used the same substitution stock with independent draws. The pair control reused complete two-word chunks of cyclic material within their line, with an unpaired last word where applicable. A separate copying control recycled nearby two-word motifs in ordinary text. Discovery ran again from scratch on every offer.

| Source of the writing | IT passes / 60 | ZL passes / 60 | Both pass with the same oriented triplet / 60 |
|---|---:|---:|---:|
| Continuous cycle | 59 | 59 | 59 |
| Noisy cycle | 59 | 59 | 59 |
| Independent homophone choice | 0 | 0 | 0 |
| Ordinary text | 0 | 0 | 0 |
| Local motif copying in ordinary text | 0 | 0 | 0 |
| Intact pairs rearranged within cyclic lines | 28 | 36 | 26 |

All 59 positive admissions recovered the actual three-sign set and its direction in each witness. In Vitruvius the result was 14/15 for both positive regimes. Caesar, Tacitus and Virgil each gave 15/15. For the rearranged pairs the IT/ZL admissions were respectively 7/9, 8/10, 5/7 and 8/10 out of 15 per work. Approximate 95% Wilson intervals conditional on these simulations are 91.1–99.7% for 59/60 and 31.6–55.9% for 26/60. The zero-admission rows have a 6.0% upper limit. Four works and repeated random seeds do not estimate a population rate across authors. All trial outcomes

Rearrangement preserves genuine short-range cycling and breaks the original sequence between chunks. Agreement of both witnesses on the actual triplet therefore does not distinguish continuous rotation from copying already ordered fragments. A future mechanism test needs a prediction at independently identifiable transitions **between** copied fragments, or another control that separates these explanations. No manuscript triplet was selected or scored.
