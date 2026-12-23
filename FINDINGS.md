# What we learned and what remains open

[Research guide](RESEARCH.md) · [Prior scholarship](literature/notes/research_map.md) · [Overview](README.md) · [Methods](METHODS.md) · [Evidence index](SOURCES.md)

The most useful distinction is between predicting a sign, identifying how a text was produced and reading what it says. Success at the first task leaves the other two open.

These examples illustrate different kinds of evidence, including a forecast tested on reserved material, a mathematical exclusion, failed controls and unresolved questions. This is a retrospective selection. It cannot estimate how often a hypothesis succeeded across all the comparisons tried. A study number identifies a record, not an independent replication.

## September and October 2026 · Predicting signs

The initial inventory counted 22,223 overlapping readings in five transcriptions. Editors disagree about signs and spaces. Counting their versions of a passage as independent evidence would inflate the sample. Later comparisons often use IT (a Takahashi reading) and ZL (a Zandbergen reading) separately.

**Where words and lines end ([E030](reports/E030_POSITIONAL_INVENTORY_REPORT.md)).** In the strict ZL sample, 145 of 146 occurrences of `m` and 982 of 991 occurrences of `n` ended a token. Yet 101 of those 145 final `m` signs ended a line, against only 96 of 982 final `n` signs. IT showed the same contrast. A model that ignores line position can mistake a layout effect for a spelling rule.

**Across a space ([E128](reports/E128_PROSPECTIVE_VALIDATION_REPORT.md)).** The test fixed a rule before scoring 18 reserved physical groups. Given adjacent word lengths and position in a four-word window, it asked whether the preceding word ended in `y` when predicting the chance of initial `q`. The gain was 0.047–0.053 bits per prediction across two readings and two sign conventions. Using the full preceding final sign improved the pooled scores further, but that extra benefit reversed in one subgroup (Currier A under STA) in both readings. The four views overlap. Those groups have since been seen and cannot provide another blind replication.

## November · Testing explanations against alternatives

**Six ways to produce text ([E2359](reports/E2359_MECHANISM_DECISION.md)).** A comparison used 27 measurements to test fixed versions of a Naibbe cipher, self-citation, abbreviated script, a grille, a coordinate code and plain substitution. On simulated ZL material it recognized Naibbe and self-citation in 10 of 10 trials each. It recognized abbreviated script once and plain script zero times. Removing the true answer often made it choose a wrong one.

No entry met the joint threshold on ZL. IT lacked observations for a required check. One specific failure is easy to see. The fixed grille could produce only 664 distinct words, while 711 lines agreed upon by both readings contained 1,808 distinct words. Renaming signs one-to-one cannot close that gap. Other grilles remain possible.

**Labels and pictures ([E2360](reports/E2360_ATLAS_DECISION.md)).** The atlas counted 254 zodiac and 178 pharmaceutical inscriptions. Fifteen of sixteen sides received visual inspection. Eleven inscriptions fell inside ten vessels. A label might name the contents, the vessel or one component. Four pharmaceutical and six zodiac forms recurred across leaves in both readings. None had a supported pictured referent on both leaves. Spelling predicted editorial categories better than it identified independently located objects. There was no basis for assigning a word meaning.

**A running counter ([E2365](reports/E2365_F49_WORD_TALLY_DECISION.md)).** A simple contradiction rules out a proposed interpretation of the first 21 marginal signs on f49v. The same transition occurs over intervals that differ by too little to complete a cycle. The [worked example](METHODS.md#the-counter-on-f49v) shows why uncertain spaces cannot fix it. Other counting schemes remain open.

## December · What survives a change of page?

**A common caption list ([E2404](reports/E2404_PRIVATE_STA_LIST_DECISION.md)).** Earlier pooled counts guaranteed at least 25 slots. Keeping the eight panels separate raised that floor to 41. The [proof](METHODS.md#the-caption-list) uses sign repetitions alone. This excludes a specific list of 30 even if every panel can rename its signs. It supplies no caption meanings.

**Known historical texts ([E2405](reports/E2405_HELD_WORK_GRAMMAR_DECISION.md)–[E2406](reports/E2406_HISTORICAL_TOURNAMENT_DECISION.md)).** None of five processes met the grammar selection rule. In a subsequent whole-work test only one of six benchmarks passed. Recognition of Naibbe on Dante failed to carry over to Manzoni at the required level. A credible identification method also needs to decline an answer when the right one is missing.

**Whole words ([E2412](reports/E2412_SHEET_FORECAST_DECISION.md), [E2418](reports/E2418_REPEAT_DECISION.md)–[E2420](reports/E2420_PASSAGE_DECISION.md)).** A five-fold comparison held sheets together. Its baseline already knew layout, word edges, page vocabulary and repetition opportunities. Adding complete neighboring word pairs raised geometric mean probability by just 0.048% in IT and 0.018% in ZL. Reassigning predecessors among comparable positions did slightly better. This test had limited sensitivity. A small effect could have escaped it.

Repeated words clustered on lines but appeared side by side less often than expected under length-matched reordering. Alternative divisions could reverse either result. Two herbal vocabularies failed to yield a shared shortlist. Even 195 cross-gathering line pairs sharing a 15-character sequence in both readings need caution. Over four fifths of each reading's matches linked the same two gatherings. Shared vocabulary could account for them.

**Editorial agreement ([E2429](reports/E2429_DRAWING_EDGES_DECISION.md)–[E2430](reports/E2430_AFTER_PROFILE_DECISION.md), [E2445](reports/E2445_EXCLUSIVE_DIVISIONS_DECISION.md)–[E2447](reports/E2447_GRAPHIC_RECORDS_DECISION.md)).** Initials after a recorded drawing interruption resembled line starts. A follow-up failed its controls for a distinct predictive profile. Only 143 of 388 marked locations supported a direct comparison. In all 143 the editions placed the interruption after exactly the same number of letters. This could reflect shared editorial conventions.

Even with identical letters, 74 of 749 strict rows disagreed on spacing. None of the 78 divisions recorded in just one edition had a counterpart unique to the other edition one letter away. In another sample, only five spacing disagreements were observed around differing letters and comparison sites. That is too little evidence to establish independence. Keep the editions separate and preserve uncertainty.

**Attribution and dating ([E2448](reports/E2448_ATTRIBUTION_SUPPORT_DECISION.md) and [material audit](reports/material_date/INDEX.md)).** Among 138 eligible panels only ten of 40 possible combinations of attributes occurred. No comparison between attributed hands survived every tested loss of physical material. A writer effect remains unresolved. Separately, the reported 1404–1438 interval at 95% concerns parchment. The available summaries did not establish four independent dates or allow the calculation to be reproduced. Storage and later additions leave the writing date open.

## What would change the conclusion?

A useful proposal specifies its sign inventory, treatment of uncertain spaces and allowed exceptions before prediction. It should beat layout and repetition controls on different sheets, distinguish alternatives on known texts, and make a meaning prediction checkable without using the same proposed reading to grade it. A successful spelling forecast alone cannot supply that last step.
