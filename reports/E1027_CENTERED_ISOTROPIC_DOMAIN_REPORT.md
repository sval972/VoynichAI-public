_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1027 — A new centered shared-scale map

## Plain-language explanation

**Question.** Can a different mathematical formula handle a vertical or horizontal
point list consistently, while refusing a list that has no extent at all?

**Approach.** Center both coordinate columns and divide by their common largest
range, then reverse the second normalized coordinate. Test every one of the 729
ordered three-point lists on the frozen small grid, including repeated points.
Separate Fraction and reduced-integer calculations retain and compare every
coordinate and transform, not just totals. Fixed translations, uniform scales,
reflection, coordinate interchange, reversed order and one perturbation per
supported case are included. The proof below is separate from finite checks.

**Findings.** The exact complete outcomes and counts follow. A supported input
has at least one varying coordinate column. A constant column maps to the center
of the output square. All-identical points remain explicitly unsupported; no
invented coordinate or score replaces that failure. These are constructed
mathematical results, with no source scores or handwriting measurements.

**Limitations.** This new formula changes ordinary nondegenerate inputs too.
It is not an extension or repair of E1017's original per-axis formula; its
forecasts stay None and eight original score/group paths remain absent. Coordinate
aspect ratio is not verified physical aspect ratio: coordinate meanings, units,
axes, pen widths, ink/sample values, stroke boundaries and letter identities
remain unestablished. The model was proposed after exposed development-domain
observations. Arithmetic independence shares authored inputs, process framework,
OS/runtime and observer; it is not independent physical or scholarly evidence.
No native, validation/test text, source coordinate or image was read. No language,
cipher family, key, meaning, translation or decipherment is established.

**Next step.** This map is mathematically eligible for a separately frozen
computational comparison if the complete domain certificate passes. Any cached
cohort use must preserve every predetermined example, retain development exposure,
declare the model change and compare complete scores with wrong-pair controls.
No scoring, physical calibration or native admission follows automatically.

## Analytic domain and continuity certificate

For each coordinate let its extrema be l,h, midpoint m=(l+h)/2 and range r=h-l.
Set D=max(r_0,r_1). The new map is (1/2+(x-m_0)/D,
1/2-(y-m_1)/D) for D>0; D=0 is unsupported. Every centered coordinate lies between
-D/2 and D/2. A zero-range column is exactly centered and normalizes to 1/2.
Common positive scaling and translation leave these ratios unchanged. First-axis
reflection changes (u,v) to (1-u,v); interchange changes it to (1-v,1-u).
Reversing input order reverses output order.

If corresponding input coordinates differ by at most delta, extrema and midpoints
differ by at most delta, the maximum ranges D,E differ by at most 2*delta, and
centered coordinates a,b differ by at most 2*delta. For D,E>0,
|a/D-b/E| <= |a-b|/D + |b|*|E-D|/(D*E)
<= 2*delta/D + (E/2)*2*delta/(D*E) = 3*delta/D
<= 3*delta/min(D,E). Reflection preserves absolute differences. Minima, maxima,
addition and division by a positive extent are continuous. This proves continuity
on the positive-extent domain, including exactly one collapsed column. It makes
no continuous-extension claim at all-identical point clouds D=0. Finite complete
grid checks corroborate these statements but do not prove the infinite result.

## Complete finite aggregate

```json
{
  "P0": "PASS_SCOPED_PROVENANCE",
  "P1": "SOURCE_FREE_NEW_MAP_DOMAIN_AND_STABILITY_CERTIFICATE",
  "prediction_pass": true,
  "secondary_prediction_pass": true,
  "projection": {
    "primary": true,
    "secondary": true,
    "cases": 729,
    "supported": 720,
    "unsupported": 9,
    "all_transform_domain_checks": true,
    "all_stability_bounds": true,
    "source_reads": 0,
    "model_scores_computed": 0
  },
  "complete_ledgers_identical": true
}
```

## Preservation

