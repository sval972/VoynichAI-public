# E1926 - No stable direction in the complete before/after comparison

## In plain language

When Voynich letters are already visible, the sign
before a possible space helps place that space more
than the sign after it. We asked whether that advantage
also appears when the model has to forecast all the
signs. Either side could be marked in training, with
the same number of marks and the same width model.
We compared the recorded marks with relocated marks
for both sides. The recorded marks did worse than the
relocated marks on either side. The difference between
sides was small and changed sign between transcriptions.
Next check whether the same forecast can recover the
side of deliberately placed marks in known prose.

## Evidence

Both arms mark strictly internal cuts with the same
frequency. First two signs and the line's final sign
retain the same continuous law. Relocating the central
cuts retains the same raw signs, per-line mark counts,
widths and first/last two words. In ZL 487 lines in
38 groups move at least one cut. In IT 1,248 lines
in 43 groups do. Total displaced cuts 1,646 and 4,621.
The width graph hides the actual query divisions
and word count, charging a complete length-conditional
sign forecast.

| Comparison | ZL bits/sign [interval] | IT bits/sign [interval] |
|---|---:|---:|
| BEFORE real − BEFORE relocated | −.01986 [−.02750,−.01278] | −.02351 [−.03109,−.01524] |
| AFTER real − AFTER relocated | −.01121 [−.01862,−.00314] | −.02691 [−.03672,−.01734] |
| BEFORE placement difference − AFTER placement difference | −.00865 [−.01731,−.00050] | +.00340 [−.00389,.01035] |

Group intervals use 2,000 paired draws. Both sides
show a practical loss from recorded placement in both
witnesses. Both recorded models also lose to the static
baseline by .023–.043 bits per sign on average and clear
the frozen directional loss rule. The main difference
between sides passes neither directional criterion nor
equivalence. The registered outcome is
MATCHED_BOUNDARY_SIDES_OPEN.

## Verification and next comparison

The full fit, factored and absolute path scores, exact
geometry and original static law were independently
verified. The maximum difference is 1.82e−12. The
phases ran in 45.64 and 46.18 seconds below 98 MiB.
Freeze cec5ee3a7e73d254cc8231d0712e7e17271a7a69.
Both E008 TRAIN passes closed. No retry, raw or protected
data, images or external retrieval.

The result leaves the conditional E1906 cut finding
intact. This binary mark mechanism has poorer complete
forecasts in both readings, and its placement gains do
not show a stable direction. That leaves the sensitivity
of the whole-sign comparison to known before or after
variants open. Select known Latin and English FIT prose
with paired reversible variants and matching counts.
This is a different controlled experiment. It does not
use protected Voynich evidence or claim a language,
reading or certified intermediate breakthrough.
