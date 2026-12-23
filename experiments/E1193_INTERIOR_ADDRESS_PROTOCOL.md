# E1193 — Are pair-specific glyph rules needed inside words?

Cycle 25 block 3. Registered before implementation and new TRAIN reads.

## Decision and scope

E1192 found that a full two-glyph emission table beats additive log odds.
The additive model pooled two different settings: the first two glyphs after a
space, and places where both preceding glyphs are inside the current word.
A mechanism can have special junction rules while retaining separate effects
inside words. Test this alternative by granting full tables to all addresses
that contain a space and re-estimating the separable law only on interior
addresses. E713 diagnoses the ordering of adjacent word ends and beginnings.
E1183 adds third-glyph memory. Neither tests this interior-only restriction.
Do not retune E1192 or seek held-out data before locating the constraint.

Use only the two exact E1182 derived TRAIN frames with one producer and auditor
pass each. Exact hash history queries missed the bounded index. Manual review
establishes E1165 and the closed E1182, E1183, E1191 and E1192 scopes. Same
projection, exclusion of f2/f7 and whole unsupported lines, independent unit
replay, original physical folds. Supply the first word and tail word count.
All events have the same E1182 CONSTANT stopping factors. No protected data,
raw text, images, external fitted stock or prior result body required.

## Frozen models and endpoint

Use E1192's half-count cube and its unchanged SEPARABLE and FULL emission
tables. HYBRID keeps FULL at all addresses containing space. It independently
fits the E1192 separable law to the alphabet-only interior subcube with the
same pseudocounts, tolerance, cycle cap and scaling rules. Thus all differences
between HYBRID and FULL occur on glyphs whose two predecessors are in the same
word. All laws remain normalized and predict every tail glyph and stop bit.

The primary contrast is FULL minus HYBRID in bits per all scored glyphs, first
within leaf, then equal leaves. Report `INTERIOR_JOINT_ADVANTAGE` if mean gain
exceeds .005 and the paired lower bound is positive in both witnesses. Report
`BOUNDARY_RULES_SUFFICIENT` if HYBRID beats SEPARABLE by .005 with positive
lower bound and the upper bound of FULL minus HYBRID is below .005, in both
witnesses. Otherwise report unresolved. Use 2,000 paired group draws per view
with seeds 1193000 plus view index. Preserve whole-line scores and signed group
results. Record the near-space and interior contributions to FULL minus the
original SEPARABLE score as descriptive diagnostics. No other positional split.

Replay known E1192 line counts and original global comparison means as checks.
Audit separate unit/event construction, scaling order and initialization,
normalization, count margins, zero near-space score differences, the whole-line
and group contrasts, and every bootstrap draw. Qualify exact role assignment
and positive fixtures for either outcome. Forecast under one minute and 16 MiB
output, hard caps 600 seconds and 128 MiB. Close all consumed or retired passes.

An interior joint advantage requires pair-specific interactions in this
comparison even after granting exact near-space rules. It leaves other sharing
mechanisms and historical explanations open. Boundary sufficiency would narrow
the location of the demand on the tested laws at the chosen tolerance.
