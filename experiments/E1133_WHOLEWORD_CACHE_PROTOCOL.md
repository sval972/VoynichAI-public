# E1133 — Fixed wholeword cache localization under proper complete-group laws

31October2026 cycle7block3. Prospective before new wordkernel/cache code/native
scores. DerivedTRAIN only. No source retrieval/page reading/protected authority.

## Competing laws and proper probability

Compare CONT, GROUP_CACHE, PAGE_CACHE. Common countlaw EXACT E1129SHAREDWORD:
one Gamma(shape2,scaleμ/2)peroriginalphysicalgroup, K_i=3+Poisson(λ); parameters
unchanged otherfold E1128WORDfits. Original lineopportunities/group/page identities
supplied, allK/lengths/firstwords/spellings predicted by complete law. Newcache
laws draw ownK then complete spellings; no actualK oracle to overall joint law.
This study SCORES proper laws, does not generate new free cohorts or repair old.

Given realized countvector, use normalized next-complete-word base from frozen
CONTconditionalK process, with remainingwordnumber m and beforeword context.
At line start firstglyph prior p=CONTfirst, a=BOS. Later p=CONTjump(previouslast),
a=SPACE. For word w, multiply p(w0) and originalwithinwordglyph transitions to
laststate s. Define Z_m(p,a)=sum_u p(u)h_m(a,u), using E1131absorptionharmonics.
If m1, basewordprob=product*EOS(s)/Z1. If m>1,
basewordprob=product*SPACE(s)*Z_(m−1)(jump(last),SPACE)/Z_m(p,a).
Exact one-word normalization follows absorption; multiply over complete line to
recover CONT(line)/P_CONT(K), with intermediate Z factors telescoping. Scale
harmonics as in qualified E1131 to avoid underflow; floatswithin1e−8nats wholeline/
group, individual source-row/oracle comparisons1e−9nats. No normalized finite
observed vocabulary substitute; freshcomponent has full old nonemptyword support.

At each word before observation, q=(c(word)+20*basewordprob)/(N+20). Cache starts
empty and counts ALLprevious completeword occurrences regardless of length.
PAGE_CACHE one state per literalpage insidegroup, GROUP_CACHE one state per
originalphysicalgroup. Both alpha20fixed, same base/folds/source/population;
never share cache acrossgroups/witnesses. Broadergroup includes allsamepage
previouswords, with extraotherpages; this contrast measures fixedmemorylocality,
not independently identified meaning. Singlepagegroups PAGE=GROUP exactly.
Emptycache equalsbase exactly; currentword only counted AFTERprediction. All
prior words are charged earlier in joint score, not free fitting on heldgroups.

Canonical group lexicalorder, original source_indexorder within group, original
word index withinline. Page states persist if pages interleave; no reset onpage
switch. Sourceindex is reproduciblebookkeeping, NOT certified physical/temporal
writingorder. Context-dependent base means cachejoint NEEDNOT be exchangeable;
do not import E179fixedbase count-product/reversal claims. No window/decay/order/
lengthbucket/strength/mixture/context/wordselection grid or outcome-led change.

Complete newgroup logprob = original E1129SHAREDfulllog + sum_word(logq−logbase).
The SAMEcharged countdensity cancels only in contrasts. Verify sumlogbase equals
original E1129conditional_character_log_probability for EVERYgroup before gains;
old count/fullgroup scores unchanged. Caches define proper conditionalK spelling
laws; composing with originalcountlaw is proper completegroup prediction. Counts
are target outcomes, not externallyfree supplied slots as E1132conditionaltarget.

## Inputs, qualification and frozen criterion

Only sealed E1122derived TRAINstreams/cuts/identities, E1124snapshots, E1128fit/
kernel, E1129derivedgroup originalscores/identities, E1131qualifiedsamplerharmonics/
independentoriginalrowNeumannoracle, completed E1132manifest. 682ZL/1575ITlines,
43/45originalgroups/fivefolds separatewitnesses. All wordarrays/uncertainty/source
paths/checksums unchanged. No rawE030, old E180archive reopening, image/language
corpus/private/VAL/FINAL/providerTEST. Reuse E179add_log2stable helper only;
do NOT reuse its lengthbucket class or assert fixedbase exchangeability.

Sourcefree scientific checks before freeze/native: analytic normalizedwordlaw
on memorylesslaw, finitepath/tail normalization, everytinyline telescoping,
independent original-row worddensity, current-before-observe/alllengthcache
normalization on finitevaryingbases, page/group reset/interleaving/singlepage
identity, sourceidentity/group/foldguards, zero/positive support, propercount
factor cancellation, negative/positive predictivefixtures and bootstrap weighting.
No newfit/source-free fit rescue. Freeze allentrypoints/tests before native.

Primary PAGEoverCONT>.01bits/glyph AND PAGEoverGROUP>.005bits/glyph, both paired
wholephysicalgroup mean lower fixed resampling bound>0 in BOTHwitnesses. Per-group
gain=sumtargetlogratio/log2 / originalgroupglyphcount; averagegroups equally.
2000fixed paired whole-group bootstrapdraws/view, NumPyPCG64 seeds1133000+vi,
sameindices for bothcontrasts; sortedgroups, linear2.5%/97.5%quantiles. Report
pooled/grouppoints/ranges/allnegativecases and GROUPoverCONT descriptive, no
fallbackprimaryclaim. If conjunctionfails => LOCAL_CACHE_CRITERION_NOT_MET;
ifallpass => PAGE_LOCAL_PREDICTIVE_ADVANTAGE. No sign/threshold ambiguity rescue.
Empty/singlepagegroups remain in bothdenominators; no supportselectionafterpeek.

Save complete perword base/cache/precounts/updatedstate identities and sums,
everygroup old/newfulldensities/ratios, allbootstraps and allnegativecases.
Independent audit reconstructs count histories from prior occurrence lists,
wordbase from independent exactoriginalrowproducts and backwardNeumannharmonics,
mixture logs separately, allsourceidentities/accounting/baselines/gains/bootstrap.
This is computational independence on common sources/libraries, notpaleography.

ExpectedlocalCPU<2min/32MiB, hard900sproduction/900saudit/32MiB. Stop on bounds/
nonpositive support/densitydisagreement with originalpartial preserved; no drop/
clamp/replay/native repair. Notify before long stages/checkpoint pergroup,
observer timeout neverrestart. Allartifacts/TEMPinside repository, no newsource/
install/GPU/cloud/push/contact/reset. Reportplainlanguage/records/seal/localcommit
then next justified science. EvenPASS doesnotestablish topic, grammar, language,
historicalcopying, meaning or certifiedintermediatebreakthrough; adaptiveTRAIN/
relatedwitnesses/generalnovelty/sourceunit limitations unchanged. No newgeneration
or implied recurrence adequacy claim from predictivegain alone.
