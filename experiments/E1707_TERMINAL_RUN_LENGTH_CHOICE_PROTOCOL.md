_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1707 — Do identical surrounding spellings favor longer runs at line ends?

## Bounded decision

1. Select the exact-scaffold position contrast. E1703 finds
   several lengths in the same local scaffold and E1704's
   within-line allocation test has no joint decision. E1646
   adjusts speculative piece widths and fails its full-spelling
   predictions. The present outcome is the actually recorded
   run length when the remaining spelling is already supplied.
   A line-end extension process predicts longer terminal runs,
   shortening predicts the reverse, and a page repertoire
   unrelated to terminal position predicts no signed shift.
2. Park re-estimation of E1646's latent width model.
3. Park new physical evidence. E1364 concerns whole-line
   length and E1170 concerns a distinct illustration-defined
   width scope. The current test uses neither as a physical proxy.

## Sources and cohort

Use the exact E008 derived TRAIN archive once per phase.
SHA history UNKNOWN, reconciled with E008, E1603, E1646,
E1699 and E1702–1704. Keep ZL and IT separately. Project
strict word-internal maximal i/e runs after the actual first
word, with exact line and page identities. Scaffold is the
literal prefix and suffix outside the run. Terminal means the
actual last word under that strict reading. The matched anchor
panel contains universally matched words with exact spelling
and terminal status agreed by both witnesses. No width,
lexical interpretation or prior result payload is supplied.

To prevent multiple occurrences on one line from dominating,
choose one position per line and scaffold using the smallest
SHA256 of line ID and word index, with deterministic index
tie break. Selection has no run-length input. Recompute
selection separately within the full and anchor panels. Report
all excluded alternatives and hashes of the selected sites.
Compare only cells at the same page and scaffold with both
terminal and nonterminal positions and at least two lengths.

## Exact rank contrast and randomization

In each cell compare every terminal length against every
nonterminal length. Score +1 if terminal is longer, −1 if
shorter, and zero on ties. Pool pairs within each physical
group and weight groups equally. Report exact signed score,
reference rank and per-group counts. Under exchangeability
of length assignments within each fixed page/scaffold cell
the statistic has expectation zero. Retain each histogram,
role, eligible position and pair denominator. Randomize the
same lengths over the fixed roles independently by cell.

Use 1,999 seeded assignments at 1707000 + 100 times witness
index + 10 times sign index + panel index. The two-sided
inclusive rank includes the observed assignment. Each full
witness needs 40 mutable pairs in 10 groups, each anchor
panel 20 in eight. A joint positive or negative shift needs
full absolute points >= .10 and ranks <= .05 in both witnesses,
and the same sign in both anchor panels. Keep i primary and
e separate. Unsupported panels remain explicitly unscored.

The result compares typed outcomes at positions within the
recorded segmentation. Line position can covary with grammar,
lexical selection or editorial practice. The comparison supplies
no physical capacity, production order, language or meaning.
Qualify rank ties and permutation expectation exhaustively,
opposed synthetic position laws, actual metadata loader, and
full invented archive with separate audit. Hard 180 s, 512 MiB,
16 MiB final and 4 MiB progress, with no native retry. No raw,
