# E843 — Uniform-model approximation verified; input specification matters more

19October2026. Registration `5eb564a93`; qualified code/precision freeze committed
at `2f2d71b0a` before the actual14case grid. Original protocols/results unchanged.

## Plain-language explanation

The paper estimates how often eight consecutive word initials would be identical
in a simplified random model. It explicitly calls its overlapping-window formula
an approximation. We checked that calculation under its own uniform assumptions
using two different methods, with exhaustive small cases to qualify the software.

The approximation works well in the registered cases: its largest relative error
is about4.00% for26letters and2.17% for47letters. All six printed examples agree
with the paper's approximate expression under the declared rounding interpretation.
This supports the narrow arithmetic claim; it supplies no manuscript reading.

The paper changes from47letters in one assumption statement to26in its next
formula. Keeping both specifications changes the model probability by about
62–63times, a larger effect than this approximation error. We have not chosen
either as the manuscript alphabet. Its nonuniform French model remains unreplicated
within the read scope because the full frequency vector was not located.

The next scientific question concerns model adequacy: do genuine-language word
initials behave like this reference model, and what would the manuscript's units
have to preserve for the comparison to apply? First audit admissible reference-
source roles and previous run-test history before registering an authentic-text
control of the paper's Assumption12. No native data or closed grid is reopened.
Correct arithmetic alone cannot exclude encoded language, establish a pastiche,
identify a key or translate words.

## Model and independently checked result

The frozen event is at least one identical-symbol run of length>=8 in one
continuous stream of n opaque symbols, each iid uniform over m supplied symbols.
Longer runs qualify; their matching windows overlap. This is the any-letter
event, distinct from the source's earlier specified-letter problem. There are no
sentence-boundary resets. Neither stream boundaries nor symbol identities are
accepted as manuscript facts.40,000is a supplied scenario length, not a newly
measured corpus statistic.

The actual grid has m26/47 and n8,20,100,1000,10000,40000,50000. An absorbing
current-run-state calculation gives point values at100digits. A separate first-
hit recurrence gives outward-rounded90digit event bounds. Exact-rational binomial
and exponential series independently bound the paper and Poisson expressions.
All point values lie in their independently reconstructed enclosures, whose
absolute widths meet the preregistered1e-70limit. Expected matching-window counts
are kept separate from occurrence probabilities.

Rounded displays of the verified model probabilities follow. Original points,
90digit enclosures and exact rational comparison certificates remain authoritative.

| Stream length n | Model probability, m26 | Model probability, m47 |
| ---: | ---: | ---: |
| 8 | 1.245049345e-10 | 1.973853856e-12 |
| 20 | 1.561100333e-9 | 2.515613744e-11 |
| 100 | 1.113840294e-8 | 1.797046947e-10 |
| 1,000 | 1.188830509e-7 | 1.918375962e-9 |
| 10,000 | 1.196328892e-6 | 1.930508847e-8 |
| 40,000 | 4.787806645e-6 | 7.726079464e-8 |
| 50,000 | 5.984963029e-6 | 9.657936262e-8 |

All preregistered predictions pass within verified precision: approximation does
not underestimate the model result, the relative-error upper bound is<=10% in
every case, specification ratio exceeds10, and all six printed values are
compatible with the declared nearest-decimal intervals. The observed maximum
relative-error bounds display as3.999904253% and2.173868505%; the specification
ratio ranges approximately61.969378–63.077078. These are descriptive displays,
not new thresholds or a percentage of decipherment. Equality for a single window
is structural; the seven lengths are related scenarios, not independent replications.

P0 `PASS_SCOPED_PROVENANCE`,369checked bindings; P1
`QUALIFIED_UNIFORM_RUN_MODEL_ONLY`; P2
`APPROXIMATION_WITHIN_PREREGISTERED_TOLERANCE_ONLY`; P3
`NO_NATIVE_LANGUAGE_OR_MECHANISM_INFERENCE`. The independent final reconstructs
all14reference cells and verifies every assessment/ratio/rounding certificate.
All actual children ended and guards were clean. The actual pipeline and final
both completed in seconds, within their frozen budgets.

## Source interpretation and limits

Published rounding was checked against the paper's approximate expression,
not against the exact overlapping-run result. Decimal half-unit intervals are
an explicit checking convention; the author's actual rounding policy is unknown.
The10%tolerance is the project's stronger preregistered check, separate from
the paper's order-of-magnitude assertion. A failure of that stronger tolerance
would not itself refute the broader assertion.

No full French frequency vector is inferred from a reported eighth moment or
one illustrative letter frequency. Nonuniform exact overlap and French replication
remain `NOT_READY_WITHIN_READ_SCOPE_FULL_VECTOR_NOT_LOCATED`, not a claim that
every appendix/external source omits inputs. Real-language correlations, manuscript
word/sentence segmentation, transcription units, first-candidate uncertainty
resolution, selected-case multiplicity and language/encoding adequacy remain
unverified. The source's Assumption12 generalization is not proved by this check.

Inputs use the dependent E842readability editions of the single-observer E841
annotations, with exact image/draft/observation provenance retained. Encoding
equality is not independent semantic or paleographic confirmation. Original
E841P1partial and all original E839/E841records/finals remain byte-unchanged.
E843does not retroactively admit the failed Unicode-bound records or re-view pages.

## Scientific correctness and numerical implementation

Before the actual grid, direct enumeration tested217questions over59,560opaque
strings: alphabet2/length0–12, alphabet3/length0–9, alphabet4/length0–7, run lengths2–8.
Both exact-integer algorithms match event counts and total matching-window counts;
intervals contain exact rational truth. The queries share strings and are not
independent experimental replications. Rare two-window inclusion-exclusion and
longer integer controls, invalid domains, unqualified-series guards and rounding
checks supplement the enumeration.

There are33core finite checks, six hand-specified reporting/certificate checks,
seven actual staged cases and three real owned-process controls. Negative cases
preserve disagreement, failure, deadline, missing completion and corrupted output.
Synthetic guards/receipts and dummy reporting probabilities are labeled; they
do not compute the actual26/47grid before freeze or claim historical source truth.

The implementation note was frozen before qualification: stored results retain
100digits; subtraction near1uses a parameter-determined internal guard precision,
134digits for both actual alphabet sizes. The absorbing-state computation uses
100digits; the reference uses90digit directed rounding and exact rational series.
No precision or grid was tuned after actual results. Eight selected executable/
stdlib fingerprints are retained, not a complete machine inventory. Algorithms
are separate but share Decimal/Python arithmetic/specification; finite exhaustive
checks are not an external proof of every imaginable extension or scientific model.

## Preservation and next scope

Protocol: `experiments/E843_UNIFORM_RARE_RUN_AUDIT_PROTOCOL.md` and its separate
precision implementation addendum. Registration/freeze:
`data/metadata/E843_preregistration.json`, `data/metadata/E843_code_freeze.json`.
Per-cell intents/results, complete producer/reference arrays and assessment:
`results/E843/v1/run/`. Independent final:
`results/E843/v1/independent_audit.json`. Display-only summary is separately
identified and does not replace rational certificates. Exhaustive truth and
negative fixtures remain in `results/E843/v1/qualification/`.

No source body/image, native/protected corpus, network, model fitting, GPU,
new environment, cloud, researcher contact, publication, push or reset occurred.
All public-paper manuscript examples and proposed interpretations remain
quarantined; no pristine or independent holdout claim. All11actual historical
P0partials, raw sources/checksums, separate witnesses, uncertainty, frozen failures,
LFS policy and old-to-new commit mapping remain intact. Structural fit is not
translation; no language, sound values, key, meanings or decipherment is established.
