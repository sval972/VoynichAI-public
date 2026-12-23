# E1177 — Complete glyph-string prediction with every query space hidden

1 November2026, cycle20blocks3–4. Registered before new analysis code, native
parameter/frame hash/read or effect. Adaptive eligible TRAIN development only.

## Question and exact rival models

Does the established FULL_PROFILE advantage over EMISSION_MAIN_EFFECT persist
when only the complete unspaced glyph string G and original word count K are
observed, with every individual internal boundary latent? Freeze unchanged
E1149/E1151models, original otherfolds, two class profiles, optimized constant
bias vectors and exact rational class prior. No fitting, teacher/metadata source
reopen, extra state/context, changed bias, prior, regularizer or feature selection.

These are fixed mathematical models, not asserted historical processes. Training
used annotated boundaries. Removing query boundaries does not undo that training
knowledge. Positive evidence would concern this observation projection, not prove
space-free writing, physical letters/words, chronology, language or meaning.

For model M, component c, let q_Mc be its original proper ContinuousLine law:
firstglyph, causal letters/SPACE/EOS, no leading/trailing/doubled spaces. E1151's
frozen audited `word_count_log_probabilities[K]` is log P_Mc(K) for that SAMElaw.
For n=len(G), each mask S⊂{1,...,n−1}with|S|=K−1 renders one nonempty-word line.

    L_Mc(G | K) = sum_S q_Mc(render(G,S)) / P_Mc(K).

All legal masks are summed once, never maximize, sample, approximate with a beam,
use the original cuts or condition on original token lengths. The model predicts
the entire variable-length G, including first/last letters and EOS; n is an
observed outcome, not an externally supplied length budget. K IS supplied. All
normalizers are original unconditional count probabilities, never P(K−1), a
prefix-dependent count mass, or a normalizer on this single observed G.

This is a proper marginal law on all nonempty glyph strings given K. A common
original count law could be charged in both rivals and cancels exactly; no new
count law or raw-continuous stopping comparison substitutes for this contrast.
Original physical lines and all original Kvectors remain, no original cuts used
to score. Perleaf likelihood sums line component logs then mixes ONCEwith prior_A;
each rival has its own normal causal class filter. Do not condition on class labels.

## Algorithm and checks

Use an order2forward sum indexed by consumed observed letters, number of emitted
spaces and whether the previous observed-letter gap was a space. At every next
letter, either emit it directly, or emit SPACE then that letter. AfterSPACE only
glyphs are allowed. Include firstglyph and terminalEOS. Save all final count
coefficients1..K, numerator, original logP(K), conditional component logs, fixed
path lowerbound and line/group identities. Original observed mask is not needed.

Independent auditor reconstructs exact rows with LineOracle/TiltOracle and uses
a reverse polynomial recursion for remaining spaces, distinct from the producer's
forward accumulation. Check every final coefficient/line component/group mixture/
class posterior/bootstrap/outcome. New math fixtures must cover exhaustive tiny
allglyph/allmask enumeration, whole finite-law normalization, K1/n1/K=n, impossible
counts, initial/final support, alternative masks yielding identical G,K, fixed
legal-path lowerbound, duplicate-path accounting, group latent-mixture/filter
telescoping and primary decision boundaries. Preserve −inf impossible states;
never discard a low-probability mask or clip negative model gains.

Reuse the original audited parameter-bundle P(K)coefficients, authenticated by
the exact source SHA. Do not follow historical binding maps or rebuild old
producer/auditor teachers. Validate array length65+, all finite negative entries
for1..64, alphabet/model/class identities, no parameter/normalizer mutation.
The new audit verifies use of the same frozen inputs, not a fresh independent
re-estimation of those old count normalizers. Source-free analytic/exhaustive
checks independently qualify normalization of the new projected law.

Tolerances1e−9nats for line components/final coefficients,1e−8group/telescoping,
1e−10bits/glyph bootstrap, no decision disagreement. Every source line/negative
leaf and coefficient retained. No source/glyph/range repair or new target subsets.

## Primary outcome and uncertainty

For each original physical group, divide total FULLminusEMISSIONloggain by its
ALLoriginal observed EVA glyph count (spaces excluded), convert to bits. Average
groups equally, separately for ZL/IT.2000paired whole-group fixed-fit resamples,
NumPyPCG64seeds1177000/1177001, linear2.5/97.5quantiles. Save all indices/draws,
pooled descriptor and negative groups. No resampling refit, population or
independent-source confidence claim. Original related witnesses remain separate.

`CONTEXT_ADVANTAGE_WITH_HIDDEN_SPACES` iff BOTH means>.005bits/glyph AND lower>0.
`EMISSION_ADVANTAGE_WITH_HIDDEN_SPACES` iff BOTH means<−.005 AND upper<0.
Otherwise `UNRESOLVED_WITH_HIDDEN_SPACES`. No single view/pooled/subgroup/threshold
rescue. This is not a new unconditioned generator adequacy or meaning test.
Any support/cost/source/numerical nonpass is UNASSESSABLE, not model evidence.

## New TRAIN source scope and preservation

Exactly one producer and one independent auditor pass per named derived file:

* results/E1151_preparation/TRAIN_models.json.gz
  SHA2568d82bb2b8d3bdf33e0ea0e392ccfb08d52699215535b4caad85548cdd2aa0fcf.
* results/E1165/v1/ZL_EVA/frame.json.gz
  SHA2565fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c.
* results/E1165/v1/IT_EVA/frame.json.gz
  SHA256420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b.

Six new passes; prior E1151/1165derivation, E1176originalfailure and exactexception
exposures remain known adaptive reuse, not pristine. Histories in metadata
E1177_model/ZL/IT_source_history.json areUNKNOWN/manual review required; no novelty
or firstuse inference. Exclusive phase marker before read/hash/decode, once/file/
phase;16MiBcompressed64MiBdecoded/file256MiBtotal. Source identities/caps match.
Metadata ownership/fold/role checked before feature spelling; whole JSON decode
explicit. Reuse strict original682/1575lines,5682/14251words,43/45groups. Same
original eligibility; no exclusions/repair/resplitting, K3..64/wordlength1..64/
line<=4096/25EVAletters. Validate source_index/locus uniqueness, page/group/split
and fold metadata, projected G/K/glyph counts. Original fit-group membership
metadata reused to verify query exclusion; no source labels enter prediction.

No raw corpus, E007/E030metadata/teacher, E1111/E1117/protected/STA/images,
original sampler/verifier, source rule/code/external network or nested bindings.
Only new study code/metadata hashes may be verified before source access; source
payloads authenticated in their reserved single read. Preserve partials and
failure exactly; retire unused passes after native failure, no automatic rerun.
Older source scopes/outcomes never changed. Routine new TRAINquestion authorized
by user; standing protected grant is not used or expanded.

## Bounded qualification, resources and continuation

Before native input hash/read, full-owned2257line/19933word/88group qualification
must exercise the COMPLETEnew procedure, all25letters, K64, wordlength64, every
fold/model/class, exact rational priors, declared normalizer schema and all group
draws. Construct owned parameters/normalizers analytically and verify with an
independent finite/closed-form control; no actual source parameter is needed.
Native count normalizers are already frozen, so owned source construction is
outside measured phase; validate/load all owned parameters within measured phase.
Save all invented inputs, results, comparisons and original failures.

Forecast1.5*(wholeownedphase+30I/O)<=750seconds EACH, hard900seconds/phase,
128MiBoutput including audit. No large native pilot/retiming/reducedplan/cap/
fasterauditor rescue of a failed cost gate. At most two preparation-only blocks,
then execute orPARK. Notify user CPUduration/storage/checkpoint plan; save each
completed line/group and active original partial on failure. Local CPU only.
After qualification, freeze exact code/protocol/metadata/sourcepass registration
and localcommit BEFOREsource. Execute once each phase, interpret all evidence,
update relevant records/state/session/exposure and commit locally. Continue the
next justified research action, review cycle20atblock6, do not stop at one result.
Check official account usage after blocks/before expensive work; reserve final
verification/docs/commit and pause originalGoal near10%remaining, notcomplete.
