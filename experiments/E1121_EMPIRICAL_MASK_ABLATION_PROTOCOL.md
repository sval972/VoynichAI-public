# E1121 — Is whole-word memory needed for the new spacing gain?

27 October 2026. Prospective before new ablation code/outcomes; one sixth block
of cycle4, then strategy review and continued research while allowance remains.
Derived TRAIN records only. E1120's exact comparison and original v1 cost failure
remain closed; no law/context/mixture tuning or source/holdout reopening.

## Question, explicit alternatives and prior work

E1120's WORD_QY improves full observed boundary-mask probability and marginal
calibration over GAP4. Its word prior mixes empirical whole-word frequency and
a stopped order2 character law. Two explanations remain: complete familiar
forms supply the incremental information, or short spelling memory reset at
each candidate cut suffices. Both can fit word-like spacing without semantics.

One candidate question selected from that specific unresolved positive result.
E006 already compares lexical mixtures for given word lengths/boundaries, not
these predicted cuts. E1112/E1118 also supply boundaries. E700–704 are constructed
space/key controls. E1120 establishes the current two-law mask comparison but
does not isolate its components. No generic language/decoder/control sweep.

The manuscript decision is whether this finite character-reset law captures the
advantage without empirical word memory. Positive incremental word evidence
supports that specific lexical component for further tests; it does not establish
linguistic words. A failed increment is not an equivalence/adequacy conclusion.

## Inputs and preserved observables

Only E1120's complete, independently audited v2 TRAIN model snapshots, per-line
source identities, unspaced EVA streams, original cuts/counts, probabilities and
GAP4/WORD_QY evaluation records. Bind the full E1120manifest/code/input identities.
Do not read E030/native raw transcription, images or any protected/partial source.
Reuse E1120's source audit by exact hashes; the new audit is not another raw
source verification. Keep ZL/IT separate and original five group folds unchanged.

The supplied glyph line/k and target mask are identical. No first word, candidate
word length, alternate cuts or held source values enter fitting. No new fitting:
reconstruct qualified prior counts from frozen other-fold word-count tables and
require exact equality to original stopped-word counts/snapshot. All lines,
rare words and negative groups remain. No type selection, trimming or resplitting.

## The one new normalized comparator

MIX_WORD_QY is **exactly** original E1120 WORD_QY, with complete scores/marginals
reused by hash, not regenerated. GAP4 is the unchanged descriptive reference.

LM_ONLY_QY uses the SAME stopped order2 component L(w), alphabet, alpha1/10,
strength20, first normalization and EOS counts. Remove empirical lexical word
mass only. Match the per-word q-event probabilities to MIX so a changed q/y
backoff prior does not confound the comparison:

- Let m_L be L's exact first-q probability and m_M the original mixture's.
- For a first word, use L(w)*(m_M/m_L if q-start else (1-m_M)/(1-m_L)).
- For a later word preceded by flag b, use L(w)*(p_b/m_L if q-start else
  (1-p_b)/(1-m_L)), where p_b is the **frozen original MIX** adjusted-q value.

Thus each underlying complete-word law has identical first-q event masses in
the same context and total mass1; no new context or parameter is fitted. The
conditional same-glyph/same-k mask marginals may differ, which is the question.
This isolates empirical spelling structure within q/not-q classes, not a sound
or historical dictionary. It is a proper character-reset comparator, not an
assertion that all finite-state alternatives have been covered.

Compute every nonempty proposed LM_ONLYsegment weight and normalize over every
same-k mask using qualified E1120v2 sums and conditional cut marginals. Reuse
those qualified kernels without editing them. No best-mask/length cutoff/pruning
or weight search. Preserve new segment arrays/normalizers/marginals alongside
original record hashes. All original frozen tolerances and count residuals apply.

## Fixed endpoints, alternatives and closed decision

Primary MIX_WORD_QYoverLM_ONLY_QY equal-physical-group complete-mask gain:
sum line losses/group divided by sum internal-gap opportunities, then equal
groups. Require point gain>.005bits/gap and lower2.5% whole-group bootstrap>0 in
BOTH witnesses.2000paired draws random.Random(1121), reset perview, no refit.
Joint check: original MIX equal-group marginal Brier strictly lower than LM_ONLY
in both. LEXICAL_MASK_CONTRIBUTION_SUPPORTED only if all pass, otherwise
LEXICAL_CONTRIBUTION_NOT_ESTABLISHED; no fallback acceptance or equivalence claim.

Show full group/fold/pooled losses and both negative sides, all limits. Show
LM_ONLYoverfrozenGAP4 as a descriptive secondary with the SAME group draws; it
cannot rescue primary. Copy original MIX/GAP4 baseline means and identify reused
evidence. No new endpoint, state, mixture, qweight, alternative context or source
sample after outcomes. This fixed empirical-component ablation closes afterward.

## Qualification, independent audit and finite execution

Source-free exact small prior/word/first-q masses and EOS support; exact rational
LM_ONLYdensities versus independent prior oracle; complete tiny mask enumeration
and normalized partitions/marginals; same underlying q-event masses; empty/unseen
contexts and alphabet refusal; inherited source/fold identities; score and paired
bootstrap conservation. Reuse E1120's exhaustive/underflow/kernel qualifications
and existing WordPrior/EOSinstrument by immutable hash, not new toy challenges.

Producer uses qualified stopped-unit reconstruction and prefix logs. Independent
auditor reconstructs exact count rows separately and computes segment logs with
a distinct suffix/prefix-sum formula plus the qualified independent transposed
mask recursion. No producer new-law/score functions imported. Every record/baseline
hash and discrete identity exact, every segment log/line bits/group score within
1e-9absolute, cut marginals within1e-10; expected-count residual<=1e-8. Preserve
failure/partial and do not change code/tolerances after native results.

Expected<2minutes producer/<3minutes audit,900seconds/phase and128MiB NEWoutputs,
per-line checkpoint/no overwrite. All artifacts/TEMP local. Notify before long
CPU, check allowance before/after block. Qualify/register code before first new
mask outcome. No installation/network/rawsource/image/VAL/FINAL/providerTEST,
contact/cloud/push/publication/reset. Plain-language report, local commit, then
six-block strategy review; a milestone is not the run stopping condition.
