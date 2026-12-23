_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1699 — Can all visibly uncertain letters explain the typed run-duration anomaly?

## Bounded decision

1. Select an exact duration bound under recorded disagreement.
   E1621 finds that literal i runs stop too often after two signs
   for arbitrary mixtures of stationary extension. E1637 allows
   hidden extensions at every run and needs substantial allowance.
   E1640 finds no recorded cuts inside its paired i/e runs. E1603
   and E1698 document secure matches and visible disagreement.
   Give every visibly uncertain codepoint freedom to become any
   character, with unrestricted new separators and no fixed
   segmentation. If the run discrepancy survives, the stated
   amount of visible uncertainty cannot explain it. A nonpass
   leaves this broad possibility open without an actual reading.
2. Park more disagreement-dependence strengths after E1698.
3. Park new physical/source and protected access.

## Exact frame and two uncertainty budgets

Use pinned E008 derived TRAIN once per phase. SHA history UNKNOWN,
reconciled against E008, E1588, E1603, E1621, E1637, E1640 and
E1698. Reproduce the same 679 common lines and 4,855 universal
word matches, including 4,665 exact spelling matches. Omit actual
first words. Preserve separate strict witnesses, literal order,
source identity, all disagreement and unmapped dispositions.
No earlier result payload, raw, image, external input, protected

For each sign i/e separately, anchor only runs in exactly
agreeing matched words with a different sign on both sides
inside the same word. Runs touching either word edge are
uncertain. Their codepoints join the budget. Thus uncertain
boundary merges cannot change the anchored runs.

Allow all characters in discordant matched words and in words
unmapped on either side to be replaced, omitted or freely
segmented. MAX gives each discordant match the larger recorded
length, adds all unmapped characters in both witnesses and
counts agreeing edge-run characters once. SUM gives both full
discordant lengths and counts agreeing edge-run characters twice.
The two budgets are literal-size allowances. Shared anchor
errors or unrecorded extra material are outside them.

## Certified moment bound

For each physical group let n, a and b count anchored runs
of lengths at least one, two and three. An added collection
with u, v and w at those thresholds consumes at least
u+v+w uncertain codepoints with 0<=w<=v<=u. Allow every such
integer collection within budget B, with free separators and
unconstrained allocation inside a group. Its moment point is
((a+v)/(n+u),(b+w)/(n+u)).

Let X and Y be equal-group averages of the two moments. Any
stationary continuation mixture requires Y>=X squared. For
t in [0,1], a lower bound on X squared minus Y is the average
per-group minimum of 2*t*x-y, minus t squared. For fixed u and
t, the minimum is attained by v=w=0 or
v=w=min(u,floor((B-u)/2)). Build exact rational lower envelopes
and maximize the bound on their combined breakpoints and
quadratic stationary points. Verify each group's minimizing
certificate independently. This is the optimum over the
convex relaxation and a conservative lower bound for actual
integer placements. No zero bound proves feasibility.

## Frozen decision

Keep the same anchored groups in both budgets. Omit groups
without an anchored run for that sign and retain their exact
dispositions. Require 200 anchored runs and 20 groups for i,
and the same support for the separate e comparison.

Use 2,000 group resamples of the fixed maximizing dual
contributions at 1699000 + twice sign index plus budget index.
A robust obstruction for a sign needs the exact lower point
above .03 and a positive lower resampling endpoint in both
budgets. Report both decisions and all raw budget counts.
These ranges describe variation across groups at a fixed dual,
with no independent measurement or population claim.

Qualify exact run extraction, budget accounting, reduced
moments against brute-force alternatives, independent rational
envelopes, layout loader and full-size invented input and audit.
Expected under one minute per phase, hard 180 s, 512 MiB,
16 MiB final and 4 MiB progress. Preserve failures and retire
unused passes. No native retry. Conditional typed results
give no physical glyph, historical role, language or meaning.
