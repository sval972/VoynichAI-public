# E1495 — Complete normal structure improves overall scores, hurts unfamiliar words

5 November2026, cycle84block5. **UNRESOLVED, AUDIT_PASS.**
Native freeze8691275ec32ae1d72cc83291d95a03607cf1f7e6 preceded all TRAIN access.

## Plain-language explanation

**Question.** Does the complete source-defined word structure improve the existing
productive spelling model, rather than merely describe familiar words?

**Approach.** Compile the complete normal-word structure into a finite acceptor.
Condition the existing spelling laws on acceptance, with a TRAIN-fitted escape
distribution that retains every uncovered word. Published frequencies and
exception word lists remain excluded. Compare the shared-profile grammar model,
the original shared spelling model, and independent grammar words.

**Finding.** The grammar improves overall prediction by .0734ZL/.0396ITbits per
word, with positive ranges. It worsens unfamiliar-word prediction by .0924/.1260,
with wholly negative ranges. No model wins the full frozen criterion. Generated
grammar coverage is much closer to observed coverage, but repetitions and
one-sign variants remain too scarce. All three generators fail jointly.

**Why it matters.** Complete admissibility has predictive value for the observed
word mixture but is too restrictive for this unfamiliar-word forecast. This
does not support replacing the productive baseline with the tested grammar
mixture. It is not a rejection of every weighting, grammar, language or historical
mechanism; no source-rule or escape-strength repair follows.

**Limits.** The source structure was externally manuscript-fitted prior art.
This is its count-free conditional normal-word structure, not the original
stochastic model. Only a rendered rule witness was obtained. Adaptive TRAIN,
related transcriptions, supplied word counts and conditional transcription
units remain. No sound, meaning, language or certified intermediate breakthrough.

**Next step.** Separate alphabet restriction from full word-combination rules.
Both suppress unsupported outputs. A fixed source-alphabet-only control with
the same escape estimator and latent prior can determine whether combinatorial
rules add anything beyond that simpler restriction. No protected transport of
this unresolved model is justified.

## Complete primary contrasts

Equal physical-group bits per original tail word; 2,000 paired fixed-fit group
resamples. GIID independently draws from GRAMMAR's same single-word marginal.

| View / stratum | GRAMMAR−BASE | GRAMMAR−GIID | BASE−GIID |
| --- | ---: | ---: | ---: |
| ZL ALL | .073365 [.051359,.094457] | .129442 [.075899,.180487] | .056078 [.004144,.110221] |
| IT ALL | .039574 [.028163,.050677] | .139298 [.093785,.185086] | .099725 [.057150,.145944] |
| ZL NOVEL | −.092405 [−.151643,−.036086] | .098870 [.050533,.147894] | .191276 [.119748,.265685] |
| IT NOVEL | −.126000 [−.160091,−.091254] | .063145 [−.001083,.125938] | .189145 [.113342,.261089] |

GRAMMAR−BASE has5/43ZL and8/45IT negative ALL groups,31/43 and40/45 negative
NOVEL groups. Every original2,257line,17,676tail word and3,857novel word remains.
No uncovered word deletion, favorable subset or changed threshold.

## Generative comparison

Rates are equal-group means per1,000tail pairs for repeats/variants and per1,000
words for grammar acceptance. All39cohorts retained; no replacements.

| View / law | Repeat | One-sign variant | Grammar acceptance |
| --- | ---: | ---: | ---: |
| ZL observed | 9.276 | 19.655 | 959.652 |
| ZL BASE | 6.320 | 11.165 | 868.529 |
| ZL GRAMMAR | 7.745 | 12.586 | 958.924 |
| ZL GIID | 5.719 | 11.385 | 958.006 |
| IT observed | 9.843 | 17.847 | 950.875 |
| IT BASE | 5.872 | 11.454 | 884.589 |
| IT GRAMMAR | 6.853 | 12.254 | 948.512 |
| IT GIID | 5.428 | 10.854 | 948.772 |

No law passes the joint envelope/practical-margin criterion. Correct coverage
alone does not supply the missing word-pair behavior or demonstrate meaning.

## Correctness, original failure and exact closure

Source graph compilation used3,296NFAstates and733DFAstates. The finite distinct
word count equals143124560075240085012source derivations including epsilon,
verifying unambiguous structure. Baseline word laws give epsilon zero mass.
Ambiguous toy grammars are deduplicated correctly; all surface probabilities
are charged once. Maximum structural length48 is preserved.

Initial compiler launch failed before any source-read marker because its import
path was absent. That launch/old freeze was retained; the import-only correction
and preflight were committed before the sole owned-structure read. No source
pass was repeated or cap increased. Native scientific freeze remained valid.

Owned exact controls cover finite languages, normalized weighted acceptance,
forward/backward mass, conditional sampling and escape likelihood interior/
boundary optima. The native strict audit maximum is8.22e−14. Independent
probability fits, direct prefix products, integer counts and234cohort hashes
agree. Complete word densities include changed single-word marginals.

Producer63.35s/auditor75.03s, localCPU, archives under2MB uncompressed. Six new
derived TRAIN passes and two owned DFA configuration reads consumed/closed.
No protected, raw/image, external/cached source body or old native phase access.
