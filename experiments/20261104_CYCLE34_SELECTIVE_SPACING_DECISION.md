# Cycle 34 — Can cross-direction agreement identify better spacing candidates?

E1236 gave much higher probability to recorded masks after
training on original cuts than after shuffling them. E1238
turns that probability gain into more exact recoveries, but
even its better direction misses most lines. E1237 does not
resolve which transcription's breaks drive its predictive fit.
The practical uncertainty is whether two unchanged directions
can identify a better subset of candidate lines before any
physical or linguistic interpretation.

| Candidate | Distinguishing predictions | Decision |
| --- | --- | --- |
| Compare agreement of complete masks to single-model confidence at exactly matched coverage | If the directions carry complementary information about breaks, agreement should select more exact recorded masks than either individual confidence ranking. If agreement mainly duplicates confidence or shared model bias, it will fail to give a reliable advantage. | Select. Uses sealed numeric outputs and tests a concrete abstention policy before considering any independent evaluation. |
| Add a line-level latent reusable word | Persistent word identity could add information beyond the local decoder. | Defer. E1210 missed its joint visible-boundary criterion. A new unspaced formulation must justify its scope and compare against a calibrated no-lexicon decoder. |
| Pick high-scoring lines as lexical anchors | Frequent, stable segments could be informative. | Park. A stable segmentation candidate still requires independent evidence before it can support a meaning. |

Compare the exact E1238 forward and reverse original fits.
The agreement policy accepts a line only when both have a
unique maximum and both predict exactly the same cuts in
recorded coordinates. For each physical group, select the
same number of lines for each individual fit by ranking that
fit's maximum posterior. Selection uses no recorded cut.
Compare exact annotation agreement and report coverage.
Avoid new threshold searches, fits, image or protected input.
The two models share evidence and an alphabet. Agreement is
a testable selection rule, not independent corroboration.

Require enough contributing and selection-changing groups
in both views. Freeze precision, coverage and improvement
criteria before opening the sealed outputs. The outcome can
qualify or park this selection policy. It cannot establish a
historical segmentation, direction, reading, or language.
This packet opens no payload.
