# E1127 — Complete-word frequency memory under complete-line prediction

31October2026. Cycle6block1. Prospective before new full-line MIXcontrasts/code.
Selected in20261031_CYCLE6_CANDIDATE_DECISION.md after cycle5review. All earlier
experiments, native outputs, failed criteria and source closures remain unchanged.

## Scientific question and explicit rivals

E1121's empirical whole-word component did not help conditional spacing given
glyphs/count. E1124/E1125continuous short-character law wins proper complete-line
prediction over LMRESET. E1126both local laws generate too few cross-line exact
wordmatches and overly long selected lines. Does the EXISTING fixed empirical
whole-word component earn a complete-line advantage when stopping is held fixed?

MIXRESET remembers fitting whole-spelling frequencies in its already-qualified
halfempirical/halfstopped-character word prior. LMRESETremoves that spelling
lookup but matches the same q-event masses. CONTis the stronger continuous
character/SPACE/EOS benchmark. All three are proper mathematical line laws;
no actual historical lexicon, linguistic meaning or copying mechanism is asserted.

This is NOT E1121's closed supplied-glyph mask target, a mixture-weight search,
an E1112productiveq retry, an E1118state repair or a generation backfill ofE1126.
E1112/E1118wholeword scores supplied firstwords/slots; the current full-line law
predicts all words, their lengths/count, first word, spaces and stopping. Using
observed boundaries to evaluate that joint output does not make them an oracle:
unique SPACE separation and charged word/count probabilities normalize the law.

## Input and frozen model contract

Only sealed E1120v2wordmodel/word_segment_logs, E1121lm_segment_logs, E1122derived
TRAINidentities/streams/cuts/countlaw, E1124full-line scores and E1125normalizers.
Original2257lines, originalfivephysicalgroupfolds,43ZL/45ITgroups, separate EVA
witnesses. No originalE030raw transcription/caches, images, VAL/FINAL/providerTEST,
closed sourcebody/privatepipeline or E1117unsupported-unit repair. No new fitting,
dictionary, tokenization, unit choice, alpha, smoothing, count/context or weight.
Verify immutable manifests/model/count identities; source audits reused byhash.

MIXRESET word law is EXACT E1120WORD_QY: ALLrole WordPrior is half empirical
wholeword frequency and half proper stoppedorder2LM, with fixed old smoothing.
First word is that unadjusted MIXprior. Later words reweight its exact first-q
event mass to frozen previous-y target, as originally defined. All complete-word
EOS and unseen-spelling fallback probabilities charged, no selected vocabulary.
LMRESET is EXACT E1122STATE underlying LM_ONLY_QYword law, with initial/later
q-event masses matched to MIX. It is reused byhash, not regenerated or refitted.
CONT is EXACT E1124law, reused byhash; no spelling-memory addition to it.

MIXRESETuses IDENTICAL E1122rho/countlaw toLMRESET. For k≥1words and fullsurface
line w1 SPACE ... SPACE wk,

  P_MIX(line)=rho(1-rho)^(k-1) product_i P_MIX(wi|generated previous ending).

Each normalized word law plus independent geometric stopping makes this a proper
distribution over all valid nonempty spacedlines. At observed cuts, old E1120
word_segment_logs are the exact natural-log wordfactors; sum them and add the
frozen count logfactor. No target-length/count/first-word/glyph conditioning.

Primary comparison is conditional only on shared original eligibility E={k≥3},
as inE1125. P_MIX(E)=P_LMRESET(E)=(1-rho)^2exactly, regardless of word spellings.
CONT's eligibility mass is the independently audited E1125value. Conditional
line logprobability=full logprobability-logP(E). All actual targets must meetE;
failure preserves originalpartial/no targetdrop. Other selection biases remain.

## Discrimination and conserved spelling contribution

Both LM/MIX use the SAME fitted character counts, original halfempiricalweight,
q-event target masses, countlaw and selection normalizer. Their full-line loss
difference therefore cancels stopping/selection EXACTLY and equals the sum of
observed complete-word log-density ratios. Verify against saved E1121LMsegment
logs and E1122/E1124baselinefull numerators, not a newq-onlybinary endpoint.
Any gain is complete-spelling prediction under these priors, not semantic meaning.

This holds stopping fixed for the spelling question; it does NOT cure E1126's
overlonglines or establish generative adequacy. No new generation/recurrence score
is an endpoint here. Positive would justify a separately registered MIXgeneration
check; negative closes this exact density contrast and returns to the bounded
physical/count candidates without retuning the mixture or inventing newstates.

## Frozen endpoints and outcomes

Positive gain favors MIXRESET. Perline save all THREE eligible full-line losses,
original unconditioned losses and two contrasts MIXoverLM and MIXoverCONT; retain
CONTOverLM for exact gain conservation:

  MIXoverLM = MIXoverCONT + CONTOverLM.

Normalize by original EVAglyphcount within physicalgroup, then equal groups.
Show pooled loss/gain and every fold/group, negative contributions and original
model vocabulary/context/count dimensions. No matching by outcomes or dropping
unfamiliar words.2000paired whole-group fixed-score draws/view, Random(1127),
same draws for every contrast. Ranges omit refit/adaptive selection uncertainty.

MIX_LINE_BENCHMARK_ADVANTAGE requires BOTH MIXoverCONT AND MIXoverLM equal-group
gains>.01bits/glyph with2.5%pairedrange>0 in BOTH witnesses. Otherwise
FULL_LINE_CRITERION_NOT_MET. These gains are algebraically related, NOT two
independent confirmations; CONT's baseline advantage is already known. The
MIXoverLMcontrast isolates the spelling component; the CONTcomparison prevents
promoting a win over the weaker benchmark alone. No conditionalmask/coarseR/
qendpoint/selectedgroup can replace this rule or rescue a failure.

Require perline/group/pooled/draw gain accounting≤1e-9 and MIXoverLMstopping/
selection cancellation≤1e-9. Keep all original firstwords and complete words.
Related witnesses are robustness views, not independent manuscripts. A positive
prioritizes this statistical law for the target, not a language, actual word
identity, historical production explanation or certified intermediate breakthrough.

## Qualification, audit and finite resources

Register inputs/protocol before newcode; freeze code/tests/auditor before native
contrasts. Reuse qualified exact WordPrior/OraclePrior and q-mass normalization,
old segment arrays/countlaw, source identities and independent audits. Qualify
exact toy mixture/q-event masses, full-line/geometric/eligibility normalization,
first-word and unseenword fallback, full-vs-word-ratio countcancel/signs, matched
source/cut/word/fold identities, stable log probabilities and paired conservation/
thresholds. Do not build a new generic cipher/runtime/verifierstack.

Independent auditor evaluates each actual wholeword by exact empirical+LM rational
probabilities and independently coded q-event factors, sums stable integer-log
probabilities, checks frozen matrices and ALL complete baseline scores/identities,
then recomputes group/pooled/draw outcomes without production score imports.
Old source/count audits are reused, not claimed as new bodypass. Exact support/
identities/counts; all logdensities/scores/aggregates≤1e-9, no post-native tolerance,
source, mass or alphabet repairs. Preserve partial/failure/absence honestly.

Local CPU expected<2minproducer/<2minaudit,900s/phase/32MiBnewoutputs, perline/fold
checkpoint. No installation/network/cloud. Notifyduration/storage/stopplan and
checkactualallowance beforeexpensive/afterblock. Plain-language report, exposure,
seal/state/session/localcommit, then nextjustifiedaction whileallowanceremains.
Two prep-only blocks force explicit continue/park; no thirdapparatusblock. No
push/publication/researchercontact/resetredemption/creditpurchase/resetwait/schedule.
