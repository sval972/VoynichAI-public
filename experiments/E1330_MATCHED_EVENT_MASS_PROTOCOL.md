# E1330 — Match fitting event weight without adding observations

4 November 2026. Cycle 51 block 5. Prospective TRAIN experiment.

E1329 gained .368/.330 bits per line by adding 877 distinct IT lines on
the original fitting faces. This changes the observed count patterns and
the total weight of counts relative to fixed pseudocounts. Test the second
explanation alone. If matching weight with unchanged count proportions
recovers the gain, the fitted estimator can account for it through
effective smoothing. If enlarged distinct-line fits still win, changing
weight alone leaves a material residual. E1328 tested fixed-count line
replacement. It did not isolate smoothing. No weight ladder, new
partition, new exposure role or validation transport.

## Design and decision

Use the E1327 common IT fitting locations and exact consensus labels.
Verify the E1329 identity and event-count ledger. Within each excluded fold,
compute the exact rational enlarged/global event total divided by
common/global event total from E1329. Multiply every empirical count
at orders 0, 1 and 2 in GLOBAL and both FULL class snapshots by this one
ratio. Check exact event-mass equality and invariant empirical proportions.
Keep the same A/B prior and all pseudocount constants. Refit the four ROLE
weight vectors per class and prepare the same two normalized E1325 hybrids.
There are no additional observations, and the weights do not imply extra
independent lines. Match total GLOBAL mass. A single multiplier does not
match every individual class/context mass of the enlarged corpus.

Score both original observations at the same 679 held-out locations in
43 TRAIN groups, conditioning on exact tail word lengths and integrating
the first word. Compare scaled minus common and enlarged minus scaled for
the continuation-minus-onset gain. Use only E1327/E1329 phase-matched numeric
scores as reference. Verify query denominators, class priors and that the
two differences sum to the E1329 gain. Units are bits per shared line,
equal physical-group weight, paired 2,000 PCG64 draws with seed 1330000
and central 95% linear intervals. Both enlarged-minus-scaled means above
.15 with positive lower limits indicate a distinct-line advantage over
this control. Count scale is sufficient at this resolution if both scaled
means improve over common by above .15 with positive lower limits and
both enlarged-minus-scaled intervals are inside ±.15. Otherwise unresolved.
Report both directions and all negative groups.

## Sources and operating limits

Eight SHA history lookups were unknown within index coverage. Reconcile
with E1165/E1151 and E1317/E1327/E1329 closure records. In each phase read
the two E1165 TRAIN frames, E1151 bundle and phase-specific E1317, E1327
and E1329 archives once. No raw, protected, original annotation, image
or external source. Source-free checks qualify exact rational weighting,
the existing smoothing law and independent fit-margin and scoring paths.
Local CPU, two to five minutes expected per phase, 480-second cap and
32 MiB output cap. Preserve original failures, retire unspent reads and
retain identity metadata and numeric aggregates only.

The initial owned fixture compared tuples with a verifier that treats
tuples as scalar values. It reported a mismatch at approximately 1e-15.
The fixture now presents the ordered score pairs as lists to that verifier.
No scoring rule, tolerance or scientific gate changed. No source was read
before this correction.
