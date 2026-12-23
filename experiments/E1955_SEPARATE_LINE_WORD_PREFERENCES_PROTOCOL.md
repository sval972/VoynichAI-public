# E1955 - Separate same-page lines versus other-group word preferences

## Decision

E1954 shows a repeat deficit among familiar words after
providing the correct familiarity class and comparing two
off-page memories. E1939 assessed same-page midpoint sign
counts. E1133 used a sequential cache in complete-line
probabilities. E1767 compared companion pages with more
distant groups at a different complete-word target.
Here a named explanation is an otherwise static set of
page-specific familiar-word preferences. If separate lines
on the same page reveal those preferences, they should
predict the missing halves better than equal-strength
off-page memory, and can improve independent-slot recurrence.
A failure leaves identity dependencies or other unmodeled
one-slot structure open.

## Source and shared information

One producer and one auditor pass on the SHA-bound E008 strict
typed TRAIN archive and immutable E1495 compiled DFA. Exact
hash histories returned UNKNOWN_IN_INDEX_COVERAGE. Reconcile
E008, E1495–97, E1592/E1632, E1939, E1950, E1953 and E1954.
E1133 and E1767 are authored evidence only. Old exact scopes,
images, original external bodies, examples, source frequencies,
raw transcriptions, other witnesses and protected data stay closed.

Keep both strict EVA views and both fixed sides, literal
pages, original widths and roles, actual fixed halves and
origins. As in E1953–54 all models receive observed
familiarity status, using each witness's other-fold full
word types. Actual moving halves are withheld from target
predictions. No held stock or within-target spellings in
donor weights.

Use the literal line-ordinal parity division from E1939.
A page needs at least two original eligible lines in each
set. Keep all other pages and groups in the dispositions.
Predict odd lines using only even-line donor spellings and
vice versa. Use no target line to fit its own law or the
global law. The two predictions reuse the same page in
opposite roles and imply no historical writing sequence.

## Matched laws

GRAMMAR is E1953's conditional open grammar exactly, also
used by E1954. For a familiar target position find m
occurrences of familiar donor words at the same complete
fixed half, width and role on the other side of its page.
Use the same memory fraction m/(20+m) in both rival laws.
If m is zero both reduce exactly to GRAMMAR. Unfamiliar
positions keep exactly the same restricted grammar.

- SAME_PAGE uses the normalized moving-half occurrence counts
  from that compatible same-page donor row.
- OTHER_GROUP uses normalized moving-half counts for the
  matching width, role and complete fixed half from other
  physical folds. If that row is empty, pool the three
  roles at the same width and fixed half. Familiarity
  guarantees nonempty pooled support whenever m is positive.

Both memories therefore spend the same probability mass at
the same target positions. Other-group estimates can use
more occurrences to estimate a distribution, while the
mixture strength reflects only m in both cases. No
conditional word-frequency or memory-strength grid.

## Frozen decision

Require 200 familiar slots in 25 physical groups with
different SAME_PAGE and OTHER_GROUP predictions in each
view and orientation. Retain all targets on eligible
pages including unchanged cases. Use normalized scores
given the same status and one fixed half.

Equal-group means and all deletions must exceed .02 bits
per original eligible slot for SAME_PAGE over each rival,
with fixed-group lower 95% endpoint above zero. Calculate
exact recurrence within each held parity separately and
add their pair opportunities. No pair across parity sets
enters that rate. Use all-width different-line pairs and
report the familiar and unfamiliar contributions in the
same denominator. Familiarity counts are supplied, and
unfamiliar recurrence must be identical in all three laws.
Accept repeat calibration when points, deletions and both
endpoints lie inside ±1 per thousand in every view and
orientation. Use 2,000 paired group draws with seed
1955000 plus 100 per witness, 30 per orientation and offsets.
The recorded E1939 eligibility and original E1954 page
counts and supplied information remain anchors.

JOINT requires skill and repeat calibration. SCORE_ONLY
needs joint skill and misses calibration. Other assessed
cases stay OPEN; insufficient support returns UNASSESSABLE.
A result about conditional spellings and page-level information
does not establish a historical production process or a reading.

## Qualification and limits

Verify the exact parity assignment, separation between
target and donor lines, matched weights, excluded pages,
simultaneous geometry and count conservation. The original
source-free assertion reversed the even and odd return values
and is preserved. The corrected fixture names both halves.
Both full invented phases must recover planted page-local
preferences. Per native phase hard limits 600 seconds, 512 MiB,
4 MiB result and 1 MiB progress. Journal once per read and
flush per group. Preserve part-failures and retire unused
passes. No native retry.
