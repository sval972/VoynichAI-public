# E1252 — q status on repeated forms that cross preceding-y context

4 November 2026. Cycle 36 block 3. Use one producer and one auditor pass on
the corresponding E1248 outputs for each EVA view. Both hash lookups miss
the bounded history index. E1248–E1250 document phase identities and prior
TRAIN exposure. No earlier frame reread, no protected data, raw transcription,
image, STA or external source.

Use noninitial E1248 slots with nonempty stripped forms. Keep exact page,
stripped form, role and following-y cell, with an explicit unavailable
state for terminals. Reuse E1249's conservative adjacency checks. Sort
by source line and position. Score a link only between consecutive
occurrences in the cell on different lines whose preceding-y flags differ.
Unscored links remain barriers to choosing another pair. Preserve actual
admitted line gaps and all link dispositions.

Hold fixed the observed q total in each of the two preceding-y states
within each exact cell. Under LOCAL, assign q labels uniformly subject to
those margins. This permits arbitrary independent local propensities by
page, form, role and both neighbors, including the entire known local effect.
Count R, the links retaining the same q status, and A, links switching so
only the occurrence after y has q. Other switches remain in the denominator.
COPY doubles the conditional weight per unit of R. COORDINATED_SWITCH
doubles it per unit of A. These are separate normalized assignment laws.
The switch rival requires coordination beyond the supplied local marginals.

Count the joint distribution exactly by path recurrence and audit by
enumeration of the two label combinations. Skip cells with more than
50,000 assignments. Require twelve score-variable cells in six groups
for each endpoint and transcription. If support fails, preserve all
dispositions with no aggregate score. Otherwise use inclusive upper
tails for R and A under LOCAL and Holm correction across the four tests.
Select a rival only if its adjusted upper tail is at most .05 and it
has higher likelihood than the other two in both views. Otherwise
UNRESOLVED. No distance, direction, odds or corpus substitution.

The test supplies the spelling remainder, line order, neighbors and
local q counts. It does not establish the order of writing, whether words
were copied, or whether q carries meaning. Unmodeled composition and
persistent line effects may also cause conditional dependence.

Qualify exact assignments, oriented switches, margins, cap, support
and an invented actual-entry JSON round trip. Forecast under 45 seconds
and 16 MiB per phase, caps 300 seconds and 16 MiB per output. Preserve
partials and retire unused passes on failure.
