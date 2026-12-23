_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1633 — Recover a hidden literal run count with total word length withheld

## Observable and exact sources

Use the pinned E008 strict derived TRAIN conversion once per phase.
The bounded checksum history miss is reconciled through E008,
E1588 and E1613–32. Keep both strict readings, original line
identities and exact retained tails. Omit actual manuscript word
one. No older result payload, protected output, raw transcription,

For each maximal literal i or e run in a retained lowercase word,
hide the entire run and replace it with one marker. Its sign is
given. Other characters and any other runs remain visible. Predict
the count from categories 1, 2, 3, 4, 5 and 6 or more. Preserve
exact raw counts even inside the final category. No exact total
word length or hidden count choice is supplied. Each law receives
the same available shell, retained word role, run location
ONLY/START/BODY/END and number of visible signs.

## Three complete forecasts

Fit separately by sign and outside the entire query physical fold.
ROLE uses the exact role, run location and visible size, with four
uniform count pseudo-events. FLANK adds the immediate visible sign
on each side, or the corresponding boundary marker, and smooths
with eight ROLE pseudo-events. SHELL uses the complete masked word
at the same shape, with eight FLANK pseudo-events. If the full shell
at its shape was unseen off-fold, SHELL equals FLANK exactly.
The same positive menu is used in every context.

Require 200 runs in 20 groups and 80 unseen-shell runs in 15 groups
in both readings for each sign. Score all and the unseen subset
on support. Use equal-group correct-count log2 gains and 2,000 paired
draws at 1633000 plus 100 times witness index, ten times sign index
and cohort index. Productive flank information requires FLANK
over ROLE by more than .02 bits and lower descriptive bound above
1e-10 in both witnesses and cohorts. Extra whole-shell information
requires SHELL over FLANK and ROLE under the same rule on all
runs in both views. Report separate flags. The i endpoint is
primary from E1621 TRAIN. Report e separately.

Independently of score support, enumerate identical sign, shape and
shell inputs with more than one recorded raw count. Record conflicts
between different physical groups. An unrestricted deterministic
rule given exactly these inputs must miss at least the total
minority count in those cells on this finite sample. This is not
an estimate of predictive error or proof about unseen context.
The recorded target counts are typed codepoints with no physical
unit, language or meaning inference.

Verify exact six-category normalization, unseen backoff, hidden
total length, raw overflow, different-group conflicts, support
refusal, actual gzip JSON Lines and complete saved audit. Expected
under a minute per phase. Hard caps 180 s, 512 MiB, 16 MiB final
and 4 MiB progress. Preserve first failures and retire unused
passes. No retry, additional contexts or source expansion.
