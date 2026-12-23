# E1832 — Does an edit-copy law predict which related spelling appears first?

## Decision and sources

1. Select a held directional prediction. E1831 finds
   a marked contrast in ZL and leaves IT open. A
   weaker spelling relation across marks could arise
   from local vocabulary without a directed transfer.
   Test an explicit forward edit-copy law against its
   reverse, a role-frequency law and blind odds.
   E1301 compares intermediate spellings before and
   after a donor, E1591 tests a q rule on eligible
   links, and E1777 predicts pairs without scoring
   their orientation. The present target gives both
   related words and predicts which line receives which.
2. Park another paragraph classification or margin.
   E1610 and E1831 preserve the joint uncertainty.
3. Park further source acquisition after the E1830
   catalogue outcome. No independent edition ready.

Use the exact E008 derived TRAIN archive and both E1108
derived edge ledgers once per phase. All three SHA
lookups return UNKNOWN within coverage. Reconciled with
E008, E1108, E1591, E1610, E1775, E1784 and E1831.
No raw, protected, image, outside access or native
retry. Preserve both readings and sign maps.

## Held conditional task

Reuse the verified ordinary consecutive edges of E1108
with both strict loci present, same literal page, group
and fold. Exclude the actual first words, keep retained
roles as in E1610, and preserve both exact word widths.
For each pair of cross-line slots with the same pair of
widths, hold out the words in those slots and offer their
two possible assignments. Score only distinct one-edit
pairs whose two forms both occur in the off-fold strict
stock at that width pair. EVA and STA1 relations are
computed separately. Exact and longer-edit pairs remain
in coverage counts. Editor order supplies the direction.

At each paired width build the edit graph over all
noninitial strict word types from the other folds.
Let d(w) be the number of eligible one-edit neighbors
of w in that width. Learn add-one word probabilities
in the earlier and later line slots at each retained
role and width, from ordinary links in those same
off-fold groups. An occurrence can serve at both ends
of different links. Query roles, widths and the two
candidate words remain supplied to every rival.

For the assignment with a in the earlier line and b in
the later line, FORWARD scores p_earlier(a)/d(a).
REVERSE scores p_later(b)/d(b). MARGINAL scores
p_earlier(a) times p_later(b). Normalize each law
over both assignments. BLIND gives equal odds. The
directed laws use the same finite neighbor graph and
vary only which line supplies the source. MARGINAL
allows different distributions at the two slots without
an edit mechanism. Their predictions can coincide, in
which case the pair remains in coverage and scores.

## Decision and qualification

Require 15 physical groups, 100 held one-edit pairs
and at least 25 with different FORWARD versus REVERSE
odds and 25 with different odds between MARGINAL and
at least one directed law, in each witness and unit.
Weight groups equally. For a law to win it must beat
both other laws and BLIND by .01 bits per eligible pair
in full and every group deletion, with positive lower
endpoints from 2,000 group draws. Seeds 1832000–1832035
by witness, map and ordered contrast. Also require
its top-choice confidence minus top-choice success
within ±.10 in full and every deletion. Ties have
half success. Require the same winner in all four
panels. Otherwise unresolved or unassessable. Report
the individual comparisons, support and calibration.

Qualify exact conditional probabilities, swap reversal,
normalization, missing stock and width exclusion, roles,
known competing directions and both full invented phases.
Local CPU, under one minute expected per phase, hard
180 seconds and 512 MiB, fold checkpoints and under
16 MiB uncompressed output. This predicts conditional
assignments. It cannot establish direction of writing,
generation adequacy, physical units, language or meaning.
