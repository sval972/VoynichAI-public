# E1511 — actual initial spelling does not supply a useful within-page cue

**UNRESOLVED, AUDIT_PASS.** Freeze48f8dd15e3c0dd461624fd29cf36689984eee853.

## Plain-language explanation

**Question.** Does the actual first word's internal spelling help link it to its
own line's remaining words, beyond its shape and the words on the same page?
**Approach.** Use the earlier frozen spelling profiles, with no refitting.
Compare the actual and swapped first-word assignments for every pair of lines
on each page. One model uses the full initial spelling; another uses length,
first character and last two characters; a third leaves initial and tail styles
uncoupled. All give the initial word the same overall probability.
**Finding.** Full-spelling coupling is worse than independence in both views.
The three-way result remains unresolved because the shape-only contrast in ZL
is too uncertain for an independent-model winner. No useful initial cue qualifies.
**Limitations.** Frozen profiles were estimated on noninitial words. A failure
here could be a special initial-word role or a general lack of useful within-page
line-style variation. It proves neither random text nor absence of header meaning.
These are overlapping conditional assignment tasks, not a full-page likelihood.
**Next.** A matched noninitial cue control can distinguish those two explanations.
Do not tune initial-word features, concentration, prefix length or subsets.

## Frozen contrasts

Equal-group COMPOSITE bits per ORIGINAL noninitial tail word,95% group ranges:

|Contrast|ZL_EVA|IT_EVA|
|---|---:|---:|
|FULL − FEATURE|−.014724 [−.033264,.002062]|−.036977 [−.062930,−.012591]|
|FULL − INDEPENDENT|−.030950 [−.058668,−.006806]|−.071047 [−.121132,−.029728]|
|FEATURE − INDEPENDENT|−.016226 [−.035152,.000343]|−.034069 [−.065275,−.009642]|

FULL loses to INDEPENDENT by>.01 with negative upper95% in BOTH views, a bounded
registered contrast. An overall INDEPENDENT winner additionally required the
FEATURE contrast to qualify in both; ZL crosses0. Preserve UNRESOLVED.

All682/1575lines,5,000/12,676tailwords,43/45groups kept. Nondegenerate initial
assignments4,423/24,152pairs across42/44groups exceed the100pair/20group gate.
All identical-header pairs and groups with no assignment comparison remain
zero contributions under the original-tailword denominator. Full pair counts,
posterior/logmass tables and source identities are in the archived outputs.

## Verification, information supplied and boundaries

Producer12.41s/auditor24.95s, fullresult maxdelta1.17e-12 below frozen1e-9.
Exact feature masses sum every internal word path at the supplied length;
independent scalar predecessor sums agree with vectorized forward updates.
Source-free enumeration and rare length64 endpoint checks pass. All three
initial+tail laws normalize with common initial marginalQ; style is integrated
before each two-assignment normalizer. No empirical initial-cue mapping fitted.

Six new E1165TRAIN/owned E1500container passes closed. No annotation, protected,
raw transcription, image, sourcepage or external reading. Common/class count
digests, priors, original tail identities and literal uncertainty are unchanged.
Actual MSinitial words were already decoded in frames and have older E1138/
E1416exposure, never first-use or pristine data. Their use as the observed cue
is distinct from E1501's first SCORED tail word. No old native/verifier rerun.

Every within-page pair fixes the tails and the page's initial-word bag. Slot
length/edge vectors can change when initials swap; FEATURE is an explicit
probabilistic control, not a claim those vectors are invariant. Page common
style alone cannot choose an assignment of the fixed bag. Line-specific shape,
position, writing procedure or a mismatched initial emission law remain possible.
Pair dependence is retained by physical-group bootstrap. Related adaptive TRAIN
views are not independent confirmation.

No language, semantic header, historical selector, reading direction, decipherment
or certified intermediate breakthrough. E1416/E1138/E1438 and E179–188 prior
failures/closures were checked prospectively; ordinary cache/randomrow candidates
were rejected rather than renamed or accelerated.
