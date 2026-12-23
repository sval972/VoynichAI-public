# E1932 - Supplied word halves account for the tested exact repetition rates

## In plain language

We split every recorded word at its midpoint. On each
page we kept the two inventories of pieces, each word
length, its place in the line and the two signs meeting
at its midpoint. We kept one set of pieces in place and
shuffled the other among the compatible slots. We then
swapped which half stayed fixed. In both transcriptions,
those shuffled words were expected to repeat almost as
often as the actual words. The model that generated its
own signs in E1929 was much farther from the manuscript
rate. Now test what happens when a model has to predict
the inventories instead of receiving them.

## Exact evidence

| Panel and view | Observed | Expected with heads fixed | Expected with tails fixed |
|---|---:|---:|---:|
| Cross-line, ZL EVA | 7.476 | 7.323 | 7.378 |
| Cross-line, IT EVA | 7.555 | 7.582 | 7.569 |
| All same-page pairs, ZL EVA | 8.527 | 8.465 | 8.465 |
| All same-page pairs, IT EVA | 7.511 | 7.498 | 7.498 |
| Within-line, ZL EVA | 9.049 | 9.303 | 9.005 |
| Within-line, IT EVA | 8.551 | 8.168 | 8.184 |

Rates are matches per thousand opportunities, giving equal
weight to each physical group. Cross-line contrasts concern
different lines on the same literal page. For ZL the head-
and tail-fixed observed-minus-expected differences are
+.153 [−.076,.454] and +.098 [−.128,.401]. For IT they
are −.026 [−.140,.069] and −.013 [−.098,.070]. At the
all-page point the respective differences are +.062 for
ZL and +.014 for IT in either orientation. Every primary
point, deletion and paired interval is inside ±1 match
per thousand. Frozen outcome PAGE_HALF_RECURRENCE_EQUIVALENT.

The 682 ZL and 1,575 IT lines contain 1,151 and 4,471
slots in cells with both halves varying, across 225 and
709 cells. Groups with at least one mobile cell spanning
multiple lines number 30 and 42. All fixed and movable
cells enter the denominators. Cross-line observed
occurrences are 2,849 / 361,027 opportunities and
15,934 / 2,297,622, respectively. In addition, every
physical group's broader recorded cross-line rate matches
E1929, which includes different literal pages of a group.

## Scope and next step

The test supplies actual page-specific halves, role, widths,
cuts and midpoint signs. These conditions constrain the
available permutations sharply. The close fit concerns
aggregate recurrence, not the probability that any actual
word is independently assembled. It cannot establish
morphemes, chronological reuse or a language. The two
witnesses and the adaptively reused TRAIN groups constrain
confirmation. No certified intermediate breakthrough.

Next, withhold the observed half inventories and compare
a fitted prediction that shares half probabilities across
lines with line-specific draws. Include a component that
can share across word roles without changing their
expected individual probabilities. Check score and exact
recurrence, with the original line layout and fixed
width/role/join conditions still supplied.

## Verification and closure

Freeze 7ccd80dbea08a29001f53d975b81626c35ec6366.
Both invented phases recovered the planted association.
The first source-free import error and its original
code are preserved. Fixture bookkeeping and import
were corrected before registration. The audited producer
and auditor archive hashes are identical. Native phases
took 2.28 and 3.89 seconds, each under 98 MiB. Both exact
derived TRAIN passes are closed. No protected, raw, image,
outside or other-witness access or retry.
[Protocol](../experiments/E1932_PAGE_HALF_RECURRENCE_PROTOCOL.md) |
Closure.
