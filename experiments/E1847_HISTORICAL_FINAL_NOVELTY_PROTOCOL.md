_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1847 — Is final-word unfamiliarity stronger than in known historical writing?

## Bounded decision

1. Select a known-text control for unfamiliar line endings at equal vocabulary exposure. E1838 and E1842 find systematic difficulties forecasting unfamiliar finals. E1843 narrows two observed donor explanations. E1694's historical control removes roles and tests a model-based compulsory-start floor. E1696 changes role-specific novelty floors in Voynich, and E1826 tests documented variant identity. None compares final versus body unfamiliarity within intact same-width lines at the same fitting token budget. A position-neutral inventory predicts no increase after conditioning on the available words. Both texts could exhibit an increase through ordinary line layout or writing conventions. A substantially stronger native increase would distinguish this scope from the known control.
2. Park another exact-return or adjacent similarity variant. E1845 leaves the main covariance open and E1846 has too few mobile cases. More small changes would not address known-text specificity.

Use one pass per phase on each exact E008 derived TRAIN, E013 aligned record archive and E013 run archive. All literal SHA histories returned UNKNOWN within bounded coverage and were manually reconciled with E008, E013, E1265, E1694, E1819 and E1826. Use the existing paired reconstruction and all dispositions. Preserve abbreviated and expanded forms separately. No raw sources, protected data, images, outside access or native retry.

## Geometry and fitting exposure

In Voynich use each strict witness's original lines with at least three words. In the historical control require exactly one paired accepted run for the recorded page/line, at least three accepted words, and no excluded record assigned to that page/line. This avoids treating a known gap as a physical line edge. A complete admitted line still reflects editorial coverage. Keep all original tokens in the off-fold vocabulary budget, including first words. Do not use first words as scored occurrences.

For each representation, fix the fitting budget at 3,000 tokens. For a word seen f times among N eligible tokens of the other four physical folds, compute the chance it is absent in a uniformly selected size-3,000 sample without replacement. This is the ratio of combinations C(N−f,3000)/C(N,3000), with zero numerator when necessary. Integrate the sample exactly as a probability, without choosing a favorable vocabulary draw. The calculation uses counts only, no selected forms or parameters. The native two panels use their original literal EVA for novelty and both EVA/STA1 widths for matching. The historical panels use their respective literal abbreviated or expanded spelling for novelty and both form widths for matching.

On a scored line require at least one noninitial nonfinal word at the final word's exact paired widths. Compare the probability of unfamiliarity of the final word with the average for those body candidates. The uniform slot assignment among this fixed inventory has expected difference zero. Include equal-score lines, record unscored lines and widths, and weight lines equally within group then physical groups equally. A historical group is one documented page event. No matching of glyph identities, author or genre is assumed.

## Decision

Require enough fitting tokens in all five folds, 25 physical groups, 150 scored lines and 50 scored lines with unequal candidate probabilities in each panel. Record denominator and novelty probability decomposition. Use 2,000 physical-group draws and every one-group deletion, with the historical pair sharing group draw indices. A within-panel positive effect needs more than .02 in full and all deletions and a positive lower resample endpoint. A native-over-historical contrast needs this margin in every native/history combination and every independent one-group deletion combination, and positive lower endpoints of differences from independent native and historical group draws. Native and historical group identities are unrelated. Use seeds 1847000 for ZL, 1847001 for IT and 1847002 for both historical forms, sharing draws for all contrasts using the same panel.

Report NATIVE_STRONGER if both native effects pass and all four native-over-historical contrasts pass. Otherwise report SHARED_FINAL_NOVELTY if all four within-panel effects pass. If either condition lacks required support, report UNASSESSABLE. Otherwise retain all estimates and report OPEN. One edition cannot establish general specificity or a language. Position matching conditions on each actual inventory and does not show how any word was produced.

Qualify sampling probabilities by exhaustive or exact combination checks, matching with first-word exclusion and historical barrier refusal, paired scope accounting, effect decisions and both full invented phases. CPU expected under one minute per phase, hard 180 seconds, 512 MiB, 16 MiB output. Progress after each source and representation. Preserve partials and retire unused passes after failure.
