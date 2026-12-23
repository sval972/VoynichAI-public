# E2098 — Direct longer sign history beats the two short-profile models

## In plain language

We tested whether a model needs to follow two successive
signs within a word, or whether one sign is enough if the
model can choose between two spelling styles. One version
draws a new style for every word. The other carries the
style across a page and can learn it from earlier words.
All four models assign the same chances to word length,
opening q, ending y and whether a word was seen during fit.

Looking two signs back beats both style models in both
transcriptions, including on unfamiliar words. Redrawing
a style for every word helps compared with the basic
one-sign model on all words. Carrying that one style across
a page does worse than redrawing it. All four still predict
too few exact repeats or one-sign variants. The successful
context is a property of these spelling forecasts. Its
historical cause and relation to meaning remain open.
Next measure how a documented same-width abbreviation
intervention changes the same extra-context score in
a readable historical edition.

## Complete-word prediction

**DIRECT_CONTEXT_ADVANTAGE**. Separate physical folds hold
1,300/2,557 unfamiliar words and all 5,000/12,676 scored
words in 43/45 physical groups. Two fitted literal
first-order components share parameters and weights
across PAGE and REDRAW. All components and the two local
models have exactly the same shape distribution at every
history. Shapes alone cannot tell PAGE which style it has.
Prior weight pairs remain positive. The range of individual
prior weights across roles and folds is .334–.666 in ZL
and .338–.662 in IT. No held class labels or widths enter
the forecast. The prior fit uses raw spelling before
projection, with two fixed starts and twelve refits.
A different number of styles or a conditional fit remains
untested. The two fitted profiles do not replace direct
longer context at this controlled information budget.

Equal physical-group bits per word, with 2,000 paired
ranges and all deletions. The only difference between the
two latent laws at the first opportunity is arithmetic
roundoff. They give the same mathematical probability.

### All words

| Contrast | ZL | IT |
| --- | --- | --- |
| Local two − local one | +0.65117 [+0.56497, +0.73568] POSITIVE | +0.74828 [+0.67329, +0.82726] POSITIVE |
| Redraw − local one | +0.13874 [+0.07502, +0.20671] POSITIVE | +0.14045 [+0.08562, +0.19205] POSITIVE |
| Page − local one | −0.02322 [−0.20387, +0.15716] OPEN | −0.29980 [−0.48366, −0.12391] NEGATIVE |
| Redraw − local two | −0.51243 [−0.59378, −0.42702] NEGATIVE | −0.60783 [−0.67939, −0.53932] NEGATIVE |
| Page − local two | −0.67439 [−0.82698, −0.52830] NEGATIVE | −1.04808 [−1.19856, −0.89050] NEGATIVE |
| Page − redraw | −0.16196 [−0.31626, −0.00629] NEGATIVE | −0.44025 [−0.60959, −0.28213] NEGATIVE |

### Realized unfamiliar words

| Contrast | ZL | IT |
| --- | --- | --- |
| Local two − local one | +0.85946 [+0.67698, +1.03995] POSITIVE | +1.17599 [+1.00440, +1.35159] POSITIVE |
| Redraw − local one | +0.08186 [−0.08310, +0.22797] OPEN | +0.06138 [−0.05149, +0.16927] OPEN |
| Page − local one | −0.19175 [−0.41823, +0.03169] OPEN | −0.46262 [−0.68199, −0.24641] NEGATIVE |
| Redraw − local two | −0.77761 [−0.98135, −0.57840] NEGATIVE | −1.11461 [−1.29453, −0.94052] NEGATIVE |
| Page − local two | −1.05121 [−1.26217, −0.83772] NEGATIVE | −1.63861 [−1.88118, −1.38567] NEGATIVE |
| Page − redraw | −0.27360 [−0.46257, −0.08185] NEGATIVE | −0.52400 [−0.71680, −0.32386] NEGATIVE |

## Absolute recurrence and unfamiliarity

All row-support criteria pass. The actual predecessor
anchors and the fitted stock define the candidate events.
These are causal predictions conditional on the complete
earlier role-specific history. Exact echo panels have
identical target opportunities at both lags.

| View and event | Opportunities | Observed % | Local one % | Local two % | Redraw % | Page % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ZL adjacent repeat | 4,310 | 1.643 | 0.329 | 0.375 | 0.313 | 0.381 |
| IT adjacent repeat | 11,868 | 1.400 | 0.321 | 0.376 | 0.305 | 0.371 |
| ZL lag-three repeat | 4,310 | 1.199 | 0.295 | 0.340 | 0.281 | 0.340 |
| IT lag-three repeat | 11,868 | 1.031 | 0.326 | 0.383 | 0.309 | 0.373 |
| ZL known one-sign variant | 3,519 | 2.227 | 0.915 | 0.955 | 0.905 | 0.955 |
| IT known one-sign variant | 9,898 | 2.433 | 0.910 | 0.958 | 0.882 | 0.961 |
| ZL unfamiliar | 5,000 | 29.525 | 29.472 | 29.472 | 29.472 | 29.472 |
| IT unfamiliar | 12,676 | 22.955 | 21.769 | 21.769 | 21.769 | 21.769 |

Each model predicts too few exact repeats at both lags
and too few known single-sign variants in each witness.
There are 52/151 eligible variants across 23/34 groups.
The common unfamiliar mass meets equivalence in both.
The held counts and fitting stocks differ from the preceding
three-fold E2097 design. Better complete spelling does not
supply an unrestricted model of manuscript sequence.
The correlated adaptive TRAIN views establish no language,
intended reading or independently certified intermediate
breakthrough.

## Verification and closure

Freeze `309e2a3faf0dfa6bbaa4da0250445c80eaa2990f`. Producer SHA256
`669bfd731f49ef77c005e40e230fb510966d8bdf586ac2efc9bac17bfc52724e`. Both phases agree within
1.455e−11, in the original fit objective. Verify that
all component shapes have the same support, the total
unfamiliar budget includes longer unseen words, each
group is held once, and scores and effects reconstruct
from the current outputs. Producer 26.167 s, auditor
32.810 s, both under 142 MiB. 932,392 decoded result bytes.
The original invented fixture had a pair already
explained by a one-sign law. The first full invented
producer ran, then a missing result-receipt import
prevented its auditor. The exact source-free partials
remain. The final planted, log-weight recovery and both
full-volume rehearsal paths passed before manuscript
access. Both exact strict TRAIN passes close. No
earlier result body, annotation body, raw source,
image, external or protected access.

[Protocol](../experiments/E2098_LATENT_OR_LOCAL_CONTEXT_PROTOCOL.md) |
Closure
