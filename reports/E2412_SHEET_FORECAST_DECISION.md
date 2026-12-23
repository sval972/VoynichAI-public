_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2412 | Knowing the preceding word barely helped on another sheet

21 December 2026 · Exploratory development · **Useful gain criterion failed in both readings. Stop this comparison.** Learning complete word pairs raised the geometric mean probability assigned to the actual next spelling by about **0.048% in IT and 0.018% in ZL**. Reassigning the preceding word among comparable training positions did slightly better in both. There is no basis here to propose a word grouping or a meaning. Sensitivity was insufficient for a general exclusion.

## What the forecast could see

[Registered question](../experiments/E2412_SHEET_FORECAST.md). Keep all faces of a sheet together. Fit on four of five folds, tuning weights within those four, then predict each eligible next word on the other sheets. The baseline knows text layout, preceding edges and width, visible page vocabulary and opportunities for exact and near repeats. Both laws can spell unseen words. The addition learns complete predecessor–successor counts. Neither is given the answer's length. Unlike [E2190](E2190_LEARNED_LEXICAL_TRANSITIONS_REPORT.md), these positions are contiguous within the recorded line, with the same repetition components available to both fits. These different populations cannot establish a before-and-after improvement over E2190.

Average log probability differences within each sheet and weight sheets equally. A positive number means better prediction. The fixed [benchmark](../experiments/E2412_CALIBRATION.md) was **0.016962 bits per word**, half the smaller intact Latin gain. The comparison also required positive gains outside recent returns, after every one-sheet omission and over disrupted training identity.

|Strict view|Positions / sheets|Gain in bits|95% fixed-fit resampling range|Drop-one range|Over disrupted|Outside recent|
|---|---:|---:|---:|---:|---:|---:|
|IT|19,502 / 46|0.000687|−0.000010 to 0.001459|0.000464 to 0.000773|−0.000123|0.000689|
|ZL|7,640 / 45|0.000253|−0.000401 to 0.000982|0.000040 to 0.000343|−0.000244|0.000270|

The small gains survived every single assessment-sheet omission. Both resampling ranges include zero. These intervals hold fits fixed, share training evidence and cannot measure refit uncertainty. In overlapping fitting sets the disruption changed 31,534 of 78,008 IT identities and 10,167 of 30,560 ZL. It left many narrow strata unchanged. A single disruption is a diagnostic, with no randomization significance claim.

**Strongest rival.** The added component can improve the mixture even after identity is disturbed. Edge and layout constraints, local reuse and chance concentration can therefore explain this small advantage. On words first seen on the page, the advantage over disruption was still negative in both. Immediate returns were 177 IT and 73 ZL versus baseline expectations 186.45 and 89.32. Interrupted returns were 169 and 73 versus 157.98 and 74.42. The added law changed each expectation by less than 0.2. The two readings share physical material.

**Prespecified checks.** On 6,608 common ordinal positions gains were 0.001035 and 0.000246. Under local admission despite damage elsewhere, IT gained 0.000640 on 19,738 pairs and ZL 0.000475 on 15,288. Both missed the benchmark. Strict TRAIN gains were positive and VAL gains negative in both views. Both labels belong to the exploratory pool. No re-selection. [All components, repeats, labels, hand, variety and diagnostics](sheet_pair_coverage/development.md) · [Coverage and limitations](SHEET_PAIR_COVERAGE.md).

## Why this stops short of exclusion

[All calibration results](sheet_pair_coverage/calibration.md). Latin set the scale at gains of 0.03913 and 0.03392. Plain Gothic (0.04532 and 0.03200) and [Farmer's recipe instructions](../literature/notes/E2412_COOKBOOKS_20261221.md) (0.19579 and 0.15665) passed both layouts. Spelling noise dropped Gothic ZL to **0.01440**, below the benchmark. This is one failure within a dependent sensitivity, with no alternative threshold. Two intact check sources passing out of two give only 34%–100% Wilson limits even under a hypothetical independent-work sample. They are purposively selected and reflowed, with different orthographies and repeated exposure.

In both layouts and jointly, 20/20 large planted draws passed and 0/20 recurrence-only draws passed. The respective 95% Wilson ranges across seeds are 83.9%–100% and 0%–16.1%. These meet the empirical targets on those generators. The planted effect was about 1.6 bits, far above the benchmark. Neither a 5% general false-positive bound nor reliable detection near the benchmark follows. Sparse pair recurrence, variable rendering, segmentation error or dependencies beyond one predecessor remain possible. No change to language, copying or hypothesis judgments.


[Model](../experiments/E2412_MODEL.md) · [Execution lock and exposure scope](../experiments/E2412_DEVELOPMENT.md) · [Calibration audit](../tools/audit_sheet_pair_calibration.py) · [Sheet arithmetic](../tools/sheet_pair_tables.py). Implementation and fold checks are internal. This work carries no independent confirmation credit.
