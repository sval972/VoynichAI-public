# E2064 — Flanking sign choices around the same complete middle word

## Frozen observations

Use the exact E008 strict TRAIN archive listed in the registration.
Keep separate ZL and IT witnesses, typed and canonical units, and
original literal pages. In each eligible line form the original
windows of three contiguous words. Each window has an interior
middle. Record both outer original word roles, the three typed
and canonical widths, and the middle's original quarter-line bin
as floor(4i/n), with original zero-based offset i and line size n.
The exact complete middle spelling is supplied. The preceding
word contributes only its final unit to the bridge and its full
width to all rivals. The next word supplies its original width
and role but only its first unit participates in the target.

Form all unordered window pairs from different original lines on
the same literal page with the same exact middle spelling, both
original outer roles, following word joint widths and quarter-line
bin. Previous word widths are allowed to differ and every rival
conditions on each of them. Distinct following first signs are
required in both representations. Use identical query pairs for
both maps. The two legal alternatives are the observed assignment
of the two first signs or their exchange. This holds both target
first-sign counts fixed and scores a mark assignment, with no
claim that both alternatives form allowable full spellings.
Pairs can share windows. Inference groups by physical group.

## Fully specified rivals

Fit outside the entire held physical development fold. Let s
include all above roles, widths and the quarter-line bin, m the
exact known middle word, l the last sign of the preceding word,
and r a candidate first sign of the following word. Use fixed
pseudocount 16 at each fit. Fit the pooled following sign law
by add-one smoothing over the observed alphabet plus unknown.
A missing sign maps to the single unknown category. Smooth the
state distribution H(r|s) toward that pooled law. Smooth each
following sign frequency B(r|s,m) toward H. Fit the conditional
right-sign law A(r|s,l) toward H with the same strength.

BASE uses B, including the specific center and all supplied
layout and width states. BRIDGE weights r by B(r|s,m) A(r|s,l)
divided by H(r|s). This adds a generic facing-sign factor over
the same exact-center base. FOCAL uses the normalized BRIDGE
law as the same-strength prior for observed right starts in
the exact state, exact middle, and preceding last-sign cell.
If no corresponding counts appear in fitting, it is BRIDGE.
All rivals normalize the two legal assignment products,
by cross-odds in the auditor. Simultaneous exchange of the
scored outcomes must complement each probability exactly.

## Decision, verification and closure

Compare BRIDGE versus BASE, FOCAL versus BASE and FOCAL versus
BRIDGE. Give physical groups equal weight after averaging over
their queries. Each comparison requires at least 80 queries in
15 groups and at least 40 differing forecasts in 12 groups.
The practical advantage margin is .01 bits per paired choice.
Use frozen paired group ranges and all group deletions. FOCAL
must be positive against both rivals in all four panels for
FOCAL_CONDITIONED_BRIDGE. BRIDGE must beat BASE in all four
for the simpler GENERAL_BRIDGE result. Otherwise the stronger
conclusion remains open or unassessable under its support.
Report all individual decisions and raw mean scores. Data are
adaptively reused TRAIN and witnesses correlate. A gain provides
no particular reading of the middle or flanking signs.

Independent fold subtraction, direct odds algebra, exact owned
contrast controls with neutral, generic and center-specific
scenarios, and full owned normal-path finalization precede
actual input. Encode nearest 10^30 probability grid. Retain
all original pair IDs under their shared exact forecast arrays,
plus count dispositions, journals and checkpoints. One producer and one auditor pass. Each has
240 seconds, 768 MiB and four MiB encoded output maximum.
Progress cap one MiB. Stop and retain partials upon any failure
or cap. No retry or substitute reading. No manuscript image,
raw source, external access, or protected data.
