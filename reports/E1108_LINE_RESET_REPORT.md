# E1108 — Junction continuation across transcribed lines remains inconclusive

26 October 2026. Source/count/Fraction audit PASS; frozen scientific outcome
**INCONCLUSIVE**. The within-line positive check passes in all four views.
No reset mechanism, language, reading or physical writing sequence is established.

## Plain-language explanation

**Question.** Does the familiar relationship between one word's ending and the
next word's beginning continue when the next word starts a new line?

**Approach.** Use only consecutively numbered eligible training lines on the
same page. Exclude marked paragraph breaks and never bridge a missing or
uncertain line. Learn the within-line relationship on other folios, then
transfer its strength across a line break while allowing a different overall
frequency at line beginnings. Compare that prediction with a line-reset model.

**Finding.** The transferred rule improves within-line prediction but worsens
cross-line prediction in every view. The uncertainty ranges still cross zero,
so the registered test cannot decisively favor a line reset.

**Why it matters.** A model cannot assume that an ordinary word junction and a
line boundary behave identically. This fixed continuation law gets no support
here, while the strength of the distinction remains uncertain.

**Limitations.** The smaller transcription contributes only226cross-line cases.
Line order comes from transcription metadata; physical/temporal writing order
was not verified. Line-specific vocabulary, layout, smoothing and sampling can
affect transfer. These reused TRAIN views are related, not independent replication.

**Next step.** Close the transfer grid. Ask what creates the within-line relation:
is q a variable prefix conditioned on the preceding ending, or is the association
explained by which complete word forms occur? Match exact stripped bases and
page/position roles to distinguish those explicit string-level mechanisms.

## Frozen models and complete main outcomes

[Protocol](../experiments/E1108_LINE_RESET_PROTOCOL.md). RESET uses cross-line
q frequency given supplied capped word lengths. CONTINUE transports the
within-line y/q conditional odds shift, recalibrated to that cross-line base
rate. ADAPT separately learns a cross-line y/q shift as a diagnostic. Five
E005 physical-group folds remain unchanged. q/y are literal EVA units;
corresponding supplied STA units are D1/A2. No sign meaning is assigned.

| View | Cross-line cases / groups | Within-line gain | CONTINUE over RESET | 95% group bootstrap range | ADAPT over RESET |
| --- | --- | ---: | ---: | --- | ---: |
| ZL EVA | 226 / 35 | 0.025321 | -0.020249 | [-0.062335, 0.019404] | -0.004468 |
| ZL STA | 226 / 35 | 0.025717 | -0.017434 | [-0.058622, 0.020485] | -0.004624 |
| IT EVA | 1213 / 43 | 0.033079 | -0.034700 | [-0.075413, 0.000133] | -0.001255 |
| IT STA | 1213 / 43 | 0.031298 | -0.029225 | [-0.065894, 0.002772] | -0.001260 |

Bits per binary q-event, equal physical-group weighting; positive means better.
The frozen reset-preference criterion requires gain<-0.01 and upper bound<0
in all four views. Every gain meets the margin, **none** meets the upper-bound
requirement. Continuation likewise fails its opposite criterion. This is not
changed to a pass by pooled weighting or rounding IT EVA's0.000133to zero.

Cross-line pooled CONTINUE gains are -0.033705/-0.031050/-0.030295/-0.025832.
ADAPT gains are weak/mixed under pooled weighting; it supplies no replacement
success. All folds, negative/positive groups, unseen context counts, rates and
secondary CONTINUE-versus-ADAPT contrasts remain in the complete
summary. ZL y/q/yq counts are89/26/10 of226;
IT459/167/69 of1213, identical binary event counts across representations.
These raw rates do not adjust for page/layout and are not a causal estimate.

## Source and scientific checks

Readiness passes: >=100consecutive transitions and>=10groups in each witness.
Within-line populations are5000ZL/12676IT. Original E030 strict exclusions,
source hashes, original source-line offsets and consecutive numeric loci remain.
No available-next-line shortcut, page/witness joining or paragraph bridging.
"No eligible consecutive next" includes natural page endings and omitted lines;
it is not a new diagnosis of missing manuscript text.

Nine source-free tests pass: numeric order, gaps/pages/paragraphs, duplicate and
source-order refusal, fixed STA units, exact/unseen/extreme probabilities,
baseline-rate odds recalibration and continuing/reset controls. The independent
auditor imports no production module. It rebuilds38230boundary identities,
829fitted context rows and114690exact target probabilities/binary normalizations,
then checks48000bootstrap contrast draws and all group/fold/support results.
Every recorded Fraction agrees exactly. [Audit](../results/E1108/v1/audit.json).

Production6.11seconds/audit5.16seconds. All source/code bindings pass; compact
snapshots, exact fractions, eligibility and exposure ledgers are preserved.
No new source/image/raw corpus, holdout, cloud, installation, cap extension,
retry, contact or reset. The negative point estimates suggest a direction;
the frozen inferential outcome stays inconclusive. Fixed grid CLOSED.
