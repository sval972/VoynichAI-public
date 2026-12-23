# TRAIN-only selection made before E1742 validation intake

## Selected manuscript question

E1741 finds that same-page donors improve complete-word forecasts
at matched donor counts. The donor models give identical total
mass to the union of their selected spellings. Their fixed reuse
weight gives too much mass to that union for unfamiliar words
and too little overall. Ask whether the page gain reflects
knowing that a word belongs to the donor pool or predicting which
word within the pool occurs.

Use only exact derived E008 TRAIN. Rebuild the E1741 matched
contexts and off-fold word laws. Factor each cell's normalized
complete prediction into donor-union membership and the exact
spelling conditional on that membership. Learn a shared union
probability off-fold, contrasting a common calibration with
familiarity-specific calibration. Give BASE, PAGE and COMPANION
the same calibrated mass in every active cell. Preserve their
relative probabilities inside and outside the union. This holds
class, familiarity and pool membership fixed when comparing
their choices within the pool. No target spelling, held class
or membership is supplied to the complete predictor.

The exact shape of calibration, fixed thresholds and resource
limits must be chosen using TRAIN and invented evidence only.
No E1742 result, support, diagnostics or inferred direction may
enter. This selection applies regardless of the transport result.
