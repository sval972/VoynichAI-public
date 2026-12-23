_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1587 · Same-page recurrence of word pairs in the same order

## Comparison and evidence boundary

Use only the two phase-matched audited E1569 numeric TRAIN outputs, each
opened once in the corresponding phase. The SHA history lookups returned
UNKNOWN and prior uses are reconciled with E1569 and E1571. Verify original
source indices, loci, roles, physical groups, folds, canonical grouped
lengths and word identities against each input's identity certificates.
Use both readings separately, with the original 682 and 1,575 rows. No raw,
image, annotation acquisition, protected word body, network, nested file
read, old endpoint recomputation or closed-scope reopening. The derived
indices are identifiers. No source index, numeric locus sequence or date
defines a donor order between the lines.

An ordered two-word unit can recur between two lines with its direction
intact. A reference driven by vocabulary availability and line layout
need not favor one observed direction once those factors are supplied. Count
same-order and opposite-order matches of **different** words between any two
distinct lines on the same page. A pair of occurrences contributes once.
Use every original cross-line junction pair on that page as a denominator,
including opportunities where the words are equal or cannot match. Repeated
identical words cannot count toward either orientation. Every original line
stays in the ledger. Groups without a cross-line denominator have no rate.

Each null line retains every actual word and both retained endpoint words.
Interior positions may trade words only within equal `(literal length,
canonical grouped length, q/y edge flags)`. This fixes all line inventories,
all counts of cross-line single-word matches, and the full two-length and
coarse boundary scaffold. The actual first manuscript word is unused.
References draw independently within each line and eligible slot cell.
Compute exact rational expected counts of each ordered pair by sampling
without replacement when its slots share a cell. Between lines, multiply
the corresponding expectations. Keep exact same and reverse counts by page.
Full edge glyphs, other line-position rules and transcription differences
remain possible explanations. E1173's short-context composition reference
and E1264's off-fold attestation forecast retain their original conclusions.

## Gate, estimation and decision

Require at least 15 lines in eight physical groups in each reading with a
legal two-word interior swap that demonstrably changes the signed difference
against the other fixed lines of that page. The support check accepts either
sign, uses no fit, and is a sufficient certificate of variation for the
exhibited lines. Its absence does not prove global invariance. If the gate
fails, preserve all identities, opportunities and swap witnesses, and omit
effects and reference draws. Otherwise include all original cross-line
opportunities even when an individual line or page is immobile.

Primary statistic is equal-group mean of observed minus exact expected
same-minus-reverse events per 1,000 opportunities. Use 2,000 fixed group
bootstrap draws, seeds 1587000 and 1588000 by view. Draw 199 independent
matched cohorts per view at base seed plus 1 through 199. Verify every line
inventory, endpoints and scaffold in each draw. Save cohort hashes and exact
group contributions. An original matching a reference counts against it.
For `SAME_ORDER_PAIR_EXCESS` require an exact positive residual greater than
0.02 events per 1,000, a 95% lower endpoint above 1e-10, and the original
above all 199 references in both readings. `REVERSE_ORDER_PAIR_EXCESS` has the
mirrored rule. The margin corresponds to 20 matches per million opportunities
and is small compared with E1173's total same-order rate under a different
reference. Otherwise return `UNRESOLVED_PHRASE_ORIENTATION`. No selected
denominator, direction, group, reading, cut, rule or alternative margin.

Positive excess supports an ordering constraint for matched phrases. A
reverse excess challenges a simple same-order recurrence explanation for
this observable. Neither outcome certifies literal copying, chronology,
syntax, a complete word generator, independent evidence, or meaning. This
conditional test cannot decide whether individual words are meaningful.

## Qualification and limits

Exact labeled allocations verify both expectations, orientation and one-swap
certificates. Independent algorithms use multiplicity products versus explicit
occurrence pairs, cumulative versus direct line pairs, and independent
shuffle implementations. Actual gzip intake, fold and role guards,
deliberately conflicting derived index order, both decision directions,
full-size costing, and a retained complete auditor candidate are checked on
Hard caps per phase 240 seconds, 512 MiB working set, 16 MiB encoded result
and 4 MiB progress. Record support and each complete cohort as checkpoints.
On failure preserve original receipts and partials, retire unused passes,
and perform no native retry. One retained-output serialization correction is
admissible without any new source pass or changed scientific rule.
