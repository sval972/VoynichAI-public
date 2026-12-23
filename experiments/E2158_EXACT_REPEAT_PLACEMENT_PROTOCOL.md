# E2158. Adjacent and separated repeats at an exact three-word multiset

## Question and predictions

E2154's fixed profile family misses many exact
repeats. Can the broader idea of exchangeable
word preferences explain their placement if the
whole set of three recorded spellings is supplied?
For a bag containing two copies of A and one B,
AAB, ABA and BAA have equal probabilities under
an exchangeable law. The chance of adjacency is
two thirds, regardless of the distribution of A
and B or which corpus words are common.

A stationary scalar retain-or-redraw model has a
common role-specific distribution Q and can retain
the earlier exact word instead of redrawing. For
gap i its transition probability is `(1-r_i) Q(v)
+ r_i 1(u=v)`. On a local tape with the same Q
for all three positions, AAB divided by ABA has
probability ratio `1 + r_1 / ((1-r_1) Q(A))`.
BAA divided by ABA has the same form with r_2.
Thus any nonnegative retention at the measured gaps
gives adjacency probability at least two thirds,
with strict excess when retention is positive
and more than one placement remains possible.
When the strengths are identical, the two
adjacent directions have equal probabilities.
Allow any exchangeable mixture of fixed
word preferences under the first explanation.
No numerical choice of Q or r enters the test.

## Sources and exact windows

One producer and one auditor pass on strict E008
`results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Use exact E2093 strict derived admissions, original
recorded order and literal page and role tapes,
with 5,000/12,676 noninitial slots in separate
witnesses. Do not replace missing positions or
infer writing chronology. Keep 4,514/12,121
original exact three-position windows and the full
census of all different, all identical and exact
2+1 word bags. The compared positions are consecutive
within a page's same-role tape.

Literal history
and authored E1348, E2093, E2094, E2096, E2154
and E2157 records reconcile prior scope. Previous
passes stay closed. No old numeric result payload,
raw, image, protected or outside material.

## Dispositions and tests

Main EXACT_BAG includes every exact 2+1 bag
of recorded spellings. Keep AAB, ABA and BAA
separately, as FIRST_PAIR, SEPARATED and LAST_PAIR.
SAME_SHAPE additionally retains the same literal
width, q-prefix and y-suffix flags for the
repeating and singleton types. SAME_LINE has all
three from one retained source line. THREE_LINES
has three different retained source lines. These
companions check sensitivities to known geometry,
with all other filters fixed. They do not rescue
a primary outcome. Preserve exact class counts by
role, page and physical group.

EXACT_BAG requires 120 comparable bags in 20
physical groups per witness. Companions require
60 in 12. The primary response is the adjacent
share minus two thirds, weighted equally across
groups with comparable bags. The directional
response is first-pair share minus last-pair
share over the same denominator. Report it as a
diagnostic against identical retention strengths.
Keep all original-window and incomparable counts.

Use the common .05 point and all-deletion
practical threshold, 2,000 fixed group resamples
and seeds 2158000 plus 1,000 per view, 100 per
panel and 0 adjacency or 1 direction. Positive
primary in both views gives ADJACENT_EXCESS,
negative both SEPARATED_EXCESS, equivalent both
EQUIVALENT_PLACEMENT, and gate failure or mixed
evidence as separate outcomes. Check exact source
rosters and E2093's prior prefix/suffix/all-equal
census. No fit or rate retuning.

An adjacent excess does not identify scalar copying.
Changing positions, line context or the availability
of recorded forms can also make the law
nonexchangeable. Same-shape and line companions
address part of this context and their support is
reported. This is a conditional recorded-placement
test on adaptive TRAIN, not a complete generative
law, a historical explanation or a translation.

## Execution

Qualify finite exact laws, rate endpoints, unknown
shape and original locus mixtures, both full invented
producer and auditor paths, independent output
verification and 84 regressions. Local CPU with
240-second and 768 MiB ceilings per phase and a
fixed 8 MiB encoded result and 1 MiB progress
limit. Expected seconds per phase. Checkpoint every
physical group, preserve source and original failures
and close both exact passes. No native rerun or backfill.

The first invented run completed its producer but the
receipt check referenced an undefined module alias.
Preserve those original files and requalify the
corrected receipt call before any native access.
