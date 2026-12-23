# E1922 - Page sharing improves the stronger three-sign forecast

## In plain language

Earlier tests let only a small part of the sign model
vary by page. That helped much less than sharing short
patterns in a simpler forecast. Here we let the strong
model's complete next-sign probabilities vary. One
version shares those probabilities among lines of a
page. The other draws them anew for every line. The
two give the same probabilities to a single line
viewed alone. Sharing across a page improves complete
sequence forecasts in both transcriptions. This
suggests the restriction to the fallback part mattered.
A separate generation test is still needed to find out
whether the model reproduces common repeated-word forms.

## Evidence

Each model receives held line lengths and page membership.
It charges the same starts and all later signs. STATIC_TWO
uses the fixed two-sign-context means of E1919. LINE_ROW
and PAGE_ROW integrate draws centered at those same
means, with the same concentration 20. The only
difference between the adaptive models is whether the
row draws stay in use across lines of a page.

| Forecast contrast | ZL bits/sign [interval] | IT bits/sign [interval] |
|---|---:|---:|
| PAGE_ROW − STATIC_TWO | +.05011 [.03795,.06245] | +.06576 [.05429,.07756] |
| PAGE_ROW − LINE_ROW | +.03261 [.02380,.04175] | +.04941 [.03982,.05962] |
| LINE_ROW − STATIC_TWO | +.01750 [.01148,.02469] | +.01635 [.01176,.02192] |

Both PAGE_ROW comparisons beat the .01-bit mean and
deletion rule. The minimum PAGE_ROW − LINE_ROW deletions
are +.03054 and +.04677. Equal physical-group intervals
use 2,000 paired draws. The registered decision is
WHOLE_TRANSITION_ROW_SHARING_PAGE_WINS. The full-row
PAGE gains over E1919's PAGE_BACKOFF at the point are
+.04659 and +.06361 on the exact same roster. They are
descriptively consistent with useful variation outside
the fallback channel, under this prior and scoring law.

All 682 ZL and 1,575 IT lines remain. The first invented
conflict fixture accidentally duplicated other contexts
and failed its intended direction. The failed check is
preserved. A corrected invented case isolates the one
disputed context and passes. All probability laws and
native thresholds remained the same before the freeze.

## Verification and decision

The grouped-product auditor and sequential producer agree
within 3.64e−12. Every selected page, fitting total and
STATIC_TWO page score match archived E1919. All first and
later probabilities are normalized and one-line page
scores agree between the adaptive models. The actual
phases ran in 2.36 and 3.73 seconds under 97 MiB.
Freeze 3d6e2bb647964f673bf2223e458c9f7902092abc.
Both exact E008 TRAIN passes closed. There was no new
protected, raw, image, network or outside-witness access.

The gains establish a predictive difference with shared
geometry and annotated lengths. They do not identify
whether topic, hand or a production rule generated
the page variation. The training transcriptions are
correlated. The result supplies scoped mechanism
discrimination and falls below the intermediate
breakthrough standard.

Next generate signs from PAGE_ROW and LINE_ROW with the
actual signs and word counts absent. Use the frozen
E1912 partition posterior and E1920 readout. This asks
whether sharing the whole rows produces enough word
recurrence, without changing the successful score law.
