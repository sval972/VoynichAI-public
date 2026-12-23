_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2412 exploratory freeze | 21 December 2026

Before external fits or any manuscript comparison. [Registration](E2412_SHEET_FORECAST.md), [model](E2412_MODEL.md), [two TRAIN controls](E2412_EXTERNAL.md), [recipe eligibility](../literature/notes/E2412_COOKBOOKS_20261221.md), [engineering disclosures](../reports/SHEET_PAIR_REHEARSAL.md). The [batch driver](../tools/sheet_pair_calibration.py) wraps the unchanged case scorer to separate Latin plain and commit its reference before any other fit. Original older all-variants command is not the launch path. Use the same section projection and ordered masks throughout. One study, no historical hold changes or confirmation.

* Latin plain sets scale only. In each layout require positive equal-sheet added minus baseline gain, positive added minus disrupted gain, positive added minus baseline outside the preceding eight intact words and at least one actual training identity change per outer fit. If all pass use half the smaller raw gain as the common benchmark. Otherwise commit uncalibrated and retain diagnostics only. No threshold replacement. Sparse movement or failure to test identity limits conclusions even when a change occurs.
* Exactly 20 independent seeds 24121000…24121019 for the existing repeat family and 24121100…24121119 for the existing link family. Pair layouts by seed. All are distinct from 24120001 and the short pilot. Reuse the existing uniform 36 equi-edged words, 1/6 recent-copy mixture or deterministic cyclic successor every second slot. Fill the whole layout before masking. No full-layout tuning. Per layout and by conjunction, report positive counts and two-sided 95% Wilson intervals across seeds. Target ≥16 of 20 positives with planted links and ≤1 of 20 positives with recurrence alone. Without scale report raw ranges. This checks a large signal and a specific constructed rival only. It cannot establish sensitivity at the practical threshold or robustness across authors. Pairing and repeated layouts never multiply independent samples.
* Run from root under isolated local Python. Commands below accept no alternative sources. Six local processes maximum, 480 seconds per case. One JSON per completed fit, pause file prevents further launches on error. Preserve incomplete cases and check receipts on restart. Benchmark and both scale receipts must be committed before the next two batches. No payloads or old control scores used for fitting.

      python -I -B -S tools/sheet_pair_recipes.py check
      python -I -B -S tools/sheet_pair_calibration.py check
      python -I -B -S tools/sheet_pair_calibration.py scale
      python -I -B -S tools/sheet_pair_calibration.py external
      python -I -B -S tools/sheet_pair_calibration.py synthetic
      python -I -B -S tools/sheet_pair_calibration.py report
