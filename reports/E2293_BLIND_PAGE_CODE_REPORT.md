# Anonymous page matching taught the IT transcription key, with a contrasting ZL result

## Plain-language account

We hid the names and order of the training pages in two recordings of the same manuscript. Each editor's inventory contained all of that editor's eligible lines on the page. The computer could compare which words tended to occur on similar pages *within* each alphabet. It received no shared word examples and no cross-alphabet spelling matches. After matching pages, it learned sign replacements from the inferred page pairs and tried to spell completely unfamiliar words on other leaves.

In IT, the computer matched **55.9% of the physical page identities** and supplied the entire correct spelling for **68.1% of the unfamiliar words**. A page-size and diversity comparison achieved 27.5% and 40.9%. With true page identities supplied, word accuracy reached 76.1%. These figures show that vocabulary relationships across pages can support meaningful recovery of an editor's notation even with uncertain page correspondence.

In ZL the computer matched 35.6% of the pages, but recovered only **0.5%** of unfamiliar words. Even the true-page reference reached only **1.9%**. E2292's supplied page bags had contained only mutually located eligible lines, whereas here every available line contributed on each side. The minimum donor support also changed from two physical groups to two pages to conceal group labels. We cannot attribute the difference exclusively to either change. Getting some pages right was insufficient to recover the code.

## Held results

| Reading | Held material | True pages | Graph-matched pages | Volume-matched pages | Wrong pages / frequency only |
|---|---|---:|---:|---:|---:|
| IT | 1,263 new words, 1,204 types, 44 groups | 76.1% | 68.1% [62.5%, 73.5%] | 40.9% | 0% / 0% |
| ZL | 544 new words, 532 types, 43 groups | 1.9% | 0.5% [0%, 1.4%] | 0% | 0% / 0% |

IT passed the registered new-word thresholds, the gain over volume and the exact-page recovery floor under every group omission. ZL failed the new-word thresholds. The page accuracy denominators covered 95 IT pages/45 groups and 86 ZL pages/43 groups. Each page's appearances in overlapping fitting folds were averaged before averaging physical groups. Those appearances are dependent. The intervals in the table concern held-word predictions at fixed fits.

## Cycle 37 decision

E2291 recovered a cross-reading association with physical leaves, without a qualifying unfamiliar-word-specific gain. E2292 removed word rank and retained substantial whole-word transcription recovery in both readings. E2293 removed supplied page pairing and common-line sampling and retained recovery in one. Together these are intermediate results on the information required to recover recording conventions. They identify neither the physical alphabet nor a language or meaning.

Park further tuning of the page alignment. It forces a one-to-one answer and assumes the same set of pages is present. A concrete next manuscript question is how often long passages of comparable wording actually recur elsewhere. First calibrate a fixed near-verbatim line criterion on genuinely corresponding FSG/EVA loci, including unequal word counts, with the conversion learned on other leaves. Measure how often a different-group line passes when the true physical locus is absent. Then count native cross-leaf recurrences on the exact three-reading roster, using the same criterion without loosening thresholds. This tests the scope of repeated text and gives the search a way to return no match. A missing hit cannot rule out shorter phrases, freer rewriting or lost text.

## Reproduction

[Protocol](../experiments/E2293_BLIND_PAGE_CODE.md), freeze `863dbe9b51040a0a48af9c2484a3312888c76529`. Independent audit checked each accepted graph exchange by a full scalar objective and recomputed every candidate word-pair co-count by shared count thresholds. The summary SHA256 is `bdfb91665c842d0424803229c83ea749d4ea186ae635f20d89946b0742ed590b`. All eight input admissions closed. These are related editorial sources and extensively reused training leaves.
