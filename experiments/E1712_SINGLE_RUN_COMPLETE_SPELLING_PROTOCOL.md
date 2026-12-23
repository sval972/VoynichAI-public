_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1712 — Can a duration law generate complete single-run spellings?

## Bounded decision

1. Select a constructive predictive test. E1700 excludes
   stationary continuation for the literal i counts. E1703
   supplies the true scaffold and finds local alternatives.
   E1628's broader whole-piece models supply total width and
   underproduce ii and adjacent relatives. Here predict every
   letter and width in a narrower declared word class. Compare
   a stationary clock, a two-phase clock and a sequence of
   one- or two-mark pieces. The latter two share parameter
   count and can differ on longer runs. Complete generation
   checks whether improving duration is sufficient.
2. Park additional prefix and neighboring-edge refinements
   after E1710 and E1711.
3. Park wider language and protected access. No result from
   the E1708 reused comparison enters this design.

## Fixed information budget

One exact E008 derived TRAIN pass per phase. SHA history
UNKNOWN, manually reconciled with E008, E1621, E1628,
E1643, E1700, E1703 and E1710–11. Preserve strict ZL/IT.
Each view supplies the positions of retained words in the
class containing exactly one maximal internal run of the
target sign i or e and no other occurrence of that sign.
Predict the complete word given that class and SECOND,
INTERIOR or LAST. No target length, scaffold, endpoints,
source word identity, prefix status or physical widths are
given. Actual manuscript first words are excluded.

Every model uses the same normalized scaffold law. Fit the
empirical prefix/suffix pairs off-group by role, plus twelve
pseudo-observations from an open fallback. That fallback
draws each flank separately as a nonempty geometric length
and a sequence of IID non-target codepoints. Fit its stopping
and codepoint probabilities once off-group, with half-count
smoothing. Every legal complete word has positive probability
and a unique prefix/run/suffix factorization. Scoring multiplies
the full scaffold probability by the exact run probability.

GEOM uses one stationary continuation rate. CLOCK uses one
rate after the first mark and another after every later mark.
BURST draws a geometric number of pieces, each independently
one or two marks, and sums their widths. Fit each probability
on the same fixed grid .02,.04,...,.98 by off-group
likelihood, separately per sign and witness. GEOM has one
parameter, CLOCK and BURST two. Rounding the training
objective to 12 decimal places and preferring the smaller
grid tuple resolves numerical ties. Score exact full widths
using a recurrence and independently by summing piece counts.

## Frozen decisions

Full support 200 words/20 groups and novel support 80/15 per
view, where the literal spelling is absent off-fold. Compare
equal-physical-group proper log scores in both views and
cohorts. A winner needs >.03 bits per complete word and a
positive 95% paired lower endpoint over both rivals in both
views and cohorts, using 2,000 group draws. These contrasts
are driven by the duration factor because the scaffold law
is common. Absolute whole-word scores are retained.

Generate 39 complete cohorts per law, witness and sign.
Within a replicate share scaffold draws across duration laws.
Supply the observed class positions and roles, excluding the
actual word spellings and lengths. Compare equal-group S2/S3,
mean complete width and off-fold novelty. Compare exact repeats
and changes only in run length between consecutive eligible
positions within each line, even if another word intervenes.
Keep actual adjacent positions as a separate descriptive panel.
Require 30 eligible links in ten groups in both views for the
paired adequacy decision. Require each native value inside the
finite draw range and within .05/.02/.5/.05/.02/.02 of the
generated median in the listed order, independently per model.
No likelihood winner is rescued by an absolute diagnostic.
Report i primary and e separately.

Qualify normalized positive probability, independently summed
BURST masses, opposed known-answer duration laws, common draws,
group exclusion and complete full-size invented runs. Expected
under two minutes per phase. Hard 180 s, 512 MiB, 16 MiB final
and 4 MiB progress per phase. No prior result payload, raw,
An observed run class and positions remain supplied. The test
does not identify physical pieces, writing order, language or
meaning.
