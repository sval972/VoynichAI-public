# E2169. Causal spelling recall by a preceding-word cue

## Scope and prior

One producer and one auditor on strict E008 derived TRAIN
`results/E008/v1/converted_loci.jsonl.gz`, SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Preserve exact source identity, all 5,000/12,676 original word slots,
literal page, line and role and separate readings. Reconcile
history with
E2155 and E2160–E2164, E2167 and E2168 closed protocols.
No old result payload, raw, protected, image, external or historical data.
Prior scopes and the historical context null stay closed.

Reuse E2160's normalized Q and shape masses B with original
length, initial q and terminal y shape. Preserve width overflow.
Fit on three original physical folds, use the next fixed fold
for the original adjacent calibration t and r, and hold the
fifth. Adjacent calibration needs 300 slots in six groups.
No new rate or variant fitted after this existing geometry.
All contenders use the same full next-shape forecast and
same within-shape fresh spelling Q. Conditional on each
possible shape with mass B, the copy action weight is
c=r/(t+(1−t)B). Each rule selects one candidate donor and
mixes its exact identity with the fresh shape law. With
no donor, use the fresh draw. Build causal forecasts for
every possible shape with no given actual target shape,
fitting membership or future spelling. Selecting a donor
from an observed cue can alter the unconditional spelling
marginal; all arms share only the fresh law, shape transition
and fixed copy weight. Held rates test the resulting
forecast directly.

## Causal donor policies and controls

Use the actual preceding retained noninitial word at the
immediate previous original slot on the same literal line
when available. An earlier word is eligible for the three
new policies if it has its own adjacent preceding word
and those two original roles match the current pair's
roles. Require an earlier original line on the same page,
and the candidate target shape. No later slot, different
page, nonadjacent context or omitted first word is a cue.

RECENT chooses the latest candidate from that common list.
CUE chooses the latest candidate whose preceding word has
the same typed width and q/y markers as the current visible
preceding word. If none matches, use RECENT. If CUE picks an
older donor, AGE chooses the latest different-cue candidate
in the same role-clock distance band as CUE (1–4, 5–12,
or 13 and greater earlier same-role slots). If unavailable,
AGE uses RECENT. If the two other policies select the same
donor, AGE uses it too. The original INDEX reference
remembers the latest any-line earlier word of that shape
regardless of original preceding role or cue. All three
new policies use INDEX when they lack an eligible cue
or earlier-line donor. Each policy uses the same observed
prefix and fixed budget, but answers a different question
about which word to remember.

## Held geometry and decisions

The DIVERGENT primary subset gives the actual candidate shape
for selection only, after the complete forecasts are formed.
Require a genuinely older CUE donor with a different spelling
from RECENT and AGE, plus a real age-matched AGE candidate.
Retain all such target slots, including folds with zero copy
weight, and keep the active count separate. Need 200 targets
in 18 physical groups and 100 positive-weight cases in 12
groups. FULL needs 1,000/20, UNFAMILIAR 150/15. Preserve
groups, no-cue and available donor counts. Age bands are
coarse: an exact age or positional match is not implied.

On the DIVERGENT roster give the actual shape and causal
choices for a separate absolute assessment. Count whether
the target matches each of CUE, RECENT, AGE and any member
of the distinct three-word donor set. Exact names can overlap
for RECENT and AGE while CUE remains different. Forecast
the same events in each arm with the exact complete Q shape
marginalized to these candidates. Each rate needs 200/18
and .02 absolute equivalence. Distinguish inadequate exact
rates from improved relative probabilities.

CUE must beat INDEX, RECENT and AGE by .02 bits in the
DIVERGENT primary panel in both views. Conditional adequacy
also requires all four equivalent CUE absolute rates in
both and no negative or unassessable full/unfamiliar
contrast. Keep predictive-only, recency winner across
both, equivalence, open and unassessable branches.
No inference about intended word meaning or an identified
process. Both witnesses are related and the fixed-fit
group intervals omit adaptive selection.

Use 2,000 physical-group resamples. Seeds 2169000 plus 1,000
per witness and 100 per panel in FULL, UNFAMILIAR and
DIVERGENT order, then 0/1/2 for CUE over INDEX/RECENT/AGE.
Rates use 2169500 plus that witness offset, ten per event
in CUE_TOKEN, RECENT_TOKEN, AGE_TOKEN, ANY_DONOR order, and
INDEX, RECENT, CUE, AGE model offsets. Keep paired
uncertainty and all deletions. Local 240 s and 768 MiB
per phase, 8 MiB encoded output and 1 MiB progress.
Checkpoint each fit and group. Qualify finite normalized
probabilities, both full planted routes, independent held
output checks and 84 scientific regressions. Preserve
original failed/partial paths. No native rerun or backfill.
