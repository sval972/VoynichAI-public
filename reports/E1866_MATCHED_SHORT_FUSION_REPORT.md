# E1866 - Independent short-stock draws improve widths and forecasts

## In plain language

Free joining of familiar words had made endings too long. We tested
two ways to favor short pieces. One always took one draw from a stock
of one- and two-sign words. The other made that stock choice independently
for each piece. Every individual piece had the same probability under
both rules, and the two rules had identical expected width.

Both produced a realistic range of ending widths. Independent choice
forecast unfamiliar endings better than forcing exactly one short-stock
draw. It also beat free joining and plain spelling in both transcriptions.
It still produced too few unfamiliar endings, and its forecast did
not reliably match a model that learns ending widths separately.
The next test checks for a fusion forecasting gain on intact lines
of a known historical edition, where no space was deliberately removed.

## Frozen evidence

**SHORT_FUSION_OPEN** under the full decision. Support passed in both
witnesses. ONE and IID have the same fitted rate in each fold. The
ordered piece marginals and mean fused width agree exactly. Width
dispersion and spelling can differ.

| Novel-final contrast | ZL bits per ending [range] | IT bits per ending [range] |
|---|---:|---:|
| IID minus ONE | +.18793 [0.03341,0.35119] | +.24195 [0.04047,0.52176] |
| IID minus FREE | +.22559 [.03805,.45191] | +.18637 [.09737,.28802] |
| IID minus BASE | +.71812 [.39687,1.07238] | +1.08418 [.68454,1.51744] |
| IID minus COND | -.01599 [-.18389,.16542] | +.10030 [-.08996,.36120] |

The independent score comparison over the three specified rivals
passes all deletions in both witnesses. The lower endpoints against
COND miss the -.05 noninferiority rule. All-final width-only scores
for ONE and IID are both noninferior to COND.

| Witness | Observed mean width | FREE median | ONE median | IID median | Observed novel-final rate | IID median |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 4.7447 | 5.0494 | 4.9212 | 4.9563 | .38458 | .31729 |
| IT | 4.7248 | 4.9657 | 4.7678 | 4.7982 | .31138 | .24016 |

Both shortened laws pass the mean and both width-tail generation
screens in both witnesses. Neither passes novelty in either. ONE
constrains the latent stock draw, so the unrestricted piece can
also happen to be short. Width is measured in EVA signs, with
no physical span or grammatical assignment implied.

## Audit and closure

Independent AUDIT_PASS at maximum difference 3.55e-15. Producer
22.2 seconds and auditor 25.1. Both exact E008 derived TRAIN passes
closed. No protected, raw, image, historical or outside access.
[Protocol](../experiments/E1866_MATCHED_SHORT_FUSION_PROTOCOL.md)
and closure.
