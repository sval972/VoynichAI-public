# E1821 — Does line placement matter after fixing vocabulary and both widths?

## Bounded decision

E1820's chain fits some panels and misses others under
different word laws. A static page vocabulary can create
near relatives by its inventory alone. A placement
process can change how those relatives occur on distinct
lines even at the same vocabulary. Test this distinction
without a fitted word marginal. E1786 conditions on page
inventories for one-edit pairs. E1787 conditions on line
inventories for adjacency. The new outcome combines single
and double edits around a center on three distinct lines,
with both exact word widths held at every slot.

Use one exact E008 derived TRAIN pass per phase. The
history lookup returns UNKNOWN within coverage and is
reconciled with E008, E1588, E1784, E1786, E1787, E1797,
E1818 and E1820. Keep the exact aligned three-line known
cohort and separate word-unit definitions. Preserve all
prior closures. No raw, images, protected data, outside
source, earlier result payload or native retry.

## Exact fixed-inventory expectation

Within each page, original role and spelling class,
condition on the observed multiset of known words.
Allow each word to move only among slots with its
exact pair of lengths in EVA and STA1. Words are
uniformly assigned without replacement within each
width stratum, independently across strata. Under
a shared vocabulary for each stratum this follows by
conditioning on the observed inventory. It fixes
the full recorded width pattern and line geometry.

For a center of width a and leaves of widths b and c,
the center word is drawn in proportion to its inventory
count in a. Count its neighbor occurrences in b and c.
The leaf denominators remove the center's draw if it
uses the same width. For both leaves at the same width,
remove a second position and use the falling product
of distinct neighbor occurrences. The two leaf counts
and the joint event give exact probabilities for zero,
one and two edits. A center context is mobile when
at least two of those outcomes have positive probability.
Keep immobile contexts in the recorded comparison.

The primary score is one-edit pair rate minus twice
the double-edit rate. Compare its observed rate with
the exact joint-width expectation. Preserve single- and
double-edit contributions separately. Report the
width-free inventory expectation descriptively. It
does not replace the primary comparison.

## Decision and safeguards

Pool opportunities within physical groups and weight
groups equally. Require 20 groups with mobile contexts,
10,000 mobile contexts, 100 observed one-edit leaves
and 25 double-edit centers per panel. A common result
requires an absolute .002 gap in the same direction
in full and every deletion, with the 2,000-draw
group range of the same sign in both references and
both unit maps. Seeds 1821000 through 1821003.
Otherwise unresolved or unassessable. Group draws
describe between-group uncertainty. They are not an
exact conditional permutation probability.

Verify exact repeated-width and distinct-width cases by
enumeration, independent width geometry, literal and
grouped units, and both full invented phases. CPU hard
180 seconds and 512 MiB per phase, fold checkpoints
and under 16 MiB output. A residual can reflect other
position effects as well as active placement. No
historical writing order, language or meaning follows.
