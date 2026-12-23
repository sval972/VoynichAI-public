# E1480 — A persistent profile predicts better and still misses recurrence

4 November 2026, cycle 81 block 2. Freeze `575fa77771`.
PROFILE_PREDICTIVE_ONLY, independent AUDIT_PASS.

## Plain-language account

We compared two explanations for words on the same line resembling
one another. One keeps a spelling profile for the whole line.
The other can copy or edit at most one pair of words. We fitted
two profiles using existing TRAIN annotations, hid the evaluated
line's annotation, and made both explanations give every individual
word exactly the same overall probability. The difference therefore
concerns how the words occur together.

Keeping a profile predicted the recorded tails better in both
transcriptions, including spellings absent from fitting leaves.
Its advantage over the sparse pair was about .109/.125 bits per
word overall and .100/.073 on unfamiliar words. All required
resampling ranges were positive and the point gains exceeded the
frozen .01-bit margin. The separate audit reproduced the result.

The profile model still generated too few literal repeats and
single-sign variants. Its score advantage therefore favors this
dependence law within the comparison, while its joint generation
criterion fails. It remains an incomplete manuscript model.
These reused TRAIN observations and known annotations establish
no language, sound values, reading or intermediate breakthrough.

The next action is to freeze the predictive comparison for transport
to the exact previously authorized reused validation scope, retaining
the generator failure. This tests whether the discrimination carries
to other recorded groups before introducing further fitted mechanisms.

## Frozen predictive results

Equal-group bits per literal tail word, with paired 95% descriptive
group resampling ranges from 2,000 draws. The actual first word is
hidden and the original tail count is supplied.

| Stratum and contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| ALL, PROFILE−PAIR | +.108638 [+.049213, +.167652] | +.124954 [+.078827, +.169404] |
| ALL, PROFILE−IID | +.129356 [+.074055, +.184998] | +.138957 [+.094829, +.182957] |
| ALL, PAIR−IID | +.020718 [+.002717, +.041452] | +.014004 [+.002473, +.025555] |
| NOVEL, PROFILE−PAIR | +.099998 [+.042791, +.156338] | +.072720 [+.001573, +.141102] |
| NOVEL, PROFILE−IID | +.098057 [+.048181, +.149610] | +.062150 [+.001176, +.126530] |
| NOVEL, PAIR−IID | −.001940 [−.023021, +.023666] | −.010570 [−.028617, +.011490] |

Both support gates passed before any fitting or scoring in either
witness. The population retains 682/1,575 lines, 5,000/12,676 words
and 1,300/2,557 unfamiliar words across 43/45 groups. Every class
in every fitting fold passed the declared group, fold and token
requirements. Unknown or mixed query groups remain scored without
their annotation entering prediction.

The component profiles share pooled lower-order counts. Their
second-order counts use the known off-fold classes separately.
The class prior uses fitting group counts only. IID redraws a
profile for each word. PROFILE keeps it for a tail. PAIR preserves
their common mixture word marginal through the stationary kernel.
Its fitted substitution-pair weights span .0906–.1238 in ZL and
.1204–.1408 in IT, with zero separate identity weight in all fits.
The kernel itself also retains rejected edits.

## Generation failure

Equal-group rates per 1,000 tail pairs, averaged over 39 cohorts
per law. Every original supplied count and fitting assignment is
retained. Complete integer group counts and cohort hashes remain.

| Witness and law | Literal repeats | One-sign substitutions |
| --- | ---: | ---: |
| ZL observed | 9.275905 | 19.655157 |
| ZL IID | 5.011846 | 10.084016 |
| ZL PROFILE | 6.310242 | 10.852014 |
| ZL PAIR | 14.421881 | 10.536256 |
| IT observed | 9.842565 | 17.847283 |
| IT IID | 4.724543 | 9.820139 |
| IT PROFILE | 6.194154 | 10.799098 |
| IT PAIR | 12.395910 | 9.967488 |

PROFILE substitution envelopes were [8.051409,17.266996] in ZL
and [8.037656,13.652710] in IT, both below the observed rates.
Both repeat means also miss the two-event tolerance. All three
laws fail their joint generation criteria. These finite cohorts
are conditional diagnostics and do not model actual word counts
or first-word effects.

## Verification and interpretation

The audit rebuilt fitting counts by subtraction, recomputed complete
replacement probabilities and profile prefix sums, and used the
separate group resampler. All line identities, novelty decisions,
optimality certificates and 234 cohort hashes agreed. Producer took
31.95 seconds and auditor 42.47 seconds. Six new derived TRAIN
passes, including the metadata frame, are verified and closed.
Ten completed-fold progress records per phase preserve partial
recovery if needed. Owned tests verified identical word marginals,
prefix integration, held-fold annotation isolation and the protected
role barrier before source access.

The supported inference concerns a profile shared within a tail,
compared with these sparse-pair and independent laws at a common
word marginal. Currier annotations have established prior use and
inform fitting. The result does not identify their historical cause.
The new marginal differs from E1479's pooled word law, so cross-study
score differences cannot isolate the effect of adding profiles.
The comparisons in the table preserve the exact same marginal.
Related witnesses, repeated TRAIN exposure and adaptive selection
limit confirmation. The IT unfamiliar-word lower endpoints are
small and should remain visible in the transport decision.

[Protocol](../experiments/E1480_PROFILE_PAIR_PROTOCOL.md) · Closure
