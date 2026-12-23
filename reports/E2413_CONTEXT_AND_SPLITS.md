_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2413 | What else can a previous word reveal?

21 December 2026. [Pre-count distinctions](../experiments/REMOTE_WORD_OPPORTUNITY.md) · [Study](../experiments/E2413_REMOTE_WORDS.md). Prepared while controls ran. These earlier analyses have different samples and conditioning. No reuse of their scores as new evidence.

|Possible source of prediction|Prior evidence|What remains open|
|---|---|---|
|Page-specific stock and recall|[E1741](E1741_MATCHED_PAGE_CONTEXT_REPORT.md) found a same-page donor advantage over other pages of that group, unclear on unfamiliar spellings. [E1742](E1742_REUSED_MATCHED_PAGE_CONTEXT_REPORT.md) did not clearly carry the contrast over. [E2231](E2231_PAGE_INVENTORY_REPORT.md) supplied the entire page bag and found it explained some of the generator's deficit of near words.|Visible prefix counts may be a poor estimate of the eventual inventory. A remote lookup may learn ordinary frequency or a richer proxy for that inventory.|
|Persistence within a page|[E2232](E2232_VOCABULARY_STATE_REPORT.md) found no clear page versus record persistence winner with actual word lengths supplied. [E1894](E1894_GAP_INVENTORY_RECURRENCE_REPORT.md) found little residual excess across unfamiliar-word gaps.|A prediction for completely different words is distinct from the rate of return or editing of the anchor. First appearances still need not have new roots.|
|Section, hand and variety|[Literature map 14–16, 31](../literature/notes/CAMPAIGN_EVIDENCE_MAP_2026-11-23.md) records keyword and topic localization, possible scribe association and uncertain hand attribution. The [development metadata check](HAND_SECTION_SHEET_CROSSING.md) found zero two-hand by two-section crossings within either documented variety even with generous eligibility.|A joint hand-section baseline cannot identify separate effects without crossing. Rare spellings can encode unobserved subgroups within a recorded class. Unknown labels need not be random.|
|Quire and physical neighborhood|[E2386](E2386_CONJUGATE_COVERAGE_DECISION.md) found a 0.104 percentage point IT coverage change on restoring the mate versus a matched leaf on a restricted six-quire panel. [Collation](CONJUGATE_SHEET_SPLIT_FEASIBILITY.md) and [matching limits](OPPORTUNITY_REGISTER.md) separate leaves, sheets and gatherings.|Holding out sheets removes their own mate. Nearby sheets, common exemplars and sessions may persist in fitting. Coverage is different from log probability. A shared gathering is not a writing date.|
|Proximity and template use|[E1961](E1961_LINE_PROXIMITY_REPORT.md) did not separate near vs distant donor weighting in both readings. [Spatial review](RESEARCH_REVIEW_20261118_SPATIAL_CONTEXT_AND_PAGE_ROWS.md) documents other-side and within-page spelling effects. [E2061](E2061_COMPANION_ENDPOINT_PAIRING_REPORT.md) supplied endpoint choices.|One intervening record does not ensure independent production. Source order need not reflect writing order or physical distance. Placement, scripted lists and templates can mimic topic transfer.|

## Old split imbalance without rescoring

[Independent metadata replay](../tools/remote_split_check.py) reads only the pinned E2412 exposure and counts under the 74-group guard, plus E2413 counts. It rebuilds pairs by adjacent saved indices and checks delays using preceding record availability alone. Each old row agrees with [E2412](SHEET_PAIR_COVERAGE.md) and each retained count agrees with [E2413](remote_word/inventory.json). No target spellings, predictions or grades. Original labels remain descriptive provenance.

|View|Label|Records with strict pairs / ordinary|Pairs|Pairs per contributing record|Pair counts in folds 0–4|Largest sheet share|Concentration equivalent|Retained for E2413|
|---|---|---:|---:|---:|---|---:|---:|---:|
|IT|TRAIN|1575/1861 (84.6%)|12676|8.05|2830,1745,2296,4727,1078|15.9%|14.77|88.82%|
|IT|VAL|937/1117 (83.9%)|6826|7.28|1235,2455,1300,1491,345|22.6%|8.78|90.36%|
|ZL|TRAIN|679/1862 (36.5%)|4977|7.33|989,741,806,1921,520|16.1%|14.70|83.04%|
|ZL|VAL|414/1117 (37.1%)|2663|6.43|430,954,509,588,182|22.5%|9.44|83.03%|

The concentration equivalent is squared total pairs divided by sum of squared sheet counts. It describes how many equal-sized sheets would give that concentration under token weighting, not how many independent replications exist. VAL has shorter contributing records and greater concentration in both readings. ZL loses far more complete records overall. There is no large corresponding shift in the fraction of ordinary rows yielding strict events between labels within a view.

