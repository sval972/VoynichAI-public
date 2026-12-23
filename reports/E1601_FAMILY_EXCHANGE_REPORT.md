_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1601 — Nearest-neighbor and line-wide family rules remain unresolved

## Plain-language account

We asked whether related spellings tend to occur next to each other or
simply somewhere on the same line. For each comparison we kept a page's
words and exact repeat pattern. We exchanged two words everywhere on
that page, with their lengths, edge marks and frequencies by line
position matched. The two forecasts tried to recognize the recorded
layout. One used neighboring contacts between spellings that differ by
one edit. The other counted those contacts anywhere on the line.

Both readings contained enough cases where the rules made different
predictions. The line-wide rule beat the adjacent-only rule in ZL, but
they were nearly tied in IT. Neither rule reliably beat both its rival
and the equal-chance forecast in both readings. The choices also shared
many words and positions. This leaves the comparison unresolved, even
after controlling exact repeats. It establishes no historical copying
rule or reading.

The next comparison uses a documented abbreviation intervention to ask
whether the same kind of one-edit relationship can arise between written
variants of one expanded spelling or between distinct expanded
spellings. That provides a concrete control on how much meaning can be
inferred from a near match.

## Frozen evidence

`UNRESOLVED_FAMILY_PLACEMENT`, `AUDIT_PASS`, freeze
`7f9af98f09b121bfaaa72db60a73c0e3f996a65f`. Group-balanced held-fold
log gains in bits per informative binary exchange, with descriptive
fixed-data group ranges.

| Witness | LOCAL minus LINE | LOCAL minus FLAT | LINE minus FLAT |
|---|---:|---:|---:|
| ZL | −.124552 [−.266374, −.011362] | −.085469 [−.220461, .019013] | +.039082 [−.028326, .102838] |
| IT | +.000282 [−.044417, .045019] | +.021160 [−.030899, .077810] | +.020879 [−.018131, .059441] |

All 682/1,575 strict lines retained. Among 1,714/7,400 legal exchanges,
583/2,345 are score-variable in 29/41 groups. Adjacent-only changes
give 45/106 events in 15/27 groups. Line-wide-only changes give 342/1,540
events in 22/38 groups. Both gates pass. The fixed .01-bit joint rule
does not pass. Each rule has exactly one fitted parameter and the two
conditional layouts have total probability one. This conditions on the
original word bags and exact position sets at page scale. It does not
generate an unconditioned manuscript. No certified breakthrough.

Independent pair-incidence and explicit swap counts agree exactly.
Maximum resample difference 1.111e-16. Producer 3.487 s, auditor 4.691 s,
peak working set below 106 MB. Two derived TRAIN passes consumed and
