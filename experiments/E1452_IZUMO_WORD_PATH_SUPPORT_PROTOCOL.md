# E1452 — Where does the published stock first fail on complete words?

Cycle 76 block 3. E1450 tested the q event and E1451 tested
the full first emission. E1184/E1185 verified the documentary
kernel without scoring complete manuscript words, and E1186
studied neutral-start word lengths. Here a boundary-only
shortfall predicts most failures occur on the first emission.
A wider shortfall predicts that many words fail even after
their initial sign is available.

Use the same exact E1184 kernel and E1165 TRAIN frames as
E1451. Exclude f2/f7 before projecting a line. Keep E1182's
grouped parser and whole-line rejection. At each ordinary
within-line boundary, condition on the original preceding
terminal unit and start at (terminal, SPACE, 0). Independently
trace the next complete word. Every nonfinal observed unit
requests continue and the final one requests stop. Do not
condition forecast probabilities on completed length. Do
not roll the manuscript forward through an earlier impossible
word or synthesize a path after the first zero. This is a
conditional complete-word check at each original boundary.

Keep absent starting addresses separate. For represented
starts, classify the first zero as FIRST_EMISSION if the
first unit has no emission mass, LATER_EMISSION if a later
unit has none, STOP if the unit can only continue at the
observed word end, or CONTINUE if it can only stop at an
observed nonfinal position. Record zero position, exact state,
unit and stop request. In a positive path retain its exact
conditional probability. Verify represented/absent counts and
the first-emission partition against E1451's receipt.

Require >=500 represented and >=400 first-unit-allowed
opportunities in >=20 groups each, and >=80% represented
coverage. Report equal-group rates for all first-zero classes.
Among first-unit-allowed words, test the share with any later
path failure, including impossible stop or continue at the
first unit. POST_START_GAP requires both lower endpoints >.05.
Across represented starts, contrast post-start failures minus
first-emission failures. DOWNSTREAM_DOMINANT requires both
means >.025 and positive lower endpoints. BOUNDARY_DOMINANT
mirrors it. Among first-unit-allowed words, contrast stop and
continue failures combined minus later-emission failures.
STOPPING_DOMINANT requires both means >.025 and positive lower
endpoints. EMISSION_DOMINANT mirrors it. Allow every qualifying
label, otherwise UNRESOLVED or UNASSESSABLE_SUPPORT.
2,000 physical-group resamples, seeds 1452000 and 1452001,
E1416 near-zero rule. This only constrains the frozen stock
and observed unit projection.

Six exact derived passes, two E1165 frames and one E1184
numeric kernel per phase. C22/C23/E1184/E1451 histories and
f7 documentary exposure retained. No inventory, PDF, raw,
image, annotation, external, protected or nested prior
runner. Producer follows kernel edges. Auditor derives the
state from the observed prefix and checks exact event masses
and product separately. Use alternate parser and bootstrap.
Owned controls exercise all failure modes and full-size
serialization. 90 seconds and 4 MiB per archive. Preserve
original failures and retire unused passes.
