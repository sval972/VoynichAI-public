_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1635 — Count conflicts survive paired readings below the registered group margin

## In plain language

We matched lines where the two readings agree after collapsing
repeated `i` and `e` signs. For each run we also required that the
rest of its word agree exactly. Then we gave a deterministic
guessing rule the easier of the two recorded counts at every
position, even when that would require choosing different readings
within a line.

Even with that extra freedom, a rule using only the stated visible
word information must miss some counts. For `i`, the minimum is
about 12.2% when each manuscript group gets equal weight and 22.8%
when each occurrence gets equal weight. The group-weighted result
falls below the registered 15% margin. Both readings contribute
different allowable counts in seven groups. The audit reproduces
the full calculation exactly.

Some identical inputs have disjoint possible counts in different
groups. This establishes a limit on a deterministic rule within
the matched cohort. It does not settle why the counts differ or
what the scribe wrote. Next test whether either page context or
the immediately preceding word can help on ambiguous visible words.

## Frozen evidence

`PAIRED_RUN_FLOOR_DECISIONS`, exact `AUDIT_PASS`, freeze
`548fc092f8afc302a7bbbb09465beed126fe60a2`. There are 441 exact
shared tails and 16 additional collapsed-tail matches, 222 different
collapsed common tails, and 3/896 single-view rows.

| Sign | Aligned events / groups | Alternate-count events / groups | Group-weighted lower–upper | Pooled lower–upper |
| --- | ---: | ---: | ---: | ---: |
| i | 580 / 40 | 12 / 7 | 12.2409%–12.3659% | 22.7586%–22.9310% |
| e | 1,449 / 39 | 5 / 4 | 9.6117%–9.6117% | 16.5631%–16.5631% |

Disjoint count conflicts at identical visible inputs involve
39 groups for i and 35 for e. The i alternate-count breadth rule
passes and the e rule misses. Neither group-weighted floor exceeds
.15. The lower bound permits an independent reading choice at each
event. The upper bound uses one complete reading per line with a
single feasible deterministic map. The bounds concern this finite
aligned sample, with no held-out error estimate, physical alphabet,
language, meaning or certified intermediate breakthrough.

Complete outputs byte-identical, SHA256
`7aba3666281d50785d77627aaea87df4650c6054fa73cd944fec43d9e42d4d89`.
Producer 1.30 s and auditor 1.85 s, under 96 MB. Both exact TRAIN
passes closed. No raw, protected, images, outside input, earlier
