# E1476 — Separate baseline recalibration from preceding-sign gains

Cycle 80 block 4. E1475 found only a small own-witness
effect after giving the one-sign baseline the same fitting
margin as the offset law. Determine whether the earlier
E1474 improvement chiefly reflects that recalibration on
its entire original population, without the transfer mask.

Use the exact E1165 TRAIN frames and phase-specific sealed
E1474 result. Keep every original line, role, age, support
mask and off-fold count. Reconcile all identities and event
digests. No shared-effect refit or new partition.

For an age/role/recent-sign fitting column let N be its
visits, Y its stops and k its number of observed preceding
signs. The original ONE rate p shrinks Y/N to the age/role
rate with sixteen pseudo-visits. E1474 then adds sixteen
pseudo-visits at p to each observed pair. The no-offset
forecast CAL is (Y+16kp)/(N+16k). It matches the shared
model's detailed fitting margin and uses no preceding sign
in its query rate. It has lower shrinkage toward the age-
and-role rate, with effective weight 256k/(N+16+16k).

Score CAL minus ONE on every original supported decision.
Subtract its line score from the saved SHARED-minus-ONE
line score to obtain SHARED minus CAL. Verify the additive
identity and retain both terms and the original gain.
Use equal-group bits per original decision, 2,000 paired
draws, seeds 1476000/1476001. CALIBRATION_DOMINANT requires
CAL over ONE by >.005 with positive lower ranges in both
witnesses and both SHARED-minus-CAL intervals wholly within
±.005. OFFSET_GAIN requires SHARED over CAL by >.005 and
positive lower ranges in both. Otherwise UNRESOLVED. Report
both components even if neither threshold passes. This
allocates predictive gains among fixed fitted laws.

Four derived TRAIN frame passes and two sealed E1474 result
passes. No earlier shared-model fit, raw, protected, image,
external or nested historical runner access. Audit closed
form versus explicit pseudo-row sums, rational probabilities
and alternate group resampling. Owned checks verify the
reduced shrinkage identity, matching column margins and
full-size output envelope. Per phase 90 seconds and 4 MiB.
Preserve failures and retire unused passes.
