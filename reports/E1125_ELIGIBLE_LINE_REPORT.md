# E1125 — Full-line advantage survives the common selection rule

31October2026. CONT_RETAINS_ELIGIBLE_ADVANTAGE; independent bounded absorbing
audit PASS. Same two frozen laws, no refit or new source. Adaptive TRAIN only.

## Plain-language explanation

**Question.** Was the continuous model's complete-line advantage mainly due to
putting more probability on the kinds of lines selected for this study?

**Approach.** The selected records require at least three words. Calculate the
probability each frozen model assigns to that common eligibility event, then
condition both complete-line laws on it. The actual number of words, glyphs,
lengths and first word are still predicted. Keep all original training lines,
physical-group folds and separate transcriptions. An independent calculation
tracks success, stopping and the remaining uncomputed probability mass.

**Finding.** Adjustment reduces the continuous model's advantage by only about
.00078/.00051bits per glyph. Its remaining advantage is .03419/.03845bits per
glyph, above the frozen.01margin with positive fixed ranges in both witnesses.
The simple three-word selection threshold does not explain most of E1124's gain.

**Why it matters.** The continuous process remains the stronger of these two
complete-line benchmarks within this common selected population. Free-generation
studies can use that explicit selection rule rather than observed word slots.

**Limitations.** This checks one recorded selection event, not every manuscript
selection bias, uncertain transcription or representational choice. Related
witnesses and adaptively reused training groups are not fresh confirmation.
The models differ in beginning/end/context tying, so this does not identify a
unique cause. No language, meaning, history or certified intermediate breakthrough
is established. This comparison does not demonstrate free-generation adequacy.

**Next step.** A bounded free-line generation comparison should now test repetition
with this common eligibility event explicit, while generating the actual word
counts, glyph lengths and first words. Preserve all rejected short lines and
censored attempts honestly. No new model, seed selection or protected access.

## Frozen evidence and equations

[Protocol](../experiments/E1125_ELIGIBLE_LINE_PROTOCOL.md),
[registration](../data/metadata/E1125_preregistration.json),
code freeze.
E1124model/score records and E1122derived TRAIN identities only;2257lines,
682ZL/1575IT in43/45physical groups, originalfivefolds. All actual wordcounts≥3.
No native target excluded, raw transcription/image/body reopening, VAL, FINAL or
providerTEST. Original full-line scores remain unchanged, not backfilled.

E={at least two SPACE events}. RESET's exact geometric mass=(1-rho)^2. CONT's
event mass follows a675state transient solve over rendered two-symbol contexts.
All valid-space restrictions/EOS/first-glyph parameters are unchanged. Qualification
checks exact rational small-state equations; native independent audit propagates
SPACEcounts0/1 until success or EOS, keeping a surviving-mass bracket. It does
not import the new production solve or scoring functions.

For eligible targets, loss_conditional=oldfull_loss+log2P(E). Thus conditional
gain=oldfull_gain+[log2P_RESET(E)-log2P_CONT(E)]. All scores below divide by original
glyphs within group, then average groups equally.2000paired fixed-score whole-group
draws/view, seed1125, same draws for all components. Ranges omit refitting/adaptive
history uncertainty. E1124used another seed; its unchanged point fullgains match,
but its previously published ranges are not replaced by this new draw sequence.

| Witness | Original full gain | Selection correction | Adjusted gain and fixed range | Pooled adjusted gain |
| --- | ---: | ---: | ---: | ---: |
| ZL | .034973 | -.000781 | .034192[.021764,.045148] | .049693 |
| IT | .038968 | -.000514 | .038454[.028645,.047108] | .056988 |

Both adjusted points>.01/lower>0, hence the frozen CONT result.5groups per witness
have negative adjusted gain; all retained. Adjusted equal-group losses RESET→CONT
2.497912→2.463720ZL/2.534016→2.495562ITbits/glyph. CONTeligibility masses across
folds .783886–.803373; fold0RESET→CONT .770410→.785487ZL/.790348→.801903IT.
These differences are small enough not to explain the observed full-score gain.
Unadjusted E1124mask/count predictions are not conditional forecasts here and
are NOT reused as new joint acceptance checks.

## Verification, resources and closure

Six source-free scientific checks pass before native normalizers: exact rational
vs dense/absorbing event, frozen row normalization/support, geometric selection
identity, score signs/support refusal, group/fold isolation, paired conservation
and symmetric decisions. Independent native audit verifies10normalizers,
2257source/score identities and4000paired draws. Dense vs absorbing maximum event
difference3.942e-14; lognormalizer7.178e-14; gain8.527e-14bits. Absorption takes
71–74steps; surviving mass≤9.916e-14, mass residual≤4.441e-16. Mathematical tail
bracketing is subject to floating-point arithmetic; conservation is checked, not
claimed as an exact interval-arithmetic certificate. No post-native tolerance,
support, row or source repair. Old seals unchanged.

Production59.40s, independent audit12.75s, about1.52MB before final documentation.
Latest measured weekly allowance1%used/99%remaining, secondarynull. No reset,
cloud, push, contact or publication. Exact parameter-free diagnostic CLOSED;
continue Goal with free-generation recurrence. No certified novelty/breakthrough.
