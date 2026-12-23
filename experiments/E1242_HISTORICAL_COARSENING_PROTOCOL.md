# E1242 — Test alphabet coarsening on the fixed historical exchange pairs

Cycle 34 block 4. See
[the decision packet](20261104_CYCLE34_HISTORICAL_COARSENING_DECISION.md).
Freeze code, source hashes and exact passes before opening inputs.

Use the exact E013 aligned archive and phase-matched E1241
numeric result. Reconstruct the complete E1241 accepted and
excluded record dispositions, pair design and support. Verify
every scored exact count against E1241. Keep the same 295 paired
exchanges, including any now-identical alternatives. Use the same
page folds. For each fold fit the E1200/E1218 alphabet on the other
pages, combining FAC and DIPL glyph frequencies. Keep the 22 most
frequent codepoints, using codepoint order to break ties. All
others map to one OTHER class. Apply this same map to query and
vocabulary. Never recompute eligibility or re-pair after mapping.

Compare original-minus-exchanged attestation at the same pairs
before and after coarsening. Primary attenuation is exact gain
minus coarsened gain in DIPL, per word with equal page weighting.
Use 2,000 paired draws, seed 1242000. A lower bound above .15
gives MATERIAL_ATTENUATION. If the coarsened gain's lower bound
exceeds .05 and attenuation's upper bound is below .15, classify
HISTORICAL_GAIN_RETAINED. Otherwise UNRESOLVED. Report FAC, the
number of inert mapped exchanges, and the fraction of original
query codepoints mapped to OTHER. This tests a specific observation
model rather than a general alphabet-size or language effect.

One exact source and one sealed result pass per phase. Reconcile
E013, E274, E1200, E1218 and E1241 prior exposure. Caps are 300
seconds, 16 MiB compressed historical input, 192 MiB decoded
historical input and 32 MiB output per phase. Forecast under
60 seconds and 16 MiB output. No native, protected, raw, image,
external or reopened scope. Preserve original partials and
retire unused passes after failure.
