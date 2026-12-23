_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1138 — Proper continuation forecasting from two-word local glyph content

31October2026 cycle8block4, before newcode/scores. Original682ZL/1575ITlines,
43/45physicalgroups/fivefolds, derivedTRAINonly, separatewitnesses/no newfit.

## Givens, explicit rivals and proper law

Let prefix H be original firsttwo completewords followed by SECONDSPACE. Its
characters are supplied. This stopping history is observable online, and ensures
before possibleEOS. The future suffix starts with the firstglyph of word3 and
includes every subsequent glyph/SPACE and finalEOS. FutureK/G/length/wordtypes
are not given. The original firstglyph factor and prefixprobability are NOTscored;
both models define proper complete-suffix conditional probabilities givenH.

GLOBAL: unchanged excluded-physicalfold E1124CONT rows p(u|context). Derive causal
contexts from actualpast, originalvalidspace conditioning/EOS support unchanged.

PREFIX_GLYPH: extract counts c_h(u) ONLY for GLYPHemissions in suppliedprefix,
using originalorder2 context h=(<START>,firstglyph) then shiftedcontext. The
firstglyph itself has no rowcount. Do not count SPACE/EOS in adaptation. These
counts are FROZEN for the entire suffix, no target updates. For glyphset A,
g_h=sum_A p(u|h), pGlyph_h=p(u|h)/g_h, n_h=sum_A c_h(u):

q(u|h)=g_h*(20*pGlyph_h(u)+c_h(u))/(20+n_h) for glyphs;
q(SPACE|h)=p(SPACE|h), q(EOS|h)=p(EOS|h), when supported.

Everyrowpositive/normalized, no newalphabet/wordtable; n_h0givesqexactlyp.
AfterSPACE g_h1 and noSPACE/EOS. Unchanged percontextEOS and finite contexts
retain eventualstopprobability1 (EOS reachable within2events withpositive finite
minimum). Allprefixprobability ignored equally as explicitgivenhistory, not free
targetfeatures. No wordcount/length selection correction remains givenH.
Concentration20 inherited originalGLOBALbackoff coefficient, not refit/selected.
Stable withinline glyphcomposition should transfer from this prefix; GLOBAL
predicts prefixupdate gives no reliable improvement. Gain alone doesnotidentify
scribes, topic, chronology, copying, historical language or meaning.

## Fixed score, decision and accounting

Score complete suffix includingEOS/SPACE with no remainingcountoracle. Primary
groupgain=sum_lines(logq_suffix−logp_suffix)/ln2 divided by ORIGINAL suffixglyph
total in thatphysicalgroup; average allgroups equally. Suffixglyph excludes
spaces/EOS; both models use same denominator. Everygroupnonempty because original
2.5%lower>0 in BOTHviews. PCG64seeds1138000+vi, sortedgroups, sample groupindices
shape(2000,n), linear2.5/97.5quantiles, preserve all draws/negativegroups.
Pass PREFIX_GLYPH_TRANSFER_SUPPORTED; otherwisePREFIX_CRITERION_NOT_MET.
No pooled/negativegroup/alternativeprefix/metric rescue or equivalence claim.

All event gains arise only from conditionalglyphchoice. At observedcontexts,
SPACE/EOSfactor ratios MUSTexactly1 and summednon-glyphloggain0. qglyphsum must
equalp glyphsum; row normalization exactFractionbeforefloatlogs. BaselineGLOBAL
suffixlog plus givenprefixrowlog and giveninitialfactor MUSTequal oldfull-line
logprobability within1e−9nats. Prefixcounts/rows mustnot change during suffix.
Actualsuffixusedonlyas target toscore, never fit/update/selectprefix.

## Qualification, sources and audit

Before firstnative: exacttinyrow normalization/support/SPACE-EOSidentity,
zero-prefix identity, splitatsecondSPACE and causalprefixinput checks, target
suffix-mutation leavingprefixparametersidentical, exactfrozenrows versus separate
prioroccurrence-count formula, full=prefix+suffix accounting, properfinite suffix
mass/tailbound on smallinventedlaw, positive/negativefixtures/paired weighting.
Freeze all code/tests beforefirstnative. Necessary scientificchecks only.

Only sealed E1122originalderivedTRAINstreams/cuts/identities, E1124model snapshots
and stored originalfull-line predictions, E1136/E1137completed reports forpremise,
existingqualifiedsource/row/oracle/bootstrap definitions. No newretrieval/raw/
images/protectedVAL/FINAL/providerTEST/STA/E1135VALinputs orfeaturedesign. No new
fit/context/backoff/alpha/wordcache/countfamily/prefix grid. Old exact closures
remain unchanged; newgivenhistory/observable not a retroactiveoldscore repair.

Producer checkpoint eachlineprediction/fold/group/bootstrap; independent auditor
uses originalexactFraction rows and PRIORprefixevent occurrence lists, not new
productionmodule, reconstructs everyfactor/count/context/normalization/identity,
oldbaselinetelecope and4000pairedresamples. Floatline1e−9/group1e−8/gain1e−10
bounds; no tolerance/source/model/seed repair. Originalpartial retained onfailure,
no redraw/drop/restart/backfill. Runtimeexpected<1minproduction/<1minaudit,
hard900s/phase/32MiBnewoutputs, notify/checkactualusage beforelongstages. LocalCPU
only/allTEMPinside repo/no installs/cloud/push/contact/publication/reset/wait.

Complete plain-language report/seal/records/state/session/localcommit, then
continue nextjustifiedresearch whileallowanceremains; no stopafteroneblock.
