# E2183. Word retention across one changed edge marker

## Question and exact reading

The earlier recurrence work matched opening q and terminal y
flags at the two ends of an interruption. Here the ends have
the same typed width and exactly one flag differs. The middle
word has a different shape from both ends. Can the rest of the
earlier word carry over even when one edge flag changes?
A fixed shape-specific page vocabulary predicts an exact
reference. Retaining the earlier signs while changing the
specified edge can create a positive residual.

Use one independent producer pass and one independent auditor
pass on exact strict E008 derived TRAIN,
`results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
[Literal history and prior checks](20261118_E2183_CANDIDATE_DECISION.md).
Preserve original E1711 roles, page and physical group
identities, literal order and indexed noninitial positions in
each of two separate original recordings. Maintain the same
4,514 and 12,121 original denominator windows. No alternative
word-break projection, library source, raw, historic, image,
reused, heldout or external text. Earlier scopes remain closed.

## Geometric conditioning and forecast

At each consecutive same-role triple, define shape as typed
width and opening-q and terminal-y flags. A primary window
requires equal endpoint widths and exactly one flag different,
with the middle shape different from both. Retain every
original window as denominator and give ineligible windows
zero numerator. The changed marker fixes which original edge
may differ. Test whether all other signs agree between the
actual early and late words. These are typed substitutions,
with exact positions maintained.

PAGE draws the terminal word from all actual occurrences
of its observed target shape on the same literal page and
original role. The earlier and middle words have different
shapes, so their exact supplied spellings leave this target
inventory available. The expected score is the fraction of
target stock words matching the earlier spelling except for
the specified marker sign. Reserve original counts and
deterministic probabilities for tiny or uniform cells.

The FRESH companion uses E2160's complete Q conditional on
the observed target shape. Fit exactly the inherited three
strict TRAIN folds, holding the original group fold and with
the next fold reserved. Compute the exact finite set of valid
one-symbol alternatives for the given target shape. The producer
enumerates the permitted edge and the auditor independently
filters substitutions at every site. Sum their Q masses and
divide by the target shape mass. No use of the held inventory
or actual target beyond the supplied shape for this reference.
Retain the literal actual flag-change direction counts.

## Support and decision

ALL against PAGE is primary. WITHIN_LINE, OPENING_Q and
TERMINAL_Y, along with the FRESH reference, are companions.
For ALL require 1,000 original windows, 120 eligible transitions
in 20 physical groups, and at least 25 observations with
probability strictly between zero and one in 12 groups.
For WITHIN_LINE use 400, 60, 12, 18 and eight, and for each
specific marker use 600, 60, 12, 18 and eight. Marker
companions use all original windows as denominator. Group
inference uses .002 per original window, equal physical group
weights, 2,000 fixed resamples, and all deletions. Joint positive,
negative or equivalence requires both original views to
meet the same primary state. Preserve open and inadequate
support outcomes. No companion replaces the primary.

Expected under two minutes of local analysis, 240 seconds
cooperative and 768 MiB per phase, 8 MiB uncompressed each
and 32 MiB total. Qualify both complete invented cases of
q and y changes, independent occurrence and probability audits,
emitted support and inference verification and 84 regressions.
Checkpoint every physical group. Preserve failures and retire
unused exact passes. A finding bounds the specific model of
word forms across a marker change. No language or meaning is
assigned to either flag.

Verify emitted data and group inference with
`python -B -m results.E2183.preparation.verify_outputs`.
Use `--owned RUN_ID` for a saved source-free rehearsal.
