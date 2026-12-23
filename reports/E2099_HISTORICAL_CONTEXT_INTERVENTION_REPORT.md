_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2099 — Documented expansion changes next-sign and ending evidence in opposite ways

## In plain language

We asked what happens to a whole-word spelling score
when a readable medieval edition expands an abbreviation
without changing the word's written length. We scored the
same original positions before and after each change.
The two forecasting models learned from exactly the same
other pages. One looked back one sign and the other two.

The extra sign of history helps more with complete words
after the marked expansions. The result comes from making
the end of the word easier to recognize with two signs of
history. For the next sign inside a word, the extra history
helps less after expansion. Those opposite effects show
why a stronger whole-word score cannot by itself identify
a writing convention. This is a measured result for the
selected readable edition. We will next test how far the
influence of the previous word reaches into a Voynich word.

## Frozen result

**POSITIVE** for the historical effect on the complete-word
gain. This comparison uses the exact E013 aligned
v0.9.9, CC BY-SA 4.0. It keeps 1,689 complete line
events and 25,839 original noninitial slots. Of these,
2,575 slots in 123 archived page events receive a
documented equal-codepoint-width change. The other
23,264 slots have an exact zero contrast in paired
predictions, including all retained width-changing marks
that are left written. The source census retains 59,158
accepted and 4,068 excluded records, including 15,375
length-changing and 5,900 length-preserving documented
replacements before line and position eligibility.

Equal-page-event bits per treated word. Each pair shares
the same exact length and role. The table's two level
estimates are raw order-two minus order-one log scores.
The paired change is invariant to reprojecting each
forecast onto a common width law. Ranges use 2,000 paired
page-event resamples. Decisions also apply the .02-bit
point and all-deletion margin.

| Measure | Written | Updated | Updated − written [range] | Decision |
| --- | ---: | ---: | ---: | --- |
| Complete-word context gain | +2.50315 | +3.00373 | +0.50058 [+0.42380, +0.57326] | POSITIVE |
| Next-sign part | +2.15631 | +2.02585 | −0.13046 [−0.18734, −0.07127] | NEGATIVE |
| Stop part | +0.34684 | +0.97788 | +0.63104 [+0.59193, +0.66715] | POSITIVE |

Total deletion bounds are +.48881 to +.50989 bits.
The stop contribution exceeds the total because the
next-sign shift offsets part of it. Width equality
does not equate how strongly each history predicts
a particular word ending. Stopping remains an explicit
score contribution at the same lengths. Training gives
both versions of every outside slot equal weight. The
result concerns the change in a fixed held scoring rule,
not separately refitted explanations of the two readings.

The edition and eligibility rule provide a real local
notation control. The measurement says this intervention
affects the components of a statistical signature that
also matters in Voynich forecasts. Its Unicode codepoints
are neither a shared physical alphabet nor evidence of
a shared language. The original editorial intervention,
complete-line selection and archive page events delimit
what this comparison establishes. No independent manuscript
reading, historical mechanism or certified intermediate
breakthrough follows.

## Verification and closure

Freeze `8442531dbcfc31d9e1b2e02017e6417ff34e6de7`. Producer SHA256
`9dafc62ea8b609b9d035f169d7fda134e863d9d574cba42fa1b1f2c9730343be`. Exact planted recoding symmetry, positive
and negative continuation controls, unseen Unicode support
and rational width cancellation passed. Invented reader
and audit exercised 61,008 input records. In the actual
run the auditor reconciled the source counts, subtracted
held records from fitting exactly, independently counted
transitions and rebuilt all score, stop and continuation
components. Current-output-only verification reproduced
every support and paired decision. Maximum native delta
2.842e−14. Producer 4.071 s, auditor 4.337 s, under 252 MiB,
286,182 decoded bytes. Both exact E013 passes close.
No conservative run archive, older result body, Voynich
text, raw edition, image, external or protected access.

[Protocol](../experiments/E2099_HISTORICAL_CONTEXT_INTERVENTION_PROTOCOL.md) |
Closure
