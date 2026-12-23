# E1154 — The bounded renaming search selects identity and fails predictive sufficiency

31 October 2026, cycle 12 block 1. RENAMING_VERSION_INSUFFICIENT; audit PASS.

## Plain-language account

**Question.** Could one frozen spelling process account for the two styles if
we consistently renamed the glyphs in the second style?

**Approach.** Keep A as the fixed reference by its original label. Fit a B→A
glyph permutation using only frozen other-fold TRAIN event counts. Try identity
and a frequency-rank start, allowing all300single-swap moves at each step.
Finish every fit before opening any query spelling. Then predict every original
noninitial record, integrating the first word and charging word counts. Compare
the renamed process with the original two-profile model and the single A model.

**Finding.** Identity is selected in all10view-fold cells. The resulting model
is exactly the single A model on these queries, gaining zero over that control.
The original two-profile model wins the frozen comparison by .111161ZL and
.123439ITbits per observed tail glyph, with positive resampling ranges.
All20search runs converged locally within their cap. Independent audit passed.

**Why it matters.** This finite, reproducible mapping version does not replace
separate profiles. It also shows why a fitted map must earn a prediction gain
rather than merely look plausible or reach a local optimum.

**Limitations.** Two starts and single swaps do not certify the global best
permutation. Other local endpoints exist: the two starts end at different maps
in9of10cells. A failure of this version does not rule out all substitutions,
common processes, languages or historical encodings. The reference A includes
the original common GLOBAL lower-order backoff, not an isolated language model.
Most groups favor the simpler A process:26of43ZL and28of45IT have negative FULL
gain, while the remaining groups drive the positive mean. All remain in the
analysis. Adaptive TRAIN, correlated witnesses and uncertain typed units remain.
No historical alphabet, sound, key, meaning or intermediate breakthrough.

**Next step.** Close this exact reference/search/score grid without adding
starts, swaps, directions or caps. Check a different consequence that eliminates
the search: any glyph bijection preserving spaces leaves every word-length
vector unchanged. A properly marginalized length-only forecast could determine
whether persistent style dependence extends beyond glyph names. It needs a new
protocol, finite-state marginalization checks and matched-marginal rivals before
execution; no such study or positive result is registered here.

## Complete predictive results

Equal original physical-group mean bits per observed noninitial glyph. Positive
FULL gain favors separate profiles. Both witnesses pass the frozen>.005/lower>0
insufficiency criterion. All2257lines/88groups,25823ZL/63791ITobserved glyphs.

|Contrast|Witness|Mean|Fixed paired group-resampling range|Pooled|Negative groups|
|---|---|---:|---|---:|---:|
|FULL over RENAMED|ZL|.111161192|[.056643138,.163124828]|.275850032|26/43|
|FULL over RENAMED|IT|.123439186|[.069305926,.181046866]|.294312841|28/45|
|RENAMED over ONE_A|ZL|0|[0,0]|0|0/43|
|RENAMED over ONE_A|IT|0|[0,0]|0|0/45|

2000paired group draws per witness, PCG64seeds1154000/1154001, linear percentiles.
Ranges condition on fixed fits, not independent source/fit uncertainty. These
are different baselines from E1149/E1150; magnitudes are not causal components.
No direction, subset or secondary-score rescue, no target group used for fit.

## Law, search and verification

All10mappings fitted before ANY new query body read. Only frozen B c2 counts and
original A proper rows/initial law used in fitting. SPACE/START/EOS fixed;
renaming preserves K and all lengths, so original A P(K) is EXACTLY inherited.
The hidden first word is also summed bijectively; score mapped observed tail
with original unnormalized A arrival mass/ORIGINAL P(totalK). No firstword/y/
length oracle, teacher or target label. Same original class priors, group class
sharing and charged Gamma count-vector law; original excluded TRAIN fold only.

Search records20starts,125accepted swaps,145trajectory points and terminal
local-neighbor checks. Identity-start accepted0swaps in every cell; frequency
starts accepted8–17, below50cap. No native censor, extra start or optimizer
change. Local convergence is explicitly NOT global optimality or map uniqueness.

Original10qualification checks plus one final decision/path-isolation check
passed before freeze (5new checks plus6unchanged E1150 probability checks).
Qualification arrays were invented dense timing arrays, not writing models or
manuscript inputs. Forecast296.758seconds producer/183.335seconds auditor passed
750second gates. Actual production30.027844seconds; audit48.489023seconds.
Hard900seconds per phase/128MiB respected, no exception/partial/repair/rerun.

Independent LineOracle/dense-tensor contractions replayed all43500transposition
neighbor evaluations in the20recorded trajectories/terminal checks, all2257
mapped/identity densities and original FULL A/B scalar probabilities,88group
densities and4000paired draws. Source-free exhaustive small-map Fraction scores
agree with float objectives; conjugated word-count/firstword-marginal kernels
agree. Maximum native fit residual7.276e−12nats, mapped-line residual0,
group gain residual1.364e−12bits.214580Aevent factors including arrivals checked;
original B scalar densities independently recomputed too. Common orchestration,
source models and libraries are shared, not independent historical evidence.

Only frozen TRAIN parameter bundle and named E1150derived TRAIN prediction
files/manifest used; no raw corpus, original teacher/metadata, E1134frames,
images, VAL/FINAL/providerTEST, E1117partial or quarantined grammar reads.
All source versions/identities/uncertainty and old closures unchanged. This
study's source/reference/search/normalization/score grid is CLOSED; no future
test may relabel a larger search or opposite reference as its original result.
