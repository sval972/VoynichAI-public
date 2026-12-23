# E1898 - Detecting a removed space when one true word is unseen

## Decision

E1897 recovers the known position of a removed space even with
one true word absent from fitting. It supplies the existence
of a cut, so it cannot show that a candidate needs a cut.
E1898 asks whether two independently spelled pieces also
distinguish a deliberately joined string from an intact word.
E1860 and E1896 scored that task with both true pieces familiar.
Here the full-piece model can put mass on false cuts, and its
two-word branch has zero mass at the true cut.

## Scope and matched challenge

One new producer and one auditor pass for each of two derived E013
inputs, SHA256
3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d
and 654a1961b45e8bf9e6caf771cde5350b5d2da0642bb71712d09841ffa382057f.
The exact bounded history returns UNKNOWN. Reconcile with E013,
E1602, E1860, E1896 and E1897. Earlier extractions stay closed.
No manuscript or protected data, raw edition, image or external
access. No historical retry. Preserve both scholarly forms with
page groups and folds separate from the model fit.

Concatenate adjacent words in E013 accepted held runs when
exactly one true piece is not in the fit inventory. Match each
positive to an intact held word within the same page, the same
literal width and the same number of eligible cuts into two
familiar words. Require the complete string absent from the fit,
all signs representable, at least two supported cut widths and,
for a positive, support at the true widths. Conflicting strings
across arms are excluded per form and held fold. Resolve duplicates
within matching strata and take the SHA-ranked matches using
E1860's ordering. Hold the string, not its matched label, as the
input. Keep the actual challenged identities as fold digests.

## Forecasts

Each model uses the same cut prior, proportional to the product
of fitting width counts. FUSE uses two independent fitted complete
words as segments. SPELL uses two independently spelled segments
at the given widths. MIX gives those branch laws equal weight.
Each detector blends its two-segment law equally with the same
intact-word law. The fitted spelling probabilities are E1897's.
For assignment, sum each fusion branch over all supported cuts
and divide the resulting combined likelihood by intact likelihood.
Use the difference of candidate log ratios as the assignment
log odds. Blind predicts equal odds. No weight fitting.

For a correct assignment, the cut component is normalized within
the relevant two-segment branch. Report the joint probability of
the actual altered string and cut where supported. FUSE has zero
true joint mass by design. Separately report acceptance at .8
or greater on both assignment and a unique cut. A confident
choice of the intact decoy counts as an incorrect accepted result.

## Frozen decision and resources

Require 25 page events and 200 matched pairs in both historical
forms. Give pages equal weight. Use all one-page deletions and
2,000 paired group draws with seeds 1898000 and 1898100 plus
contrast offsets. A productive model detects if its assignment
gain exceeds .025 bits over both blind and FUSE at the point
and every deletion with a positive range, and its accuracy exceeds
.55 in both forms. It also localizes if at least 100 high-confidence
accepted cases have at least 90% correct assignments and cuts, in
each form. Compare SPELL and MIX on the same matched cases.
These checks concern the known intervention in one edited text.

Qualify exact matching, FUSE's zero true cut mass, normalized
assignment and inverse probabilities, rejection of ties,
incorrect confident choices, and full-size invented conditions.
Expect under 150 seconds per phase. Hard 300 seconds, 512 MiB
and 16 MiB. Checkpoint per fold and preserve original failures.
