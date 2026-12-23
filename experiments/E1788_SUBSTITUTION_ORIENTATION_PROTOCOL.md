# E1788 — Can a one-sign substitution predict the order of two adjacent words?

## Bounded decision

1. Select substitution direction. E1787 leaves near-neighbor adjacency
   unresolved after fixing the line inventory. Direction has a distinct
   prediction because the unordered pair and the fact of adjacency are
   supplied. Independent slot choice and symmetric pair affinity imply the
   ratio of the two slot products. A direction-dependent substitution
   process can change those odds in a way that generalizes to other
   physical folds. E1509 and E1572 use whole-order or fine endpoint
   tables and park those variants. E1606 swaps signs inside a word.
   E1617 counts the minimum starts with a generous donor stock, without
   forecasting substitution direction. E1752's local mixture predicts
   whole words and edit incidence, a different target.
2. Park another complete-order variant of the E1572 factors and the
   E1786–87 inventory permutation lane. Both have bounded nonpasses.
3. A grammar-component edit test ranks lower for now because component
   ambiguity can preselect the very kinds of edit the reference permits.

## Exact source and information budget

Use one E008 derived TRAIN pass per phase. Exact SHA history is UNKNOWN
within index coverage and is reconciled with E008, E1588, E1617, E1784
and E1787. Keep each strict reading separate. Neither protected data,
raw sources, prior outcome containers, images nor external material
enter. The producer and auditor exhaust the scope without native retry.

Include only true adjacent original indices, both after the second
word and before the last word, in the same EVA internal-i class. Use
all strict forms including off-fold unfamiliar words. Represent each
occurrence separately in EVA and archived STA1 units. Equal length and
exactly one substitution in the selected units are required. Identical
forms, insertions/deletions, and multiple changes are excluded. Keep
the unordered forms, positions, masked spelling, class, length, and
sign pair fixed. Predict which sign appears first in transcription
order, using lexical sign ordering as an arbitrary binary encoding.

## Rivals, fit and decision

- COIN is a reversible baseline with equal slot preferences.
- POSITION fits independent sign choice at each slot. Back off by
  class, unit length and changed index, then full masked spelling,
  eighth of line, then clipped ordinal distances from both ends.
  Concentrations are fixed at 4, 8, 12 and 16, starting from uniform
  over the fitted alphabet plus one unseen category. The normalized
  orientation odds are the ratio of the two products of slot
  probabilities for the supplied signs. An arbitrary symmetric pair
  weight cancels in this conditional law.
- DIRECTION adds one signed log odds per unordered substitution sign
  pair across shapes, with fixed Gaussian penalty precision 4.
  Both slot tables and direction parameters exclude the scored
  physical fold. Training pair likelihood uses the fit-fold slot
  tables as fixed offsets. A pair absent from fitting gets zero
  adjustment.

Require at least 100 observed substitutions, 20 physical groups,
and 50 substitutions whose sign pair occurs at least five times
off fold, in each witness and unit definition. Earlier familiar-only
E1787 counts show at least 106/268 one-edit pairs in EVA before
requiring substitutions or body roles. This protocol also admits
unfamiliar forms, so actual substitution support is uncertain.
Support failure is unassessable, with no cohort change.

Use equal-group mean proper binary log2 score per observed pair,
2,000 paired group resamples, and all one-group deletions.
DIRECTION must beat both rivals by more than .01 bits, with
positive lower range and every deletion, in all four panels.
Retain POSITION against COIN and four orientation probability
bins as diagnostics. If POSITION leads or both fitted laws score
poorly, report the exact estimates and unresolved direction.
Passing supports direction beyond the specified independent
position law. A miss leaves weak, scaffold-specific or otherwise
different directional effects open. This test does not explain
pair incidence, the rest of a line, historical writing direction,
or meaning. Repeated overlapping pairs remain grouped by folio.

Qualify the exact substitution, swap normalizer, invented pure
direction and positional controls, fold exclusion, fit solvers and
full invented phase comparison. Expected under one minute per phase
and under 16 MiB of results. Hard limit 180 seconds and 512 MiB per
phase. Preserve phase progress and any original failure.
