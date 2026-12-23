# E1864 - Global familiar pieces forecast endings better than same-line donors

## In plain language

We asked whether an unfamiliar ending was made by reusing a whole word
from earlier in its own line as one of its pieces. We gave every model
the ending width and the same earlier body words. One model could use
the immediate predecessor as a piece. Another could use any earlier
body word. A global model used familiar words from the training stock.

The immediate-predecessor rule forecast better than the pooled earlier
words. Both improved on plain spelling, yet the global model gave
substantially better forecasts than either. It was also the only model
that reproduced the unfamiliar-ending and donor-match frequencies in
both transcriptions. This makes literal copying from the same line a
weaker explanation for the global score gain at this scope. The result
leaves room for other donor rules and does not identify original
boundaries. The next test asks if endings compensate for the width of
the rest of the recorded line.

## Frozen comparison

**LOCAL_FUSION_OPEN** under the prespecified competition for a local
winner. Support passed in both views. There were 258 ZL and 492 IT
novel finals in 40 and 44 groups. The last body word was eligible as
an anchor for 119 ZL and 271 IT novel finals. Any-body anchor support
was 195 and 418, respectively.

| Contrast on novel finals | ZL bits per ending [range] | IT bits per ending [range] |
|---|---:|---:|
| Global FUSE minus BASE | +1.58032 [1.02627,2.16212] | +2.11135 [1.39604,3.00169] |
| LAST minus BASE | +.92066 [.45781,1.43290] | +.73773 [.42500,1.10631] |
| BAG minus BASE | +.54297 [.22501,.92710] | +.34066 [.14003,.58518] |
| LAST minus BAG | +.37768 [.04949,.78287] | +.39707 [.13159,.71484] |
| LAST minus global FUSE | -.65966 [-1.05904,-.32108] | -1.37362 [-2.17560,-.79595] |
| BAG minus global FUSE | -1.03734 [-1.58686,-.53817] | -1.77069 [-2.59793,-1.09696] |

Equal physical-group weights and fixed group resampling. All-final
LAST minus global FUSE is -.19318 and -.35255 bits. Only global FUSE
passes all three generation diagnostics jointly. LAST overproduces
matches to the immediate donor in both witnesses. Observed rates are
1.55% and 1.35%, compared with its generated medians of 3.96% and 2.86%.
Neither anchored law reproduces novel-final frequencies in either
witness. The comparisons concern exact outer components, the observed
noninitial prefixes and supplied widths. No causal direction is proved.

## Audit and closure

Independent AUDIT_PASS, maximum difference 1.78e-15. Producer 21.2 s
and auditor 19.1 s. Both exact E008 derived TRAIN passes closed.
No protected, raw, image, historical or outside access.
[Protocol](../experiments/E1864_LOCAL_FUSION_DONORS_PROTOCOL.md)
and closure.
