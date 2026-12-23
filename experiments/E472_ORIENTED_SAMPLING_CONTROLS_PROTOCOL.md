# E472 — Source-free oriented image sampling controls

Frozen before results. Qualify a sampling operator for later word-image alignment; no native or known-script images, text, labels, models or source downloads.

The source is a deterministic 128 × 128 RGB coordinate ramp: red=x, green=y, blue=x+y. Output pixel centers map from an origin in source pixel-edge coordinates through two orthonormal axes at unit spacing. Bilinear interpolation uses source centers at (x+.5,y+.5). Output retains float64 intensities and every mapped coordinate; no integer rounding, clipping, padding or image enhancement. Any sample outside the closed source-center domain refuses the complete rectangle. A last-center sample is valid without extrapolation.

Four fixed positive cases: identity origin(20,30); quarter turn origin(80,20); oblique axes(3/5,4/5),(-4/5,3/5) origin(75,25); reversed axes(-1,0),(0,-1) origin(90,90). Every output is 32 × 24. Two negative cases: origin(-1,0) with identity axes and duplicated along/across axes. Both must refuse. Predictions: all four positives reproduce the analytic coordinate fields with maximum absolute error <=1e-10, all six outcomes match, eight unit fixtures pass.

Freeze source/output arrays before a separate scalar audit using exact rational coordinate construction and hand-expanded bilinear weights. Audit every output coordinate and color value. The shared numeric library and synthetic source are disclosed; these controls cannot validate baseline annotations, word boundaries, physical reading direction, handwriting recognition or language.

Short guarded CPU execution, expected <30 seconds and <1 MB derived arrays; no GPU or Azure need. No manual views. Next separately registered annotation availability or a fixed weak native image alignment after this operator passes. Preserve refusal and failure; no alternative interpolation or margin search under this ID.
