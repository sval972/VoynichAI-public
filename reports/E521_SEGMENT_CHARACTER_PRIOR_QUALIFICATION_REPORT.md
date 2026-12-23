_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E521 — Segment probability arithmetic qualifies; usefulness is untested

Nine scientific fixtures pass. All 147 complete synthetic training configurations and 4,998 saved text scores agree with an independent full-event count construction and recursive probability calculation. The audit checks normalization at 1730 stored or declared unseen histories. The registered alpha=0.5 and backoff strength tau=5 are fixed, not selected on natural candidate results.

The finite predicted alphabet consists of training codepoints plus END and UNK. START is only a history sentinel. Every segment resets history and contributes one END event; empty segments are supported. Exact Unicode literals remain separate. Unseen codepoints collapse to UNK, so these are probabilities for a category view, not exact arbitrary-Unicode string probabilities. No normalized spelling or hidden cross-sentence concatenation occurs.


Both storage guards are clean. No natural text, key candidates, model weights, protected data or native script entered this qualification. Next freeze natural fitting and the known-control evaluation before scores, comparing length, unigram and fixed context orders. Include the known truth as an explicitly oracle-supplied audit control and preserve missing-answer failure.

## Plain-language explanation

**Question.** Does the small model calculate its probabilities correctly?

**Approach.** We tested every combination in a small synthetic set, checked the arithmetic independently, and made sentence starts, endings and unfamiliar characters explicit.

**Findings.** The calculations agree across all tested cases.

**Limitations.** Correct arithmetic does not mean useful predictions. The model may prefer short or familiar-looking wrong readings, and it cannot know whether the correct answer is in a candidate list.

**Next step.** Train on the frozen external texts and test whether context helps select the known correct reading beyond simpler baselines.
