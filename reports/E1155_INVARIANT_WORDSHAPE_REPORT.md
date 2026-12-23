# E1155 — Persistent style information survives erasing glyph identities

31 October 2026, cycle 12 block 2.
PERSISTENT_RENAMING_INVARIANT_SHAPE_INFORMATION; independent audit PASS.

## Plain-language account

**Question.** Does the frozen style model gain anything from persistent word
shapes alone, or does all its useful persistence depend on which glyphs occur?

**Approach.** Erase every observed glyph identity and retain only the lengths
of noninitial space-delimited words. Sum the model probabilities over every
spelling with those lengths and over the entire missing first word. Compare
one profile kept for the physical group with the same profiles redrawn for
each line. Their individual-line distributions and charged word-count law
are exactly matched. No new model, teacher or class label is fitted/supplied.

**Finding.** Persistence improves prediction by .026327bits per observed word
in ZL and .024752in IT. Both frozen margins and positive resampling bounds pass.
All2257lines/88groups remain, including13negative groups in each witness.
Independent backward calculations agree with the forward probability sums.

**Why it matters.** Changing glyph names cannot change a word-length vector.
The predictive style-coherence signal therefore has a component that survives
removing all glyph identities. Under the precise names-only/common-process
hypothesis, both component length laws would coincide and these persistence
and redraw forecasts would be identical. This supplies a bounded structural
constraint without an alphabet search or a proposed translation.

**Limitations.** This is adaptive TRAIN evidence and related EVA transcriptions,
not independent replication or physical word/glyph truth. A multi-unit encoding,
different segmentation or changes beyond fixed glyph renaming need not preserve
these lengths. The fitted profiles and their prior labels have Currier prior
art; no new style discovery, historical cause, language or all-cipher-family
exclusion follows. Finite predictive results do not prove that every unknown
common process is impossible. Word lengths are not meanings. No novelty review
or confirmation standard certifies an intermediate breakthrough here. The
existing free-generation recurrence/position failures remain.

**Next step.** Close this exact invariant/observable/mixture/margin grid. Freeze
a same-boundary reused-VAL transport with a new pass ledger, applying the user's
existing standing permission without another question. Keep source scope and
all TRAIN parameters fixed; integrate the five TRAINfold choices once per group,
with count mass inside that mixture. Preserve reused exposure and every outcome.

## Complete registered result

Positive gain favors GROUP over IID. Equal original physical-group weights;
2000paired group draws/view, PCG64seeds1155000/1155001, linear percentiles.

|Witness|Lines/groups|Observed noninitial words|Mean bits/word|Paired range|Pooled|Negative groups|
|---|---:|---:|---:|---|---:|---:|
|ZL_EVA|682/43|5000|.026326917|[.016445394,.037700315]|.054138972|13|
|IT_EVA|1575/45|12676|.024752429|[.015852049,.033330796]|.047011291|13|

Both means>.01/lower>0. All readiness gates pass before scoring. Same one-line
marginal checked for every2257line; singleton group identities retained. No
targets, negative groups or unhelpful lengths removed. These ranges condition
on fixed TRAIN fits; they do not include fitting or independent-source uncertainty.
Different observable/denominator from prior full-spelling scores: no causal
decomposition or fraction of earlier glyph gain is claimed.

## Exact pushforward and source isolation

The observable is L=(length(word2),...,length(wordK)) with original total K.
Actual firstword spelling/length/lastsign, full-line glyph length and tail glyph
identities are NOT scoring inputs. Original unnormalized r0 mass starts at
(SPACE,firsttailglyph); sum all glyph-only paths inside each required length,
force SPACE/next glyph between words and EOS after the last. Retain every log
scale including sum(r0), then divide by ORIGINAL P(totalK). The word-count
vector is also charged by the unchanged shared Gamma WORD law. No P(K−1),
renormalized arrival, sampled spellings, finite beam or given-length oracle:
the lengths themselves are the predicted observable and pay their probability.

GROUP integrates the original class prior once after multiplying all line
shape probabilities. IID integrates the same prior per line. Original excluded
fold only, same fitted A/B profiles and priors; no TRAIN fivefold ensemble.
Thus every single-line marginal is identical and only style persistence differs.

Any bijection on literal glyphs fixing SPACE/START/EOS induces a bijection on
all spellings with a fixed length vector and on all possible missing firstwords.
Summing paired paths preserves shape probability exactly, without estimating
the bijection. This elementary invariance is not a new mathematical theorem.
The empirical conclusion concerns these frozen predictive laws on reused data;
it is narrower than rejecting every historical encoding under uncertain units.

Named E1150 derived TRAIN queries are checksum-checked before decompression.
Adapters decode the original spellings and unused old fields, then discard them
before the new scoring functions. Stored new length frames contain only lengths,
K, identities, roles and source hashes; do not call this zero spelling access.
No raw source, original metadata/teacher, E1134frame, image, E1117partial,
quarantined grammar, VAL/FINAL/providerTEST or new acquisition was accessed.
All source versions/exposures/original model fits and old closed grids stand.

## Verification and closure

Eight scientific checks before freeze: IID closed form and truncated mass;
exhaustive literal-spelling sums; all six small glyph permutations; independent
forward/backward recursion; underflow-safe log scaling and original-K/arrival
traps; singleton/equal-component identities; no-glyph/fold/role isolation; frozen
positive/reverse/unresolved decision controls. Original six-check qualification
is byte-unchanged; two final scope/decision checks were added before freeze.

Audit independently projected every length vector, used LineOracle/CountOracle
row arrays and backward EOS acceptance weights, and replayed all2257component
records/88complete group densities/4000paired draws.183742propagation steps;
2257single-line marginal identities. Maximum conditional line residual
7.10543e−15nats and group gain residual6.60805e−13bits. Rebuilt production arrival
mass matches the frozen kernels exactly. Shared sources/libraries/orchestration
are disclosed; this is computational verification, not another historical witness.

Qualified forecasts87.226seconds producer/58.532seconds auditor reused the
existing array-build qualification and invented25glyph/K64timings. Actual
production55.156433seconds; audit43.602729seconds. Hard900seconds per phase,
128MiB output and500000propagation-step caps respected. No exception, partial,
native censor, cap change, repair or rerun. New study query passes CLOSED/zero.
Exact invariant/observation/profile-lifetime/margin/grid CLOSED; no unit,
threshold, firstword, wordlength-subset or alternative-denominator rescue.
