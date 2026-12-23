# E2157. Single rule replacements at exact length-changing geometry

## Question and scope

Can one terminal production expansion explain
related words that differ in length, even after
the complete grammar, all literal insertion
positions and the observed new width are supplied?
This is a different prediction from E2156's
fixed-width single-sign replacement.

Use one producer/auditor pass each on strict
E008 `results/E008/v1/converted_loci.jsonl.gz`,
SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`,
and authored E1494 `results/E1494/normal_structure.json`,
SHA256 `f54528ac8a049cd1ae74e3a1a45ffbd01a2e74e8bcd14ca702c9b7b00b3b342d`.
Reconcile the literal histories for
E008
and E1494
with E1494–E1496, E1502/E1503, E1781/E1790, E2156.
Use the externally manuscript-informed normal
structure, with original source page, weights,
exceptions and exemplar exposures excluded.
Keep the two separate views, original five physical
group folds and all 5,000/12,676 noninitial slots.
Prior exact phases, raw, protected, image and
outside material and old numeric result bodies
stay outside this input boundary.

## Actual pairs and alternative choices

Use original noninitial words from distinct lines
on the same literal page and in the same recorded
role. Record each shorter–longer pair once per
page and role at its first ordinary cross-line
occurrence. Keep whether the shorter word occurs
earlier, with no inference about writing chronology.
Both words must have identical initial-q and
final-y flags. The longer word must reduce to
the shorter by deleting one contiguous block of
one, two or three codepoints. Keep the entire
set of positions at which this reduction works,
including all overlapping alignments. Both
actual words must parse uniquely.

At the first allowed insertion position, enumerate
the longer grammar-accepted candidates with exactly
the observed extra codepoint count. Require identical
full legal alignment sets, same marker flags and
the longer actual word's fitting-stock status.
The actual outcome belongs to the set. Uniquely
resolved candidates alone enter the reference.
Keep outside, ambiguous, single-class and cap
dispositions. No reduced geometry after a failure.
Cap at 4,096 grammar-accepted candidates before
alignment and stock filters. Compile the exact
finite NormalWord acceptor once per phase and
verify its membership against the two span parsers.

A candidate has the one-production relation when
one same-nonterminal choice at one recorded span
can be replaced by another terminal-only right-hand
side of the correct new width. Any explicitly empty
right-hand side in the declared source rules may
be the shorter choice. The direct substitution
must yield exactly the candidate. Every other
choice in the complete shorter derivation stays
intact, with positions shifting by the length
difference as appropriate. The longer parse
must be unique. Auditor checks by reconstructing
the reverse operation from the longer parse.
Do not equate the rule token with a physical glyph.

## References and decisions

WIDTH_CHANGE includes all distinct slots with
one to three added codepoints. SINGLE_CODEPOINT
and MULTIPLE_CODEPOINTS retain the same tests on
one and two-or-three codepoints respectively.
A trial informs the comparison only if the
candidate set contains both single-production
and other accepted choices. Use equal probabilities
and E2086's separately fitted literal order-two
word odds, renormalized over the exact same
candidate set. No target width or grammar-free
spelling prediction is claimed from this matched
conditional geometry.

WIDTH_CHANGE and SINGLE_CODEPOINT each require
150 informative pairs in 20 groups per view.
MULTIPLE_CODEPOINTS requires 100 in 20. Use
equal-group rates, .03 point and every-deletion
guards, and 2,000 paired resamples. Seeds are
2157000 plus 1,000 per view, 100 per panel and
0 uniform or 1 order-two. Both primary contrasts
positive in both views yields WIDTH_CHANGING_EXCESS.
All equivalent or negative yields
NO_REGISTERED_WIDTH_CHANGING_EXCESS. Keep
OPEN_OR_MIXED and UNASSESSABLE distinct. The
multi-codepoint companion cannot rescue the
primary. Scope interpretation to this grammar
and the observed conditional choices.

## Execution

Use planted exact epsilon and nonempty expansion
cases, competing accepted parses, repeated-insertion
alignment and native role boundaries. Qualify
independent earlier-pair enumeration, candidate
enumeration and production verification, both
full invented paths, result-only audit and 84
regressions before opening the frozen sources.
Local CPU, hard 240 seconds and 768 MiB per phase,
8 MiB encoded result and 1 MiB progress, with
each fit and group checkpointed. Preserve failures
and retire unstarted native phases after a failure.
Both passes on both sources close. No rerun or backfill.
