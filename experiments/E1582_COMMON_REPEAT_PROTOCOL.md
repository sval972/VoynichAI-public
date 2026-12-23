# E1582 — Certified co-localization of repeat targets and donors

The [decision packet](20261107_COMMON_REPEAT_DECISION.md) distinguishes shared
recorded repeat events from similar repeat totals on common manuscript lines.
The target is a conservative certificate over all minimum edit alignments.
No shared physical glyph, single true reading or historical word is assumed.

## Fixed sources, population and event

One new pass per phase on each strict E1165 TRAIN frame and the same previously
audited E1551 producer enclosure. Preserve the original E1551 producer and
auditor results, all roles, closed passes and their verification status. The
E1551 producer archive is a fixed quantitative reference in both new phases.
No refit, rerun, raw or protected manuscript, image, source retrieval, or old
verifier execution. Check exact SHA and the recorded producer closure.

Keep all 2,257 original line identities in the join ledger, including the 3 ZL
and 896 IT unmatched dispositions. Check exactly 679 common loci and 43 physical
groups. Match by recorded page and locus and require group/fold agreement.
Do not require either text or word count to agree. Remove manuscript word one
from both views. At each common locus align the two concatenated EVA tails by
unit substitution, insertion and deletion costs of one and exact-match cost
zero. Do not put spaces in the alignment cost. Space information constrains
the event below. No normalization, edited witness, affinity learning or
selection of a favorable alignment. All optimal paths are alternatives.

A token corresponds only if every character follows consecutive exact
diagonal steps between the beginnings and ends of two whole tokens with
identical literal spelling. For a target repeat in either view, a path shares
the event if that target and at least one earlier occurrence of its spelling
both correspond to whole tokens in the other view. One shared event per target,
regardless of how many donors. Ordinary repeats use the E1551 definition and
both original later-target denominators. The source index and tail hash for
every scored row, event index and ordinary repeat count must match both E1551
refitted worlds for that view.

Count the exact optimal paths with a shared event for each ordinary repeat
target. The target is guaranteed if its count equals the path total, and
possible if its count is positive. Identity of the partner can vary while the
event remains guaranteed. Retain separate lower and upper counts per view.
Summing targetwise extrema gives safe count bounds even if they cannot be
attained simultaneously. No probability measure over actual glyph readings.

## Comparison with the frozen repetition envelope

Primary per-group lower gap in each original E1551 fit/observation cell is
`1000*(guaranteed_repeat_events - frozen_six_upper)/original_opportunities`.
The six-law bound on ordinary repeats also bounds their shared subset. Use
the same per-group stored outward enclosures, with exact rational arithmetic
before a downward-directed float conversion. No clipping of negatives or
discard of poorly aligned rows. Report ordinary, guaranteed and possible
events and equal-group rates, plus all four paired lower-gap summaries.
Use 2,000 common fixed-score group draws at seed 1582000. All four lower central
95% endpoints greater than two per 1,000 original targets give
COMMON_POSITION_REPEAT_OBSTRUCTION. All four point gaps greater than two with
some lower endpoints at most two give COMMON_POSITION_COHORT_OBSTRUCTION.
Otherwise COMMON_POSITION_OBSTRUCTION_UNRESOLVED. The latter leaves the original
E1551 result intact. Bootstrap ranges omit refitting, common transcription
errors and edit cost uncertainty. Counts condition on recorded transcriptions.

## Qualification, bounded execution and audit

Owned exhaustive enumeration agrees on 1,091 line pairs and 2,099 optimal
paths, including repeated-character insertion ties and moved word boundaries.
The hand-fixture partner-count correction is preserved. The exact native
gzip digest/JSON adapter passes on both invented frame archives and a reference
archive, refuses a wrong digest and refuses JSON Lines presented as a single
document. Full role check, join corruption refusal, original event reproduction
and both saved-candidate finalizers pass. A 679-pair owned graph volume of
1,225,516 cells took about four seconds per path and produced identical hashes.

Producer subtracts exact whole-token paths from an avoiding prefix count.
Auditor independently tracks active token-match paths with a small automaton.
They share the optimal edit graph construction, checked separately against
E429-style owned costs and path totals. Exact path counts, identities and
bound fractions must agree. The complete audit candidate is written before
comparison. Cap one alignment at 250,000 grid cells and the total at 15 million
before effect computation. Expected local CPU one to three minutes per phase
including archived data admission. Hard 300 s, 512 MiB peak, 32 MiB decoded
input per file, 16 MiB result and 4 MiB progress per phase. Same commit and
exclusive journals. Preserve failures with no native retry. A verification-only
serialization correction can inspect complete saved outputs with no access
or tolerance change. Close all six exact passes after the result.
