_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1588 · Minimum independent forms under a one-edit copying rule

## Exact sources and roles

Use only the E008 converted TRAIN JSON Lines archive once per phase and each
phase's E1569 audited numeric TRAIN identity archive. All three exact digest
history checks returned UNKNOWN. E008, E1569 and E1571 reconcile the original
source, prior use and closed scopes. Validate source, original checksum,
roles, folds, physical groups, strict locus identities, canonical units and
contiguous spans. Keep every original strict row. Match each retained tail
against both canonical and literal identities in the corresponding E1569
receipt. The original first word participates as an eligible donor in this
study and its span is verified against E008. Never use it for the two-reading
corroboration condition. The nonstrict policy records supply only their
TRAIN roles and counts. No protected text, raw transcription, image, outside

## Rule and certificate

For each recording, nodes are distinct original literal words. Allow copying
an already available node or changing exactly one unit by substitution,
insertion or deletion. A unit may be an EVA codepoint or an E008 canonical
grouped code in that recording. Also allow different literal strings with
identical canonical sequences. A repeated literal spelling has the same
recorded unit sequence within a witness. Preserve two separate edge sets
per witness and all original word, group, and position records by checksum.

The primary graph explicitly pools donor availability as an upper allowance.
The same literal string is a single node, with membership from either witness.
Any legal edge from either of the two conventions and recordings is allowed.
Mixing edges along a path favors the copying rule. All recorded words in all
other eligible TRAIN groups are supplied for free before a query group.
Any order of the target group's admitted words is allowed. An independent
start must be an emitted form. All further donor steps must use either the
supplied stock or a previously emitted admitted form. No unseen intermediate,
multi-edit step, concatenation, split, word-boundary change or unseen stock is
included in this family. These are constraints on a specified rule, not a
faithful reconstruction or test of all published copying mechanisms.

Under these conditions, each component with no other-group member needs one
independently introduced form. Conversely any such component can start from
one of its own vertices and follow a spanning tree. Components with an
outside-group vertex can follow a spanning tree from the supplied stock.
This gives the exact minimum for the admitted donor graph. It does not infer
a particular order or the actual number of introductions in the manuscript.

To count toward the primary lower bound, a group-exclusive component must
contain at least one word at the same retained ordinal in both EVA readings
at a common locus with identical complete retained tails. This evidence uses
strict equal tails, not a forced alignment of differing tails. Full unpaired
lines and discordant forms can still supply nodes and connecting edges.
Report the exact minimum over all components and the corroborated lower bound
for every group. Return `ONE_SEED_BUDGET_OBSTRUCTED` if at least eight physical
groups have two or more corroborated group-exclusive components. Otherwise
return `NO_COHORT_SEED_CERTIFICATE`. This breadth rule avoids promoting a
single unusual group. It does not establish independence or estimate a
historical prevalence. No word, group, representation or count threshold
selected after inspection.

Production uses deletion signatures and disjoint sets. The auditor independently
compares unit strings in compatible length bins and traverses the resulting
graph. All edges, membership and counts must agree exactly. Test native gzip
single-document and JSON Lines intake with invented data, check retained first
words and both decision outcomes, and save the whole audit candidate before
comparison. One graph case with an unseen bridge demonstrates the limit of
the conclusion. Expected under two minutes each. Hard caps 240 seconds,
512 MiB, 16 MiB encoded result and 4 MiB progress. Journal each input before
opening and checkpoint each complete witness graph and the pooled graph.
On failure preserve the original receipts and partials, retire unused passes
and run no native retry. A verification-only serialization correction may
use only retained complete outputs and cannot change data or inference.
