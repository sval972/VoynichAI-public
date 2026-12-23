# E2190. Learned shape transitions help while whole-word pair counts add little

## Plain-language summary

A comparison that knows the actual neighboring words can
explain many observed returns, but a useful model must learn
those relationships from other pages. We compared three full
word forecasts. One generates a fresh spelling. Another
learns transitions between word shapes, then draws a spelling
of that shape. The third uses the same shape forecast and
also learns which complete spelling follows an earlier
complete word.

The shape transition model predicted complete held words
better than the fresh model in both transcriptions. The
extra whole-word counts gave a small loss in ZL and a
small gain in IT, both within the comparison margin.
Both dependent models still predicted too few repeated
spellings, including returns after one different shape.
This separates learnable shape transitions from the stronger
word-pair explanation in this fitted comparison. Next execute
the user's exact authorized correction to the uncertain
spacing test.

## Complete forecasts

All laws learn the same positive spelling Q from three
folds. A fourth calibrates a shared shape smoothing strength
and a lexical smoothing strength on a fixed seven-element
menu, and the fifth is held. SHAPE and LEXICAL predict
identical entire shape sequences at every lag. LEXICAL
can change spelling choice inside each forecast shape using
empirical whole-word transition counts from fitting pages.
Unfamiliar targets always remain possible under Q.

Equal physical-group bits per original complete held word,
2,000 fixed paired ranges and .02-bit/deletion margin.

| View and cohort | Words / groups | Lexical over shape | Shape over fresh | Lexical over fresh |
| --- | ---: | --- | --- | --- |
| ZL full | 5,000 / 43 | −.004 [−.007, −.002], equivalent | +.059 [.033, .086], positive | +.055 [.027, .084], positive |
| IT full | 12,676 / 45 | +.002 [−.0004, .004], equivalent | +.091 [.068, .114], positive | +.093 [.071, .115], positive |
| ZL unfamiliar | 1,452 / 43 | −.011 [−.016, −.007], equivalent | +.017 [−.048, .074], open | +.006 [−.066, .063], open |
| IT unfamiliar | 2,877 / 45 | −.008 [−.012, −.005], equivalent | +.088 [.047, .137], positive | +.080 [.037, .131], positive |

The lexical penalty on unfamiliar words follows from using
known empirical targets within each shape, with the same
baseline spelling law. It remains smaller than the frozen
.02-bit noninferiority limit here. The same-model equality
on unseen preceding spellings holds exactly. On previously
seen predecessors the lexical difference is −.011 in ZL
and +.003 in IT, both equivalent at the margin.

Calibrated shape strengths are 16 to 256 in both views.
Lexical strengths are 16 to infinity in ZL and 64 to
1,024 in IT. One ZL calibration chooses the fresh
within-shape endpoint. Every original calibration support
gate passes. No held outcome changes the fits or menu.

## Absolute recurrence checks

The conditional two-step prediction gives the actual anchor,
intervening shape and returned shape. It sums possible
intervening spellings and does not receive the actual
middle spelling. The union includes exact or one-sign
fitting-known targets and excludes other unseen variants.
Effects are observed-minus-predicted equal-group proportions.

| View and event | Windows | Observed | Shape expected | Lexical expected | Lexical excess per 1,000 |
| --- | ---: | ---: | ---: | ---: | --- |
| ZL adjacent exact | 4,741 | 69 | 27.418 | 28.184 | +12.905, positive |
| IT adjacent exact | 12,388 | 151 | 69.710 | 70.913 | +9.031, positive |
| ZL interrupted exact | 4,514 | 44 | 23.851 | 24.067 | +8.536, positive |
| IT interrupted exact | 12,121 | 129 | 64.208 | 64.319 | +7.737, positive |
| ZL interrupted union | 4,514 | 106 | 65.021 | 65.509 | +10.713, positive |
| IT interrupted union | 12,121 | 291 | 187.987 | 188.230 | +10.107, positive |

The return opportunities are the original 315/936. Each
assessed residual exceeds its fixed material margin with a
positive group range and robust deletion. The small changes
in these expected counts leave joint adequacy unmet. These
are finite learned word-pair rules with shared shape
dynamics, rather than the arbitrary supplied first-order
pair counts in E2185. A stronger different lexical law
remains possible. The source, roles, fixed-fit uncertainty
and adaptive TRAIN exposure delimit every conclusion.
No language, reading or certified intermediate breakthrough.

## Verification and closure

Classify OPEN_OR_MIXED, both precise strict E008 passes
consumed and closed. The maximum audit delta is
1.819 × 10⁻¹². Native producer and auditor took 29.071
and 26.685 seconds, each under 160 MiB. Both complete
invented phases, 320 exact finite normalized kernels and
two-step products, independent score/choice/group
verification and 84 regressions pass. No protected input,
raw source, outside acquisition or native retry.

[Protocol](../experiments/E2190_LEARNED_LEXICAL_TRANSITIONS_PROTOCOL.md) ·
Closure
