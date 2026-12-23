_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Prespecified guide counterexamples


## C–D. Final regularity

One invented book comprises two abstract surfaces with the same sequence, translated horizontally and vertically on the second. Ten potential rows i=0…9. Local left and right margins 0 and 8. A flat fixed rule would put rows at i. Compare eight histories:

1. Permanent advance rule followed, y=i.
2. Removable guide followed, y=i. No permanent lines.
3. Regular freehand, y=i. No guide at any stage.
4. Permanent advance rule followed but writer skips a ruled place after row four, y=i+1 for i≥5, y=i earlier.
5. Freehand drift. Unit pitch through i=4, then add 1/16 to each successive gap (constant 17/16).
6. Freehand pitch changes to 5/4 after i=4.
7. Freehand doubles one gap, same observations as 4.
8. Fixed rule at i ignored, y=i+1/3 everywhere.

Keep labels outside the estimator. Label separately existence of a fixed trace, any advance guide preparation and actual alignment to an existing guide (including a removable one). Alignment requires coincidence in constructed coordinates with the independent intended guide before loss, no skipped-position penalty. Count no actual guide as no alignment. Cross every book with flat or smooth bend adding i²/200 to row and associated guide and intact or missing observations i=2,7 on both surfaces. Bend is an index-dependent distortion of the original marks. Missing rows leave no index in the estimation stream. Include also explicit thought checks with right margins entirely lost and traces reported on one side alone.

On each observed increasing sequence use the first floor(n/2) values for calibration, requiring ≥3 calibration and ≥3 held rows. Pitch is median of calibration gaps (midpoint for an even count, keep duplicates). Anchor phase to first observed height. Compare (i) largest absolute departure of any gap ending in the held part from one pitch, including the transition, and (ii) largest held distance to nearest member of the fixed arithmetic progression, half ties to earlier member. Normalize by pitch. A maximum ≤1/8 calls regular, with sensitivities 1/16 and 1/4. Both surfaces must pass for a book call. Refuse insufficient, repeated or decreasing heights or nonpositive pitch. No filling, held update or phase search. Compare the descriptive call as a proxy for each label separately.

## E. Preservation and corroboration

Independent finite examples. Truth is an earlier permanent guide. For each case independently specify pricks, ruling-like trace (including a deceptive crease), availability of each channel, and regularity. Use '+' positive observation, '-' observed absence, '?' unobserved. For a single surface-trace call use the second channel. For corroboration require both channels positive, return negative if either is observed negative, otherwise withhold. Regularity alone follows the last column. No attempt to date from visibility.

|Invented object|Truth|Edge|Surface|Regular|
|---|---|---|---|---|
|Used pricked rule|yes|+|+|+|
|Unused pricked frame|yes|+|+|-|
|Unpricked earlier rule|yes|-|+|+|
|Earlier direct impression, straight freehand elsewhere|yes|-|+|-|
|Pricked rule, trimmed|yes|?|+|+|
|Pricked rule, poor surface lighting|yes|+|?|+|
|Both unavailable|yes|?|?|?|
|Earlier rule rubbed smooth, edge intact|yes|+|-|+|
|Later imitation including pricks|no|+|+|+|
|Crease only|no|-|+|-|
|Freehand|no|-|-|+|
|Irregular freehand|no|-|-|-|
|Crease, edge lost|no|?|+|+|
|No preparation, inadequate lighting|no|-|?|?|

Separately compare two methods with identical 2/4 miss totals on four positives, missing the same two or complementary pairs.

## F–G. Accounting

Give TP, FN, withheld positive, FP, TN, withheld negative. Include all positive and negative denominators and those called, coverage, and sharp error intervals treating each withheld outcome as either decision. Repeat by observed row count as descriptive weights. For D count both surfaces' observed rows per book. For E assign hypothetical 12 rows per positive book and 6 per negative except the imitation has 36 and the irregular freehand 24. Compare book weighting to row weighting, leave out each book once, repeat one favorable report twice beyond the original (first history, first case), and exclude damaged observations (D missing rows, E any '?' or rubbed). Preserve counterexample pairs in all main tables. Deletions only diagnose dependence. Verify identities and extremal completions by hand and small enumeration. Save a compact index, full integer tables, limitations and offline checks. No inference to any actual book.
