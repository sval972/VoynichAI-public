# E994 — Preserved figure and scoped whitespace exception

## Plain-language explanation

**Question.** Does the inherited SVGspacing lint change the research evidence?

**Approach.** Preserve the original lint return, compare the copied figure with
the prior paper byte for byte, and check every other amendment file under the
normal whitespace rules without displaying captured source lines.

**Findings.** The921warnings concern only the unchanged inherited SVG. All
other amendment text passes. The amendment was committed before that nonpass
was resolved; this ordering error is retained explicitly in the receipt. A
narrow hash-bound exception preserves the original figure, not a global lint
disable or a rewritten passed check. No scientific value/figure changed.

**Limitations.** The original lint return remains nonzero; byte identity is
not scientific validation of the old figure. Its scope remains its original
experiment, not a new alignment result. No source/holdout/meaning claim follows.

**Next step.** Keep this exception with the inherited artifact, check all new
completion text, and gate subsequent commits on the actual lint outcome.
