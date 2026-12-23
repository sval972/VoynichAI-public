# E1833 — Does a leading-q alternative preserve next-word context?

## Decision and source

1. Select a held complete-successor forecast. If adding
   or removing one initial q preserves part of a word's
   lexical function, then examples with the alternate
   form may help predict the next word. If q defines a
   different form-specific process, equally similar
   donor examples can do as well. This is a conditional
   language-relevant diagnostic. It cannot supply a gloss.
   E1109 predicts q itself, E1310 predicts a spelling
   related to an earlier donor at supplied width, and
   E1793 removes q to test edit-rate robustness. E1578
   predicts remote assignments with q/y variants and
   misses support. None compares the exact immediate
   successor of an initial-q alternative with a matched
   different base at equal donor budgets.
2. Park direction variants after E1832. Neither tested
   uniform edit-copy direction calibrates.
3. Park the empty historical catalogue and exact E1826
   variant selector. No independent edition is ready.

Use one exact E008 derived TRAIN pass per phase.
Known SHA history UNKNOWN within coverage, manually
reconciled with E008, E1109, E1310, E1578, E1697,
E1793 and E1829–32. Preserve separate strict readings,
word and unit boundaries, and exact held physical folds.
No raw, image, protected, outside access or native retry.

## Matched forecasts

Each query contains two consecutive noninitial words on
one strict line. Supply the predecessor, both its widths,
its role and the successor role. Predict the full visible
EVA successor if it is in the off-fold strict stock, or
an explicit unseen bucket otherwise. Do not supply the
successor's actual width, glyphs or membership. Ignore
empty bases and predecessors beginning with repeated q.

ALT uses other-fold predecessor occurrences with exactly
one leading q toggled and the same two roles. SHAM uses
the same donor q state, predecessor widths, trailing-y
flag and roles, with a different base exactly one literal
substitution from ALT. Match ALT and SHAM on the exact
donor physical group. In each shared group, retain the
lesser number of available examples, capped at four per
arm. If a donor group offers multiple width pairs, use
the largest balanced count and the smaller width pair
on ties. Select by frozen identity hashes that exclude
the successor text. Neither forecast receives same-group
examples for the held query. Every admitted query has
identical donor counts for the two arms. Keep all query
exclusions and both directions of the toggle.

Build an add-one off-fold successor distribution by role.
For the exact observed predecessor widths, q and y flags
and both roles, shrink off-fold cell counts to that
distribution with 25 prior observations. The resulting
BASE predicts known words and the unseen bucket. Each
donor law adds its matched
successor counts to 25 observations of the shared
baseline. All distributions have unit mass. Unknown
successors receive no direct donor weight. Hold identical
training sources and target category across rivals.

## Gates and execution

Require 20 physical groups, 150 matched queries, 20 in
each toggle direction and 50 queries with different ALT
and SHAM probabilities for the actual next word, in each
witness. Equal group weights. ALT must beat both SHAM
and BASE by .02 bits per query in full and every group
deletion, with both lower endpoints of 2,000 group draws
past zero. Apply the symmetric comparison for SHAM.
Also require calibration of the preferred law on the
event that the next word occurs in either donor pool.
The predicted minus actual equal-group rate must be
within ±.08 in full and every deletion. Use seeds
1833000–1833007 for the four contrasts per witness.
Require a common decision across both witnesses. Ties,
unseen successors and all admitted queries stay in.

Qualify two-source group matching, exact one-substitution
sham control, role and width refusal, independence from
target text, normalized known and unseen probabilities,
both possible winners and both full invented phases.
Local CPU, under one minute expected per phase, hard
180 seconds and 512 MiB, fold checkpoints and under
16 MiB uncompressed output. A preference concerns the
specified contextual prediction on adaptive TRAIN.
No physical sign, historical language or meaning follows.
