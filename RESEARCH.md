# A researcher's guide to the evidence

[Overview](README.md) · [Findings in date order](FINDINGS.md) · [Corpus and commands](EDITION.md) · [Study numbers](STUDIES.md) · [Weekly news](NEWS.md)

**Where the project stands.** The writing has predictable structure across spaces. That observation alone cannot distinguish meaningful writing from a process that imitates it. None of six fixed implementations met the joint threshold on ZL. IT could not be assessed in that comparison. The label atlas did not establish a word meaning that transferred to another leaf. A useful next test would predict something on a different sheet that spelling, layout and repetition already struggle to explain.

These 14 examples were selected retrospectively to cover the main questions in the findings, show both positive and failed tests, and offer different ways to check the evidence. They are not a representative sample of the numbered studies. Start with the question closest to yours. The last column says how far you can get here. A check from records starts with the distributed transcriptions. A table check starts later, with reported measurements. A report gives the historical method and outcome without promising a runnable reconstruction.

For the [25 December update](NEWS.md), start with the [selection audit](reports/editorial_audit/SELECTION.md). The [eligibility rules](reports/graphic_site/AB.md) allowed different letter indices even after selection. In a separate design check, the [profile table](reports/attribution/DISJOINT.md) shows why dropping one sheet and dropping both text-only sheets have different consequences.

## Signs, words and page layout

| Question and report | Evidence and limit | What you can check |
| --- | --- | --- |
| [Do word endings and line endings behave alike? E030](reports/E030_POSITIONAL_INVENTORY_REPORT.md) | Descriptive. Both m and n prefer word endings. Only m concentrates strongly at line ends in this comparison. | **Records** · [Rebuild six rows](replicate.py) on 1,575 IT and 682 ZL lines. |
| [Does final y predict initial q? E128](reports/E128_PROSPECTIVE_VALIDATION_REPORT.md) | Prospective at the time. The final y feature improved forecasts of initial q by 0.047–0.053 bits on 18 reserved groups. The four views overlap. | **Table** · [Compare rounded losses](data/losses.csv). The original fitted forecasts cannot be regenerated here. |
| [Does the entire previous word help? E2412](reports/E2412_SHEET_FORECAST_DECISION.md) | Exploratory. Gains on different sheets were small. Reassigning the preceding word did slightly better. This predicts whole spellings, a different task from E128. | **Report** · Inspect the [conditional models](tools/sheet_pair_model.py). |
| [Where do repeated words occur? E2418](reports/E2418_REPEAT_DECISION.md) | Exploratory. Clustering on lines and fewer immediate repeats could reverse under alternative divisions. | **Report** · Compare the two spacing assumptions before reusing the result. |
| [What follows a drawing interruption? E2429](reports/E2429_DRAWING_EDGES_DECISION.md) | Exploratory. The following sign resembled a line start. [E2430](reports/E2430_AFTER_PROFILE_DECISION.md) failed its controls for a distinct forecast. | **Reports** · Read the follow-up before treating the resemblance as predictive. |
| [Do editors put spaces in the same places? E2445](reports/E2445_EXCLUSIVE_DIVISIONS_DECISION.md) | Descriptive. On 74 of 749 rows the letters agreed but spacing differed. | **Report** · Contrast [the 143 matched positions](reports/E2447_GRAPHIC_RECORDS_DECISION.md) with [the 388 marked addresses](METHODS.md#which-interruptions-could-be-compared). |

## Pictures, counts and candidate explanations

| Question and report | Evidence and limit | What you can check |
| --- | --- | --- |
| [Can a generator explain the manuscript? E2359](reports/E2359_MECHANISM_DECISION.md) | Model comparison. No fixed entry passed on ZL. IT could not be assessed. The procedure struggled to recognize plain and abbreviated writing even on known examples. | **Report** · Examine the [scoring rules](src/statistics/campaign_scoring.py) and [synthetic checks](tests/test_campaign_scoring.py). |
| [Can a picture anchor a label? E2360](reports/E2360_ATLAS_DECISION.md) | Descriptive. The historical census covered 432 locations across 171 panels. The public subset covers 373 across 169. Most labels had no assigned object. The [first census](reports/E2360_FIRST_CENSUS.md) and the later visual review are different stages. | **Records for a subset** · [Count public locations](count_labels.py). Visual assignments require additional evidence. |
| [Could the margin count words? E2365](reports/E2365_F49_WORD_TALLY_DECISION.md) | Conditional exclusion. The same transition spans incompatible word counts under a fixed periodic counter. Other counters remain possible. | **Table** · [Check two contradictions](data/tally.csv) against the [rule](METHODS.md#the-counter-on-f49v). |
| [Could the captions share a short list? E2404](reports/E2404_PRIVATE_STA_LIST_DECISION.md) | Conditional proof. At least 41 entries for 92 admitted captions out of 194 locations. E2404 verified bounds of 41–90, including a 90-entry construction. An earlier construction narrows the combined range to 41–88. The minimum remains unknown. | **Table** · [Add the row maxima](data/profiles.csv) and [test the cost of exceptions](reports/E2404_CAPTION_EXCEPTION_COROLLARY.md). |
| [Can the method recognize a known source? E2406](reports/E2406_HISTORICAL_TOURNAMENT_DECISION.md) | Calibration. Only one of six benchmarks passed. Success on Dante did not carry to Manzoni under the same criterion. | **Report** · Compare the [earlier grammar test](reports/E2405_HELD_WORK_GRAMMAR_DECISION.md). |
| [Do the herbal sections share distinctive words? E2419](reports/E2419_HERBAL_VOCABULARY_DECISION.md) | Exploratory. No shortlist survived the comparison. This leaves plant vocabulary unresolved. | **Report** · Compare [short exact matches across gatherings](reports/E2420_PASSAGE_DECISION.md). |

## Physical evidence

| Question and report | Evidence and limit | What you can check |
| --- | --- | --- |
| [Can attributed hands be compared fairly? E2448](reports/E2448_ATTRIBUTION_SUPPORT_DECISION.md) | Design check. The 138 panels came from 43 sheets. No hand contrast remained estimable after every single sheet or gathering omission. This did not measure an effect of the writer. | **Report** · Inspect which combinations of attributes were represented. |
| [What does the date refer to?](reports/material_date/INDEX.md) | Historical review. The reported 1404–1438 interval concerns sampled parchment. The time between manufacture and writing remains unknown. | **Source review** · Follow the [dated accounts](reports/production_order/DATING_20261223.md). The laboratory calculation is unavailable. |

## Terms used in the reports

- **Reading or witness** means an editor's transcription. IT and ZL can describe the same passage. EVA and STA are ways of representing signs. Agreement between these versions is not independent replication.
- **Token** means a string between recorded divisions. It may not correspond to a word in a spoken language. A **locator** identifies a place in the manuscript. Several readings can describe one locator.
- A **folio** is a leaf with two sides. A **panel** is a subdivision used to record a page or foldout. A physical sheet can carry several pages. Holding a whole sheet out reduces the risk of learning from related pages.
- A **slot** is one available entry in a proposed list. A **profile** gives the repetition counts within a caption. A **control** is a comparison designed to expose another explanation or an unreliable test.

## Before citing a result

The [initial literature map](literature/notes/research_map.md) and [later evidence review](literature/notes/CAMPAIGN_EVIDENCE_MAP_2026-11-23.md) place the work in context. These are dated selections. They cannot establish that a finding is new. The [evidence index](SOURCES.md) describes source versions and AI assistance. Internal checks and simulations do not establish outside replication or peer review.

Cite the [project](CITATION.cff), the report, the specific table or comparison, and the public commit you read. On GitHub, press **Y** while viewing a report to get a permanent link. For a local checkout use `git rev-parse HEAD`. Mention whether you reran a calculation or read a reported result. The number of study IDs is neither a count of independent tests nor a denominator for estimating success.
