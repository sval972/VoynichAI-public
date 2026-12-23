# A consistent spelling dictionary nearly reproduces labeled Gothic pairs in the fitted text

## Plain-language account

We tested whether one written spelling can keep a single dictionary form while distinguishing pairs known to share a headword from pairs known to have different headwords. In this annotated Gothic text, a dictionary chosen after seeing all the labels correctly joined 281 of 286 same-headword pairs. It also kept all 406 different-headword pairs apart. Allowing every pair its own unrestricted decision got only three more pairs right. That finding held when we removed each of 34 source blocks in turn.

Learning the dictionary from other parts of the text was harder. Balanced accuracy on held blocks ranged from 58.26% to 91.96%, compared with 99.13% when the dictionary was chosen using all labels. This distinguishes what a spelling rule can fit from what it can predict about another part of a text. The Voynich pairs have no corresponding headword labels. We cannot infer which ones share a headword or apply the Gothic rate to the manuscript. The next manuscript-facing question is whether other physical groups help predict the particular longer spelling paired with a shorter word beyond a reusable insertion rule.

## Corpus and bounds

The designated Gothic PROIEL r2.15 TRAIN release supplied 3,387 sentences and 34 consecutive 100-sentence blocks including the partial final block. There were 34,983 eligible tokens and 41 nonalphabetic rows. Within-sentence, one-letter insertion/deletion pairs yielded 150 distinct spelling edges, with 286 positive and 406 negative occurrences. Same-headword examples appeared in 33 blocks and different-headword examples in all 34. One spelling pair had both labels in different occurrences. These counts retain original case, characters and annotated tokenization.

| Fitted rule | Joined same headword | Incorrectly joined different headword | Balanced accuracy |
|---|---:|---:|---:|
| Each spelling pair decides independently | 284/286 | 0/406 | 99.65% |
| One globally consistent, balanced dictionary | 281/286 | 0/406 | 99.13% |
| Dictionary prioritizing same-headword pairs alone | 283/286 | 35/406 | 95.17% |

The exact balanced-accuracy cost of consistency was 1,218/232,232, or 0.52 percentage points. Each omission gave an exact cost between 0.36 and 0.72 points. The registered threshold was five points. Prioritizing only same-headword sensitivity could cover 98.95% of positives in the full corpus, and at least 98.55% in every omission. Its extra two in-sample true positives came with 35 false joins. Known words can form a selective, nearly consistent subset inside the larger neighbor graph. This result gives no calibrated estimate of the size of that subset in the Voynich manuscript.

## Prediction across held blocks

| Held partition in file order | Pair lookup balanced accuracy | Dictionary balanced accuracy | Positive / negative test occurrences on unseen edges |
|---|---:|---:|---:|
| 1 | 77.27% | 77.27% | 10 / 3 |
| 2 | 58.26% | 58.26% | 89 / 3 |
| 3 | 91.96% | 91.96% | 9 / 2 |
| 4 | 74.51% | 73.53% | 26 / 26 |
| 5 | 78.12% | 77.08% | 21 / 14 |

Partitions span consecutive source blocks and are not independent works or randomized texts. Both fits used the same training observations. Lookup defaulted to different for an unseen pair; dictionary defaulted to identity for unlisted spellings. The held contrast was descriptive and supplies no general language ranking.

## Provenance and verification

The text is Wulfila's New Testament translation as tokenized by the Wulfila Project. Dag Haug converted the PROIEL annotations into Universal Dependencies; the release lists converted manual headword and part-of-speech labels and CC BY-NC-SA 3.0 terms. Editorial identity is distinct from sense, and the biblical genre matters. [Release documentation](https://raw.githubusercontent.com/UniversalDependencies/UD_Gothic-PROIEL/r2.15/README.md)

Freeze 6accb01ef669327b6a9f5e819f086d5852849b96. Two independent within-sentence pair scans and the checker of newly emitted labeled counts produced SHA256 ef5abb79ddeb6545f6bc048c0a41a8d83649aafd20b348faa8f705d91afab9b0. Runtime 0.63, 0.93 and 0.45 seconds. Original designated-TRAIN passes consumed and closed, unused recovery retired. No manuscript, development or test data contributed. This readable control qualifies interpretation of a structural limit; no decipherment or independently established breakthrough.
