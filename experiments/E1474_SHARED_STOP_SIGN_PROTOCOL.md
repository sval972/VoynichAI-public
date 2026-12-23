# E1474 — Share the preceding-sign stopping effect across age and role

Cycle 80 block 2. E1473 found that separate sign effects
account for most of the two-sign stopping gain. LOCAL keeps
one preceding-sign effect per age-and-line-role cell. SHARED
uses the same preceding-sign effect across those cells while
retaining a detailed baseline for age, role and recent sign.
If age or role materially changes the preceding-sign effect,
LOCAL should beat SHARED. If the effect transfers, SHARED
should retain the gain over the original one-sign rule.

Use the exact E1165 TRAIN frames and phase-specific sealed
E1473 result. Reconcile the original line identities, event
and support digests and additive-versus-one scores. Keep the
same supported decisions, other-fold counts, age and role
cells, smoothing and structural zeros. Neither model sees
final length or following signs. ONE is the original
one-sign comparator. LOCAL is E1473's exact projection.

For SHARED, concatenate the smoothed age/role tables along
their recent-sign dimension. Scale the resulting preceding
sign × (age, role, recent sign) × outcome table by the same
bounded three-margin procedure. Both models preserve every
pair exposure and each detailed recent-sign-by-outcome
margin. SHARED preserves only the global preceding-sign-by-
outcome margins, where LOCAL preserves them within each age
and role. This is a test of sharing the preceding-sign effect,
not of pooling the entire stopping hazard.

Use equal-group bits per original supported decision, 2,000
paired group draws with seeds 1474000/1474001. A win means
both gains >.005 with positive lower bounds. LOCAL_ADVANTAGE
requires LOCAL over SHARED and ONE. SHARED_ADVANTAGE requires
SHARED over both. SHARED_SUFFICIENT requires SHARED over ONE
and both LOCAL-minus-SHARED intervals inside ±.005. Otherwise
UNRESOLVED. Preserve all contrasts and group summaries.
This concerns one conditional spelling law, without historical
or language attribution.

Four derived TRAIN frame passes and two sealed E1473 result
passes. No raw, external, image, protected or nested prior
runner access. Alternate scaling order and independent audit
of preserved margins, support and score replay. Owned checks
cover shared and differing effects, structural zeros, full
table shape and archive envelope. Per phase cap 90 seconds
and 4 MiB, 5,000 cycles per scaling fit. Preserve failures and
retire unused passes.
