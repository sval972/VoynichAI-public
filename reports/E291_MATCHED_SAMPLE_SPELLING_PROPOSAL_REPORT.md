_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E291: more raw data yields more spelling matches, but alternatives add many errors

The independent audit PASSes. Three of four registered proposal predictions PASS; expanded TOP3's50% annotation-membership requirement FAILs. Under the identical fixed-background model, expanded training produces85 top-one proposals with53 annotation-set matches, versus50/38 for the old sample. These15 additional matches are a useful historical control lead, not discovered Voynich letters or translations. [Protocol](../experiments/E291_matched_sample_spelling_proposals_protocol.md); [validation](../results/E291/v1/validation.json).

## Matched inference and retained alternatives

OLD100 uses500 fitting occurrences/400 raw groups, EXPANDED1000 uses5,000/3,095. Both retain E280 closed word priors, supplied language/dictionary/ordinary literals/marker units, consumption bound eight and wildcard background1/1000. No spelling rules, parameter fit, E283 learned length weights, occurrence original/action answers or target queries enter inference. Every actual consumed spelling is counted over all candidate words and paths. Thus this comparison changes the raw training sample while fixing the model and source prior; E284's proposals are not a matched sample baseline.

TOP1 selects the largest exact binary64 spelling count per unit when total unit count≥.1, with lexical ties and otherwise abstention. TOP3 keeps that choice and at most two further ranked alternatives with individual expected count≥.1. Both thresholds and the cap are prospective; all alternatives and every eligible wrong proposal remain. Every proposal/inventory/count file is saved and hashed before E267 annotation alternatives are read.

| Sample and inventory | Proposed units | Rules | Rules in annotated fitting alternatives | Annotation membership |
|---|---|---|---|---|
| OLD100 TOP1 | 50 | 50 | 38 | 76.0% |
| EXPANDED1000 TOP1 | 85 | 85 | 53 | 62.4% |
| OLD100 TOP3 | 50 | 104 | 63 | 60.6% |
| EXPANDED1000 TOP3 | 85 | 217 | 95 | 43.8% |

Expanded TOP1 adds35 proposed fold/unit entries and15 matches, exceeding the registered15-proposal/ten-match gains. Expanded TOP3 adds42 matching rules beyond its own TOP1, but only95/217 rules match the annotated set, below half. Compared with old TOP3, it adds113 rules:32 matches and81 annotation mismatches. More correct alternatives and more false alternatives coexist. No proposed top-count margin is below1e-8. Source posterior normalization residual is at most5.91e-14.

Annotation membership is a set-based development check, not occurrence-level recovery, a complete validated meaning or independent language evidence. Counts and folds overlap; totals are not independent key discoveries. E290's necessary substring coverage gate still fails (85/148 below100), and63 expanded unit entries abstain. Closed-source omissions and incorrect source-prior preferences remain unresolved.

## Independent checks and operations

Eight scientific inventory fixtures pass, including boundaries, lexical ties, the nested three-rule cap and retention of TOP1 when individual mass is below the additional-alternative floor. The independently written suffix/successful-prefix reference first matches18,258 exact source-free E288 cases. It reconstructs129,788 OLD100 and245,028 expanded candidate probabilities/moments, checks all3,495 saved observation contributions and 1,348,566 observed/aggregate spelling count entries,296 unit proposals,20 nested inventories, all retained rankings and annotation/gate summaries. Historical individual spelling moments are not stored; their comparisons are complete observation aggregates after source-free qualification. 34,017 prior unique hashes remain intact.


## Interpretation and next step

**Observation:** more raw training improves the number of matching top choices while reducing their matching fraction. **Hypothesis:** multiple spelling candidates could help a correctly normalized rate model recover more words, or their extra false rules could worsen it. A better proposal count alone cannot decide this.

Next register a complete zero-weight execution/resource pilot for all four sample/inventory conditions, with cold and warm repeats and independent likelihood/moment checks. Keep all mismatches. Use measured cost to plan a bounded sample-size × inventory fitting/recovery comparison, including uniform controls, closed-word omissions, full-loss infinities, RAW density reference, ties and high-posterior wrong guesses. Do not select individual rules by annotation correctness or run a threshold/restart grid. Unknown native literal values, source identity and semantic/paleographic anchors remain the later decipherment requirements.

## Plain-language explanation

**Question.** Does a larger sample help us guess what abbreviations replace, and should we keep several possible meanings?

**Approach.** I used the same dictionary and fallback probabilities for the small and large samples. I kept either the strongest spelling guess or up to three guesses, then compared the frozen guesses with historical annotations.

**Findings.** More data gives53 matching top guesses, versus38 before. Keeping alternatives raises the matching-rule count to95, but also adds many wrong alternatives: fewer than half of217 rules match.

**Limitations.** Some guesses match known alternatives without reading a particular word correctly. We still supply the source language and ordinary letters. This is a historical control, not a Voynich decipherment.

**Next step.** Measure the cost of using all these rules, then test whether learning their weights improves actual word recovery.
