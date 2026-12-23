_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1131 — Proper word-extent free generation and cross-line recurrence

31October2026 cycle7block1. Prospective before new sampler/native draws.
Question: does replacing independent geometric stopping by the already-scored
WORDbudget law, with or without group sharing, suffice for actual repeated-word
evidence? Structural adequacy, not language, sounds, key, meaning or glyphtruth.

## Exact frozen laws and inputs

Two models only: INDEP_WORD and SHARED_WORD, exactly E1128WORD/E1129marginals/joint.
Both use same original E1124CONTcharacter/SPACE/EOS conditional law given K;
the five-fold other-group E1128WORDmean μ/shape2 fixed with no refit. For each
eligible line K=3+Poisson(λ), λ~Gamma(shape2,scaleμ/2). INDEP new λperline;
SHARED one λperoriginalphysicalgroup/cohort. No posterior observed-count update,
actual K/length/firstword/spelling/counttemplate, rawcorpus or newparameter fitting.
Full unconditional group law is the proper E1129law; conditional spelling draws
independent given sampled counts and old model. No glyphs supplied to generator.

Only hashed E1122derived TRAIN records/manifest for unchanged original identities
and observed strings, E1124model snapshots for characterlaw, E1128fit/kernel
records/manifest for μ/kernelchecks, E1129manifest/reports and E1126observed/
summaries/manifest for fixed comparator/checkdefinition. No rawE030/old private
pipeline follow-through, protected data, source/image/page/text retrieval. Original
682ZL/1575IT identities,43/45groups and original fivefolds unchanged. Original
groups can contain multiple pages/parts; not semantic topics/writers/physicalwidth.
Keep witnesses separate, all negative groups and singleton groups.

## Conditional sampler and qualification

For within-word state s=(previousglyph-or-BOS-or-SPACE,lastglyph), let Q be same-
word glyph transition, e EOS and R a SPACE then forced nextglyph transition to
state(SPACE,u). A=(I−Q)^−1[e,R] is proper absorption. h1=A[:,EOS];
hm=A[:,R] h(m−1)[SPACE,:]. h_k(s) is probability of exactly k remaining words,
including current. Initialglyph mass first[u]hK(BOS,u). Within-word event masses
Q(s,t)hm(t); if m1 EOSmass e(s); if m>1 joint SPACE+u mass
R(s,u)h(m−1)(SPACE,u). Normalize by hm(s), draw, decrement m only at SPACE.
Thus emitted complete line has CONTprobability / P_CONT(K); budget is charged by
its random draw, not supplied as an oracle. No empirical word table introduced.

Finite float64 implementation, positive/support/mass/telescoping checks; not
bit-exact rational sampling of irrational solved weights. Require each transition
normalization residual<=1e−10 and conditional line log-density agreement<=1e−8nats
against independent direct source-row product / independently computed wordmass.
No tolerance/model/source/seed/cap change after native. Tests before freeze include
small-alphabet analytic memoryless law, independent finite-path counts, recursive
harmonic equations, everytiny path's telescoping identity, sampled count/space/
nonempty validity, bounds/censors, propergroup/independent Gamma-Poisson moments,
and independent seed replay. Legacy functions/source alphabets not modified.

Use NumPyGenerator(PCG64), record NumPy/Python versions. For vi0ZL/1IT, mi0INDEP/
1SHARED, fold0..4 and rep0..38: seed=1131000+1000000vi+100000mi+1000fold+rep.
Each fold/model/cohort: sort original groups lexically, rows within group by
source_index. Draw oneGamma for SHAREDgroup, or oneGamma for each INDEPline;
then Poisson, then conditional first/event categorical draws, in that order.
CDF fixed glyphalphabetorder followed SPACE+glyphalphabet for m>1, EOSlast for
m1. Sampler takes RNG and generatedK only; no observed target record/body input.
All floatCDFs lastentry1 after mass check. Same platform seed replay is software
reproducibility, not a second source/witness or independent historical evidence.

Hard perline sampledK<=256 and emitted events<=4096(including spaces; EOS noemit).
Any oversized K/prefix/nonpositiveunderflow/normalizationfail=>originalpartial/
UNASSESSABLE; save Gamma,K/prefix/currentidentity/RNGstate, halt, no redraw/drop/
alternate seed/cap repair. No ≥3rejection: countlaw already enforces eligibility.
Generate39complete cohorts/model/view on original line opportunities only.

Source-free cost gate before native: same fully supported25glyphstates, synthetic
eligible fixturefit with fixed μ8, ten kernelconstructions plus1000generatedlines
permodel at deterministic seeds. Fixed forecast=1.5*(10kernel seconds+measured
2000line seconds*176046/2000). Must be<=750s; outputforecast<=128MiB. Log all
measurements. Failure parks originalv1/nativedirectoryABSENT, no nativepeek or
unregistered faster implementation. If feasible sourcefree tests/codefreeze then
firstnative; reuse fitted snapshots only, no nativepilot. Independent audit uses
backward Neumann count coefficients from independently rebuilt original rows,
plus complete random stream replay and direct-line telescoping checks.

## Outcomes, artifacts and limits

Reuse E1126cohort/statistics: groupC=exactequalcrosslinewordpairs / allcrossline
wordpairs, excluding same-linepairs. Primary equally weighted mean C over groups
with>=2line opportunities(42ZL/44IT); singleton1each Cundefined retained in all
secondarycounts. Spelling units/cuts remain transcription conventions. All generated
counts and collision denominators actual to each generated cohort, no matching
or rescaling to observed counts. Primary thresholds unchanged: observed above
39cohort97.5%envelope AND observed−median>.001 =>UNDER; symmetric lower2.5% and
median−observed>.001 =>OVER. Same flag bothwitnesses => named same-direction
mismatch. Otherwise NOT_FLAGGED_BY_THIS_CHECK, never acceptance/translation.
Margin compares median, notdistance beyondenvelope. All39cohorts required.

Report both models, originalCONTcomparison byhash, secondarymeanword/glyphcounts
and repeatedfractionR, allgroup counts and spread. No secondaryrescue or claim
that shared vs independent countstate uniquely causes observed recurrence. If
bothstillUNDER, these exact extent laws do not suffice; does not exclude all
count models/lexicalmemory/copying/language. If one notflagged, report limited
adequacy only and contrast its assumptions, not history. No interim peeking,
seed/model/context/shape menu, oldcohort replacement or holdout generalization.

LocalCPU expected<8minproduction after gate, hard900sproduction/900saudit,
128MiBnewoutputs. Notify before long stages, checkpoint per fold/cohort(780total),
left unattended. Allartifacts/TEMP inside repo; no installation/GPU/cloud/cost.
Plain-language report, independent completeaudit/seal/state/session/localcommit,
then next justified action while allowance remains. Original partials/closures
unchanged; no certified intermediate breakthrough expected from simulation fit.
