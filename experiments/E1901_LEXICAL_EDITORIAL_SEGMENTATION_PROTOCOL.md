# E1901 - Do complete word identities help recover recorded partitions?

## Decision

E1900 recovers many editorial breaks from facing signs and
from productive spelling. Their fixed product lowers the
probability of the recorded partition. Here test a different
source of information, the exact identities and frequencies
of words on other pages. A model based on character shape
alone predicts segment likelihood from its width, role and
preceding signs. A complete-word model additionally favors
previously seen spellings at the same width. A gain against
both productive spelling and the edge-only law would isolate
useful vocabulary evidence in complete editorial segmentation.

E1228 predicts observed unspaced strings, E1229 estimates
hidden repeat rates and E1900 measures complete partitions.
E1860 and E1899 use a single deliberate space removal.
E1901 adds fitted whole-word identities at all possible
segments, with every recorded break still hidden.

## Source and scoring scope

One producer and one auditor pass of the exact E008 derived
TRAIN archive only, SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
The bounded lookup returns UNKNOWN. Reconcile with E008,
E1228–29, E1876, E1899 and E1900. Prior exact passes remain
closed. No natural disputed examples, protected data, raw
transcription, images, historical or outside access, or retry.
Retain both strict witnesses separately. Match every E1900
word and line count, geometry, and both baseline outputs.

Use the entire continuous line, a common minimum of three
words, E1900's width and continuation distributions and the
same candidate partitions. True widths, word counts and
breaks are hidden. EDGE and SPELL reproduce E1900. LEX
replaces only SPELL's per-segment conditional emission.
For a segment of width n, let C be the number of occurrences
of all fitted width-n words, T their number of distinct types,
and c the count of this exact segment. LEX gives probability

    (c + T * P_spell(segment | width, candidate role)) / (C + T).

The counts pool fitted roles. The fallback spelling law has
the same candidate roles as SPELL. If C is zero, LEX uses
SPELL exactly. This gives positive mass to unseen spellings
and fixes the lexical weight without a search. Lexical spellings
and all other coefficients are fit outside the held physical group.

## Frozen decision and resources

Use the exact partition posteriors and boundary marginals from
E1900. Require at least 25 groups and 200 lines per witness.
A LEX advantage requires gains over SPELL and EDGE above .025
bits per original word and 1 percentage point exact recovery,
at the point, all single-group deletions, and positive group
intervals in both witnesses. Use equal physical groups and
2,000 draws with seeds 1901000 and 1901100 plus contrast offsets.
Report the separate SPELL comparison even if EDGE stays better.

Report boundary precision, recall, Brier error and exact
recovery. Separate lines by whether more than half the actual
words are familiar outside the held fold. These are diagnostic
cohorts and their labels enter no forecast. Use 15 groups and
100 lines per diagnostic, and fixed seed offsets. They cannot
rescue a primary nonpass. This comparison tests editorial
partition prediction. A vocabulary effect alone supplies neither
word meanings nor a historical alphabet or segmentation.

Verify the lexical score on a fully enumerated model including
unseen cases, reuse E1900's exact partition tests, and run
both full-size invented phases. Expect under 230 seconds per
phase, hard 300 seconds, 512 MiB and 16 MiB. Checkpoint by fold
and preserve any initial failure.
