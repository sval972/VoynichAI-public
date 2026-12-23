# E2007 — Within-line versus additional page coherence of y

## Input and framing

Use the E008 strict TRAIN archive with literal SHA
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
One producer and one auditor pass, with no other input body.
History lookup UNKNOWN in the bounded index. Reconcile E008,
E1922, E2006 and their distinct completed scopes. Keep all prior
exact scopes closed. No old output body, raw source, images,
other split, other witness, outside or protected access.

Use E2006's 682/1,575 strict lines, 87/96 pages and 43/45
physical groups, their held folds, other-fold whole-row q,
alphabet, same y, sample count M=20 and shared concentration
K=20. All laws receive layout and line lengths. They pay the
same first pairs and all subsequent signs. No query cuts,
known words, counts of words or signs supplied uncharged.

## Four complete laws

PAGE_INDEPENDENT is E1922's page-level independently drawn
context rows. PAGE_COHERENT is E2006's matched-marginal
law sharing one rank among context rows in a page.
LINE_INDEPENDENT and LINE_COHERENT draw their corresponding
page processes anew for every individual line. Because each
page model marginalizes to its own line model, this changes
the grouping of random choices and keeps each model's full
single-line law. The coherent/independent comparison at each
scale retains exact one-context distributions.

For every page form these bit gains:
- P = log2(PAGE_COHERENT / PAGE_INDEPENDENT).
- L = sum over lines of log2(LINE_COHERENT / LINE_INDEPENDENT)
  for the individual complete line probabilities.
- D = P − L.

D compares the change in coherence gain by sharing between
lines. Equivalently it is the page-versus-line sharing gain
of the coherent law minus the same sharing gain of the
independent-context law. It is a difference of full-model
score differences. The two coherence treatments need not
give the same complete single-line distribution as each
other. A positive D suggests that the proposed association
contributes beyond the gain available on separate lines.
A negative D favors additional coherence within lines over
that extra cross-line contribution. Positional effects,
actual words and other sources of coherence are not
identified by this calculation.

## Support and decisions

Require at least E2006's same 40 pages in 20 physical groups
per witness with two repeated and mixed y contexts on at
least two lines each. Retain every eligible page and all
its lines, including one-line pages. Enforce known source
roster sizes. Pool bits across all signs in a physical
group, then equal group weights. Primary D uses E2006's
same practical .0025 bits/sign margin. Signed effects
require both means and all one-group deletions to clear
the specified practical margin with group intervals on
the same side of zero in both witnesses. Use 2,000 group
draws with seeds 2007000/2007100 plus fixed offsets for
diagnostics. If both whole intervals, means and deletions
are in ±.0025, report practical equivalence. Otherwise
OPEN. If inadequate coverage, classify UNASSESSABLE.
Report P and L separately. Explain how D differs from
an independent reproduction of the prior E2006 result.

## Checks and limits

Use context score factors and the original independent
sweep and collapsed partition operators. Preserve per-line
counts, exact locus/row hashes, separate gains and per-page
accounting. Check D=0 for one-line pages, direct versus
interaction score arithmetic, same-line marginals, and
invented conditions where no useful cross-line grouping is
available or broad state yields a clear extra gain. Run
both full synthetic phases and qualify a dense larger
invented stress case before freeze. Compare recalculated
page-level points to the E2006 verified summaries already
used in the written design, with no archive-body reread.

Use serial local CPU. Caps 600 seconds, 512 MiB and 4 MiB
uncompressed per phase, with checkpoints by group. One
pass each. Preserve original failures and partial products,
and retire unopened passes if necessary. Verify using only
new results and receipts. No hypothesis about language or
cost outside the repository.
