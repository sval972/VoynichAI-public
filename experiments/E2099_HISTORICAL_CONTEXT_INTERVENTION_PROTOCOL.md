# E2099 — The same-width historical intervention and direct longer context

## Source and selection

One exact E013 derived aligned producer pass and one
auditor pass. Source identity and license stay as in
E2083. Preserve the original Unicode scalars, combining
signs, annotated spans, offsets, page and line event IDs
and original accepted/excluded dispositions. Keep only
archived line events with at least four original accepted
words and no excluded record. Use E1716 roles on the
eligible noninitial positions. Preserve unassigned events.
A documented marked replacement is applied only when
word codepoint width stays the same. Every other word
retains the exact written form in both trajectories.
Score every eligible site and use treated sites as the
primary cohort. Untreated pairs must have exact zero
change. The source is one edition with selected line
coverage. Page-event weights represent that scope.

## Prediction and matched score

Assign the eligible page events to five fixed folds by
sorting SHA256 of encoded event identity then distributing
cyclically. For every fold, fit outside its held page
events. Within each role, the fitting count pool contains
one written and one intervention spelling per slot.
Fit one common length-generating pair of literal codepoint
laws. Both share the first-sign model and STOP support.
Short history conditions on the previous codepoint.
Long history conditions on the previous two, including
the start sentinel, while backing off to short history.
Use the same 20 pooled pseudo-observations per context
row as the recent literal predictors. The short-history
background is the fitting target histogram plus exactly
one uniform pseudo-observation spread across all Unicode
scalar values and STOP. START is a separate sentinel.
The common initial distribution is the short START row
renormalized to exclude STOP. Other rows include STOP.
Finite support and strictly positive STOP make both
complete laws normalized without an observed alphabet
recovery or unseen-token substitution.

For each word w, g(w) is log2 P_long(w) minus log2
P_short(w). Freeze the primary effect on a treated pair as
g(updated) minus g(written). The two words share width n
and role. Changing either law to any common positive
width probability adds the same width-dependent constant
to both g terms. That constant cancels, so this effect
is exactly the change in extra context under a common
width law. No length distribution is estimated on held
pages. The unchanged first-sign law cancels within g.
Split g changes into next-sign continuations and STOP
as frozen companions. On each page, preserve the before
and after gain, total difference, treated count, unchanged
count, checked transition and split provenance. No
line-neighbor history or manuscript language prior supplied.

## Endpoints and decisions

Require at least 200 treated words in 25 original page
events. Equal-weight page-event means and paired 2,000
resamples with all deletions use a .02 bit per treated
word margin and 10^−9 precision guard. Seeds 2099000
for the total, 2099001 for continuations and 2099002 for
STOP. Positive and negative require the point and each
deletion past the margin with the signed range excluding
zero. Equivalence requires the full range and deletions
inside the margin. Keep all open and unsupported cases.
Use only the total for the main decision. Companion
movements can identify whether stop or within-word
continuation contributes. Report both rare support
dispositions and modifications excluded by the width rule.
The direction characterizes this documented intervention.
Its scope is the recorded convention in this edition.
Voynich readings and other abbreviations remain open.

## Verification and limits

Use an exactly symmetric whole-alphabet recoding null,
strong positive and negative invented contextual effects,
an unseen Unicode sign and arbitrary width scaling with
rational cancellation. Require both full invented phases
through the real parser, preserving closed-line gaps and
untouched width-changing variants. Independently count
transitions, construct off-fold stock, verify role and
row IDs and rebuild all intervals from only the new
outputs. More than 60,000 controlled archive declarations
exercise the source schema. Local cap 220 s and 768 MiB
per phase, 1 MiB progress and 4 MiB decoded result. Retain
original failures and retire unopened passes. No native
retry, older result body, raw source, image, protected,
external or Voynich text access.
