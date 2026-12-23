_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1600 — Hard word roles exclude recorded parses and leave ambiguity

## Plain-language account

We removed the internal spaces from 441 complete retained line tails.
Each possible parse had to match the whole literal string and both
grouped sign sequences. One rule allowed any of 338 corroborated words
where it matched the signs. The other also required that each word had
appeared in the same part of a line on training folios outside its
assigned evaluation fold.

The first rule could reproduce the recorded parse on 84 tails. It gave
more than one parse on 72 of those. Adding the role requirement preserved
only 23 of the recorded parses, and none of the 72 previously ambiguous
cases became uniquely correct. Six lines still had two legal parses
with exactly the same word count, one each in six manuscript groups.
That falls short of the eight-group persistence criterion, while
providing exact examples of the remaining ambiguity.

The finite vocabulary includes forms attested in some evaluation groups.
The low coverage therefore limits what this particular code can recover,
even with a favorable inventory. Stronger restrictions can make a parse
look unique simply by excluding the recorded one. The result leaves open
whether a productive spelling law or another kind of evidence can
recover the gaps. Park hard inventory and role filters for recovery.

## Frozen results and verification

`UNRESOLVED_COMPLETE_TAIL_CODE`, exact `AUDIT_PASS`, freeze
`7b621e1923b29f903d947a0e9518706ea4f39575`. Both support gates passed.
The complete 1,578-locus ledger retains all mismatched or single-reading
dispositions. The 441 concordant retained tails include 3,063 words.

| Outcome across the 441 tails | Any admitted word | Role supported outside fold |
|---|---:|---:|
| Recorded path admitted | 84 | 23 |
| Correct unique parse | 12 | 2 |
| Recorded path and another parse | 72 | 21 |
| Recorded path and another parse of the same count | 15 in 10 groups | 6 in 6 groups |
| No legal path | 282 | 377 |
| Unique path differs from recorded | 5 | 4 |

The equal-group retention of recorded paths is 125/744, or 16.8%.
Pooled retention is 23/84. The equal-group recovery of previously
ambiguous tails is zero. Neither finite decision criterion is met.
All same-count alternatives on recorded-compatible tails decompose
into excursions over at most two recorded words. This does not imply
all lines, codebooks or possible whole-line ambiguities share that
property. The input omits the first manuscript word, fixes both
transcription groupings and includes a population minimum of two words.
It does not identify intended word boundaries, grammar, language
or meaning. No certified intermediate breakthrough.

The full producer and auditor artifacts are byte-identical. Independent
forward/backward path counting and independent local factorization
methods agree. Producer 1.676 s, auditor 2.199 s, working set below
96 MB. Two exact derived TRAIN passes consumed and closed. No protected,
