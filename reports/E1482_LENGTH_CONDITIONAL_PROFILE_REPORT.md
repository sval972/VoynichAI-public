# E1482 — The profile advantage remains after supplying word lengths

5 November 2026, cycle 81 block 4. Freeze `cb0eb1cc55`.
RESIDUAL_PROFILE_ADVANTAGE, independent AUDIT_PASS.

## Plain-language account

We asked whether the shared-profile model predicted better merely
because words on a line tend to have related lengths. We gave each
rival every word length in advance and calculated its properly
normalized prediction of the remaining spelling. The profiles,
copying rule, fitting leaves and original observations stayed fixed.

The profile still predicted better than the sparse pair in both
transcriptions. Its remaining gain was .1082 ZL and .1255 IT bits
per word, with positive resampling ranges. The length-pattern
contribution to the original profile-versus-pair contrast was
about +.0005 and −.0005 bits per word. Almost all of that contrast
therefore survives this length control.

This supports additional spelling information under the current
profile law. The supplied whole length vector can help infer a
profile before any word is scored, and that conditioning is part
of the experiment. It leaves the historical cause, physical units
and meaning open. The material is extensively reused TRAIN with
related transcriptions. E1480's generator failures remain, and no
intermediate-breakthrough standard is met.

The next comparison can ask whether one direct copying pair adds
productive information after a profile is already shared. That
would distinguish residual copying from resemblance accounted for
by coherent spelling, with the prior kernel held fixed.

## Exact score accounting

Equal-group bits per original tail word, with paired 95%
descriptive group-resampling ranges. For each line the full score
difference equals the length-vector difference plus the conditional
spelling difference.

| PROFILE−PAIR component | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Original full-word gain | +.108638 [+.050152, +.164709] | +.124954 [+.080570, +.168105] |
| Length-vector gain | +.000483 [−.007825, +.007205] | −.000537 [−.005460, +.003522] |
| Conditional spelling gain | +.108155 [+.048049, +.166090] | +.125491 [+.080821, +.169756] |

Both conditional gains exceed the registered .01 margin with
positive lower endpoints. PROFILE also beats IID conditionally,
meeting the complete primary criterion.

| Conditional contrast, ALL | ZL EVA | IT EVA |
| --- | ---: | ---: |
| PROFILE−IID | +.121558 [+.070339, +.173762] | +.133440 [+.091035, +.176770] |
| PAIR−IID | +.013403 [−.006752, +.036378] | +.007949 [−.004765, +.021436] |

The original unconditional means reproduce E1480 at the frozen
tolerance. Resampling seeds differ from that original study, so
these ranges are the current paired summaries. The length gains
for PROFILE−IID were +.007798/+.005517 and for PAIR−IID
+.007315/+.006054. Both rivals receive useful length-pattern
information, with little net length advantage between them.

## Secondary unfamiliar-word results

Novelty remains absence from the other-fold fitting tails and is
classified after scoring. These are increments of the complete
conditional laws, reported in the original NOVEL subset.

| Conditional contrast, NOVEL | ZL EVA | IT EVA |
| --- | ---: | ---: |
| PROFILE−PAIR | +.103573 [+.043489, +.166650] | +.084176 [+.003647, +.156219] |
| PROFILE−IID | +.087821 [+.036942, +.141942] | +.066355 [−.005297, +.131785] |
| PAIR−IID | −.015752 [−.048212, +.017900] | −.017821 [−.039847, +.006442] |

The profile-versus-pair ranges stay positive. IT's PROFILE−IID
range includes zero. The secondary result therefore does not
establish a joint unfamiliar-word gain over both alternatives.
No length-likelihood component is assigned to this spelling-
dependent subset and it supplies no separately normalized law.

## Verification and limits

All 2,257 original lines, 17,676 words, 3,857 unfamiliar words and
43/45 physical groups remain. Both support gates passed before
fitting either witness. Six new derived TRAIN input passes are
verified and closed. Producer took 16.16 seconds and auditor
27.16 seconds, with ten completed-fold progress records per phase.

Array propagation and a scalar forward calculation independently
computed all component length probabilities through 64. Continuing
mass beyond that range is preserved. Complete conditional laws
and their prefixes were checked by finite enumeration before data.
Every line's decomposition and the equal-group score accounting
reconcile at the registered tolerances.

The reused result comparator gives fields nested under fitting
records its fit-parameter tolerance. A separate closure check
compared every length probability and surviving mass at 1e−12.
The maximum difference was 1.39e−16. This check also verified all
mass-conservation identities and optimum certificates, without
another source pass or native phase execution.

Word-length conditioning changes the conditional marginals and
provides future lengths. Both rivals are evaluated under that
explicit observation. The result concerns conditional spelling
prediction under these fixed models, with source and measurement
uncertainty and the original generator failures retained.

[Protocol](../experiments/E1482_LENGTH_CONDITIONAL_PROFILE_PROTOCOL.md) · Closure
