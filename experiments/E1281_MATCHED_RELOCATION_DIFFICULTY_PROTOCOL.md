# E1281 — Does the historical relocation advantage survive matching?

4 November 2026. Cycle 42 block 1 decision and protocol.

Select a common-support comparison of E1278 and E1280.
E1280's raw WORD minus LOCAL gain is larger in both historical
readings, while the local model alone chooses more agreed cuts
in Voynich. One explanation is that the historical alternatives
are harder for the local model. At comparable ordered lengths
and local difficulty, that explanation predicts a smaller or
negligible historical advantage. Another predicts a residual
advantage even at comparable local evidence. E1257 concerns
whole-form attestation opportunities, not these fixed-score
relocations. E1279 calibrates native confidence without matching
corpora. Park refits and an extra physical spacing panel.

Use one pass per corresponding phase on each exact E1278 and
E1280 result archive, four numeric passes total. Source-history
lookups on their four hashes miss bounded coverage. Reconcile
the exact result and closure identities manually. No source
frames, aligned source text, images, raw material, external or
protected access. Verify all 1,646 native pairs and 23,941
historical pairs in each reading against their saved geometry,
signed local margins and normalized pair scores.

Match by exact ordered lengths of the two original words and
signed LOCAL log-odds bin [j,j+1) in bits for integer j. Snap
values within 1e-9 of an integer to it before taking the floor.
The sign retains whether the local model prefers the agreed
or moved cut. Admit a cell only with at least three native
physical groups and five page events in each historical
reading. Require at least eight cells, 250 native matched pairs
in 15 groups and 20 historical matched page events per reading.
On failure report UNASSESSABLE_RELOCATION_OVERLAP with no scores.

Assign each source group unit mass before restriction, divide
equally across its scored lines/runs and then across pairs
within each. Restrict to the shared cells. Within each cell
compute the historical weighted mean WORD-minus-LOCAL log
score in each reading and standardize both to the restricted
native cell weights. Compare with the native mean under those
same weights. Also report unmatched cases, coverage and the
unmatched source means descriptively.

Use 2,000 group-weight draws with independent unit exponential
weights for native physical groups and historical page events,
seed 1281000. Use the same historical weights across FAC and
DIPL. Recompute the cell means and native target weights on
each draw. Positive weights keep sparse admitted cells in
scope. These conditional ranges omit model-refitting and
adaptive-selection uncertainty. HISTORICAL_RESIDUAL requires
both standardized differences above .05 bits with positive
lower ranges. NATIVE_RESIDUAL is the signed opposite.
SIMILAR_AT_MARGIN requires both ranges within ±.05. Otherwise
UNRESOLVED. No further matching cutoffs or archive rescue.

Fit sizes, codepoint grouping and editorial selection can
still differ after matching. The test cannot identify a
language, a physical space, or a unique spelling mechanism.
Check geometry, full coverage, no use of WORD in selecting
cells, nested weights, paired draws and both receipt shapes.
Use separate audit aggregation and run real metadata preflights
before freeze. Expected under 60 seconds and 32 MiB per phase,
caps 300 seconds and 32 MiB. Retire unused passes on failure.
