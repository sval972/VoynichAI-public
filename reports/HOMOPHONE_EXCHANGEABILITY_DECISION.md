_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# A context test can exclude some random mergers at the size of the Currier A panel


## What is being tested?

Under the null for two signs, collapse their every occurrence to one marker, including inside all neighboring contexts. Conditional on the resulting writing, probabilities of choosing the first sign may differ across sheet/hand blocks but are constant within each block. Independent choices with fixed counts give every placement of those labels equal probability within its block. This assumes the observation process and subsequent content also preserve exchangeability conditional on the collapsed writing. A scribe who responds to a previous choice could violate it.

Training on a separate book fixes a high/low prediction for each context using word role, adjacent signs and parity of the count of collapsed positions on that sheet. Conditional on the held counts, the number of high positions receiving the first sign is hypergeometric in each block. Convolution gives the exact inclusive tail of their sum. Repeated words and overlapping neighborhoods are held fixed. The implementation multiplies integer polynomials with a radix greater than the *total* number of admissible assignments. There is no coefficient carry or floating-point threshold comparison. Holm tests the entire announced family at .05. Frequency alone labels every position within a sheet identically, giving conditional p=1. The position-only model is reported as a separate comparator family. Only primary rejections can contribute edges to the primary clique.

Under the model, the probability of even one false exclusion anywhere in the family is at most 5%. Thus the size of any clique of rejections lower-bounds the number of distinct values with simultaneous coverage under these assumptions. Nonrejection cannot justify a merger. A real allograph chosen by context can produce a highly significant rejection while representing the same sound. [Frozen rules](HOMOPHONE_EXCHANGEABILITY_FREEZE.md) · [Exact calculations and controls](../tools/homophone_exchangeability.py)

## Ground truth at the two volumes

The initial benchmark gave the reader a slate of 13 anonymous signs, deliberately including balanced, 8% and 2% alternatives to three known letters. At 389/545 and 1,090/794 fitting/held words, zero of 48 independent-emission panels had a false exclusion. The primary test excluded 613/900 and 668/900 true-different pairs in the Arabic A/B designs and 687/900 and 734/900 in Latin. With a simple bijection, 39/45, 45/45, 43/45 and 45/45 occupied distinct pairs were excluded, respectively. The other three handles in that arm were absent. Exact enumeration matched all 60 two-block assignments in a small control. Three of 70 equally likely assignments yielded a rejection in a separate family of three dependent null tests.

**Counterexamples.** In the initial benchmark all four cyclic panels rejected all three actual aliases. In the end-of-word alias generator the primary test rejected 2, 3, 3 and 2 of the three real aliases respectively. These reject independent selection. They do not grade the decoded sound. Rare independent aliases sometimes occupied no jointly informative held block. All 78 tested pairs, including those with no information, stayed in Holm's family. No Copiale observations or cipher key were used. Initial 60 panels

## What the manuscript safely supplies


For example, an editor who accepts only the first alias at word beginnings and only the second elsewhere can generate perfect predictability from independent underlying emissions. With ten admitted cases of each, a naive upper tail can be 1/184,756. Conditioning on the same-word agreement filter would not fix this. The independent-hands interpretation would require separate evidence about such transcription effects.

| Witness/stratum | Fit / held words | Fit / held sheets | Pairs | Held sheets containing both signs, per pair | Held positions with a pair-collapsed neighbor context seen in training, per pair |
|---|---:|---:|---:|---:|---:|
| IT A | 165 / 242 | 9 / 10 | 78 | 7–10 | 78–310 |
| ZL A | 216 / 180 | 10 / 10 | 78 | 5–10 | 55–245 |
| IT B | 96 / 102 | 4 / 3 | 78 | 2–3 | 33–93 |
| ZL B | 77 / 89 | 4 / 3 | 78 | 2–3 | 29–79 |

The census kept only anonymous training and held margins. It counted repeated contexts after merging the pair, without comparing the held identity to its context. All 78 pairs in every panel have sufficient assignment-count resolution *in principle* for the first Holm threshold .05/78. The reciprocal of the number of distinct assignments is only a lower limit on the smallest possible p-value; a constant prediction region still gives one. All IT A pairs have mixed counts on at least seven of the ten held sheets. A metadata-only recheck enforcing unambiguous Currier attribution per face and sheet/hand blocking reproduced the first totals. Opportunity counts · Restricted extraction

## Repeating the historical test on the actual smaller design

The second calibration used each observed block size, excluded singleton words and selected candidate signs from *observed training frequencies*. Signs tied across rank 13 were omitted as a group. Within each language, A uses Genesis against Exodus; B uses Numbers against Deuteronomy. The sources are E055 Arabic letter spelling and expanded Latin. The 12 emission draws per arm reuse these underlying passages. Physical sheet counts come from the manuscript design; the external sheets are generated subdivisions of separately held books.

| Layout | Arabic primary clique range, ≥6 of 12 | Latin primary clique range, ≥6 of 12 | Arabic / Latin distinct pair rejections |
|---|---|---|---|
| IT A | 6–6, 12/12 | 7–8, 12/12 | 483/924 and 623/780 |
| ZL A | 4–5, 0/12 | 6–7, 12/12 | 311/924 and 601/924 |
| IT B | 2–3, 0/12 | 3–5, 0/12 | 186/780 and 441/924 |
| ZL B | 4–6, 1/12 | 4–4, 0/12 | 353/924 and 364/924 |

All 96 independent-emission panels enrolled the balanced alias pair; none rejected it. The 8% and 2% true aliases fell outside the top-frequency slate in **all 96** and supply zero opportunities at these volumes. In the IT A calibration the position-only cliques ranged from 3–4 in Arabic and 3–5 in Latin. For the bijective IT A controls the primary clique was 6 in Arabic and 10 in Latin. Across the 96 panels the two-class context predictions got 460,280/675,169 pair-specific positions right, position alone 414,831, and fitting-majority prediction 395,530. Each physical sign can appear in several proposed pairs, and each resampling of the same book repeats its text. These totals describe classifier decisions, not independent observations. Full edge sets, passed-over classes and nonrejections are archived. Size-matched results · [Historical source adapter](../tools/homophone_matched_volumes.py)


The address commitment uses UTF-8 compact JSON records in frozen iteration order, one LF after each array of stage, sheet, hand, side, locus and eligible ranks. Within the slate use ascending SHA-256 of UTF-8 `independent-emission-IT-A-20261204/` followed by the literal code point as the deterministic sign ordering. All caps and orientations apply to the same 78 unordered pairs.
