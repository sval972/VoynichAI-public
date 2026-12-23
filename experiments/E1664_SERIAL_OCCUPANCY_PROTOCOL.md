_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1664 — Does i/e presence cluster across words at fixed line inventory?

## Bounded candidate decision and portfolio review

1. Select a whole-line serial prediction. E1662's occupancy
   alternatives miss complete geometry and E1663 leaves
   within-word gap allocation unresolved. Shift to joint order.
   E1528 changes profile sharing across intact lines, E1572
   predicts full word order under lexical and endpoint factors,
   and E1641 reassigns repeated-sign counts of a particular
   visible remainder across a page. These do not compare exact
   presence sequences while conditioning on the complete line
   length vector and count of present states for each body length.
   Persistence favors adjacent equal states. Alternation favors
   changes. A line palette with exchangeable allocation is uniform.
2. Park an additional scalar inside-word alignment statistic
   after E1663. It would leave the broader generative gap.
3. Park physical corroboration under the existing empty ordinary
   unprimed TRAIN eligibility screen.

## Exact scope

One phase-matched E1653 derived TRAIN archive per phase.
Bounded checksum queries return UNKNOWN. E1653's protocol,
report and closure establish both exact versions and their
TRAIN identity. E1656 and E1659–E1663 are separately closed
passes. Use binary i/e presence, length, original order and
identities only. No E008, protected, raw, images, outside

## Full conditional order models

Use the E1653 original tail, with the actual manuscript first
word excluded. Score whether each recorded word contains any i/e.
Supply the ordered lengths, each line's first and last presence
states, and the number present among body positions of each
exact length. Preserve all lines, including singletons. The
assignments are all binary sequences consistent with those facts.
Let A be the number of adjacent equal pairs in the tail. Give
each complete sequence probability proportional to w^A. Compute
the exact integer multiplicity of every A. Use these grids:

- UNIFORM has w=1.
- PERSISTENCE chooses w from 5/4, 3/2, 2.
- ALTERNATION chooses w from 4/5, 2/3, 1/2.

Within each view and held-out fold choose one grid weight per
rival maximizing the sum of complete assignment log likelihoods
in all other folds. Break ties within 1e-10 by earlier grid
position. No label state, transition or line order used at fitting
time from the held-out fold. The normalizer uses only the supplied
query inventory and endpoints. The models preserve length and
line-specific prevalence, including any page effects on them.

## Support, score and resources

An informative line admits more than one possible A. Require
50 such lines across 15 physical groups in both views. Preserve
support and exact histograms on refusal. Otherwise score all
original tail junctions, including immobile and forced ones.
Average bits per junction within physical group, then equally
across groups. Use 2,000 paired group draws at 1664000 plus
view index. A winner must beat both rivals by more than .01
bits per original junction with positive lower endpoints in
both views. Report observed and expected equal-neighbor rates
per 1,000 junctions. Rate adequacy requires a gap at most five
in both views, separately from the proper score. Both tests
concern recorded presence and adjacency, without manuscript
direction, physical sign or meaning inference.

Use exact prefix and reverse integer state recurrences,
independently verified on exhaustive owned lines. Cap visited
states at 250,000 per line and 2,000,000 per view. Qualify
the gates, weight recovery, strict grouping and full-size
17,676-word gzip and finalization. Expected under 30 seconds
per phase. Hard caps 180 s, 512 MiB, 16 MiB final and 4 MiB
progress. No retry, altered grids or scope expansion.
