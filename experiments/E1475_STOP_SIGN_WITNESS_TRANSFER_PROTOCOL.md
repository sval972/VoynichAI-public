# E1475 — Transfer a stopping effect between ZL and IT

Cycle 80 block 3. E1474 found a shared preceding-sign
effect across age and role. A common spelling constraint
predicts that the effect transfers between transcriptions
after calibrating each target's detailed stopping rates.
A witness-dependent effect predicts an advantage for the
target's own fit. E1444 transferred a different y/q cue
on aligned junctions. This test transfers only fitted
preceding-sign offsets and uses each witness's own targets.

Use the exact E1165 TRAIN frames and each phase's sealed
E1474 output. Reconstruct the original line identities,
support digests and shared-versus-one scores. Use the
original folds in both views, excluding the scoring groups
from both fits. Recover preceding-sign log-odds offsets
from the E1474 shared fit, anchoring literal o at zero in
its connected observed-support component. Preserve other
components as uncalibrated. Restrict scoring to original
supported positions whose whole detailed target fitting
column has its signs connected to o in both fits.

For each eligible age/role/recent-sign column, hold the
target smoothed pair exposures and total stops fixed.
BASE uses the constant stop proportion of that column.
OWN uses its original E1474 shared fit. CROSS substitutes
the other witness's preceding-sign offsets and solves for
the unique intercept matching the target stop margin.
Check this recalibration on OWN too. BASE and both offset
laws have the same detailed target fitting stop margin.
The historical one-sign forecast is used only for replay.

Require 1,000 common positions, 20 groups and at least
100 stops and 100 continuations per witness. Otherwise
UNASSESSABLE_SUPPORT without joint scores. Equal-group
bits per common decision, 2,000 paired group draws and
seeds 1475000/1475001. A win means both gains >.005 and
positive lower bounds. TRANSFER_SUFFICIENT requires CROSS
over BASE and both OWN-minus-CROSS intervals inside ±.005.
If OWN beats both rivals, report OWN_ADVANTAGE. Otherwise
report TRANSFER_GAIN for CROSS over BASE, or UNRESOLVED.
These are two related transcriptions and reused TRAIN,
with no independent manuscript or language inference.

Four TRAIN frame passes and two sealed numeric passes.
No raw, protected, image, external or nested earlier runner
access. Audit separate graph/least-squares offset recovery,
independent margin checks and alternate group resampling.
Owned checks cover disconnected support, invariance to
offset origin, refitted margins and output envelope.
90 seconds and 4 MiB per phase. Preserve failures and retire
unused passes. No new target mask after scoring.
