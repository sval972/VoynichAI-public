# E711 — Exact boundary-count null moments before a native test

Distinct from CLOSED E010 (right-edge-column partner shuffle), E022 (length/
role/edge-preserving donor exchange), E104 (conditional predictor refits) and
E105 (saved loss attribution). Preserve all their results. This qualifies a new
reference that permutes WHOLE words within each line, with either all positions
free or first/last words fixed. It does not yet use native or publicpaper data.

For each word occurrence let a=1 if its final unit is end-preferring, b=1 if its
initial unit is start-preferring; labels are fixed under the reference. Encode
the four categories00/01/10/11 with countsN00,N01,N10,N11. Setm=sumN,
A=N10+N11, B=N01+N11, C=N11, S2=AB-C. The scoreT counts adjacenta_left*b_right.

Free-order mean=S2/m (zero ifm0). For m>=2,
E(T²)=E(T)+(2S3+S4)/(m(m-1)), where
S3=C*((A-1)*(B-1)-C+1), and
S4=(A-C)_2*(B)_2 +2C(A-C)*(B-1)_2 +(C)_2*(B-2)_2.
Use fallingfactorial(n,2)=0ifn<2, exact integers/Fractions and zero shortcases.
Variance=E(T²)-E(T)², never floatclipped.

Fixed-edge reference permutes m interior occurrences, with a0 the fixed first
word's final flag and be the fixed last word's initial flag. Ifm0, T=a0*be
deterministic; m1 has no permutation uncertainty. For m>=2,
mean=freeMean+(a0*B+be*A)/m;
second=freeSecond+(a0*B+be*A)/m
 +2*S2*(a0*(B-1)+be*(A-1)+a0*be)/(m(m-1)).
All endpoints are occurrences; duplicate word types do not create independent
or additional permutations. For independent per-line references, means and
variances sum. These are reference-distribution moments, not a causal model.

P1 all495four-category countvectors withm0..8, free +4fixed-endpointcases each
=>2475questions agree EXACTLY with exhaustive distinctcategory-order histograms.
Retain all87381categoryorders and their5scores, not selectedexamples only.
P2 512seed711long multisets (m9..128) under all5conditions =>2560morequestions
agree with an independent ordered-position-event/category-assignment oracle,
not closed-form reuse. Total5035momentquestions. Seeded data uniform category
choices, not naturalwordmodel. No inference from favorable randomcases.
P3 32seed711compoundgroups of1–5short permutedblocks (length0..6, independently
chosen FREE or one of4fixed-endpoint modes) have exact summed
moments agreeing with independently convolved finite histograms. No artificial
cross-line edge is introduced. Fixed degeneracies/invalidinputs/transpose/
all-one/mixed endpoint cases covered by>=20scientificfixtures.
P4 for every finite histogram, all integer score thresholds0..m+1 and both
tails verify the Cantelli upper bound Var/(Var+distance²), returning1when the
threshold is not beyond the mean. Exact rational comparisons; this is a bound
under the declared reference distribution, not a calibrated populationp-value.

Freeze module/tests/generator/independentoracle before execution. Exactrational
agreement has zero tolerance; preserve any failed formula/control. No tuning,
cap rescue or clipping. CPUexpectedseconds to fewminutes; 600sphase/128MiB
outputs/checkpointpercountcase. Allartifacts insideproject, oldversionsretained.
No native/protected/externalcode/calibration/sourcecorpus/network/images/GPU/
Azure/install/contact/publication/reset. Seal only after guard/log completion.
Plain-language report/localcommit. STOPphysicalDisk154/NTFS140. Continue1%goal.

Ifqualified, separately preregister a TRAIN-only source/witness/unit-specific
analysis. High end-to-start rates can reflect endpoint inventories; do not
prejudge excess direction or rename this a test for meaning/language/cipher.
