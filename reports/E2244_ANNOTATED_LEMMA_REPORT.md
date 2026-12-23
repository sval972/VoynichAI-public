# E2244 | Similar spellings are enriched for a common headword, but most still differ

## In plain language

In the Voynich manuscript, the tested models produce too few pairs of similar words. One possible interpretation is that some are different forms of the same word. We checked how far a spelling resemblance supports that interpretation in a medieval Latin corpus with annotated dictionary headwords.

For each shorter word, we looked within its sentence for a word one letter longer that could be made by inserting a single letter. Its comparison words were also one letter longer, belonged to the same part of speech as that candidate, and required a different spelling change. We used only cases where both choices existed. A shorter word could occur on either side of its candidate.

**43.4%** of the one-letter relatives shared the shorter word's annotated headword, against **4.0%** of comparison words. The difference was **39.4 percentage points**, with a descriptive block range of **36.2–42.5 points**. The upper end of the range for the relative fraction itself was 46.5%. Even in this known language, such a match was insufficient on its own to establish a common dictionary entry.

The Latin rate cannot be applied to Voynich pairs. The corpus uses editorial word divisions, sentences, headwords and part-of-speech tags. E2243's added-pair definition also admits changes involving more than one typed letter. A shared headword can have several meanings, and different headwords can have related meanings. The result calibrates a possible interpretation and establishes no language, native inflection, translation, or intermediate breakthrough.

## Counts, support and limitations

The source contains 22,775 sentences in 228 consecutive blocks. 225 blocks contributed 2,137 matched shorter-occurrence/candidate-part-of-speech strata and 251 distinct shorter written forms. Equal weighting first within informative blocks and then across blocks gives the figures above. All one-block-deletion differences lie between 39.10 and 39.62 percentage points. The rule for positive enrichment passed; the separate lower endpoint above a 50% shared-headword fraction failed.

| Occurrence pairs | All eligible pairs | Same annotated lemma | Same lemma and POS with distinct, nonmissing feature bundles |
|---|---:|---:|---:|
| One-letter relatives, all anchors | 11,705 | 3,104 | 2,876 |
| Other +1-length candidates, all anchors | 625,529 | 7,793 | 7,738 |
| One-letter relatives in matched strata | 2,664 | 1,098 | 991 |
| Other +1-length candidates in matched strata | 3,120 | 108 | 107 |

There were 490,597 shorter-occurrence/longer-POS strata with at least one candidate. The matched subset requires both kinds of candidate, and contains about 23% of all observed one-letter pair occurrences. The two matched rows are subsets of the first two rows. Pooled counts differ from the block-weighted estimand. The record preserves 334,407 eligible tokens, 56,316 nonalphabetic rows, 32 multiword ranges and 64 components of multiword ranges. No missing annotation was reconstructed. The 100-sentence blocks are sections of a file and can share author, subject and editorial choices.

## Provenance and verification

The external TRAIN source is the r2.15 Universal Dependencies conversion of the Index Thomisticus Treebank, based on Roberto Busa SJ's corpus. The release reports converted manual headword, part-of-speech and feature annotations, and CC BY-NC-SA 3.0 terms. Scope is local research. The release documentation acknowledges revisions to grammatical annotations and lemmatization. This report does not ascribe every sentence to one author or work. [Release documentation](https://raw.githubusercontent.com/UniversalDependencies/UD_Latin-ITTB/r2.15/README.md) · [Exact training source](https://raw.githubusercontent.com/UniversalDependencies/UD_Latin-ITTB/r2.15/la_ittb-ud-train.conllu)

Freeze 708d79abce8c6adceef5ca16fafae8e58a5b6dcd. Source SHA256 219ab53807a4a02c97bc1851af2fd83ab514ddbfbc1274dfa75e6cc543cd4c7e. Both single-pass implementations emitted identical annotated count ledgers (76c3fa2986fa17d4eff627006f3986d12b60f52ecda3181338997841fe5a2a93). Output-only verification reconstructed all primary decisions; the largest numerical difference was below 6e-17. The two original TRAIN reads are closed, unused recovery passes retired. No protected or Voynich text was opened by E2244.

The next manuscript-facing question should use an observable prediction that also discriminates rival word-family mechanisms. A resemblance or dictionary match by itself supplies insufficient evidence for a shared headword.
