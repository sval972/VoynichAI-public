# E328: proper EOS backoff surface-model qualification

Freeze before executing new code. Artificial data only. Follow the saved
E328/E329 design, preserving old E263/E264modules and outcomes. No native scoring
or historical representation selection in this qualification.

Five fixed mappings RAW, f->te/p->ke, reversed abbreviation, f->t/p->k and
reversed allograph. Toy raw alphabet a,e,f,k,p,t, training fa/FIRST,tea/FIRST,
pa/OTHER,kea/OTHER,ff/OTHER,kte/FIRST. New model: role-unigram alpha1/10,
role-last-character shrinkage20, role-last-two-character shrinkage20. Exact
Fractions and explicitEOS; length not supplied. E263spelling channel unchanged,
Beta1/2 conditional counts and pooled fallback; charge all variant choices.

Preserve all fitted count tiers and channel tables. Exhaust canonical complete
words lengths0..3 (1,198model/role/word cases); for each, enumerate all spelling
variants and require normalized channel/unique deterministic preimage. Exhaust
canonical surviving4-letter prefixes (4,640prefix cases). For everymodel/role,
completeEOSmass through3 plus survivingprefixmass at4 equals1 exactly. Check all
reachable conditional contexts ^^,^c,cc and both roles; all rows sum1 andEOS
is bounded below by alpha/(N+V*alpha)*(20/(N+20))^2, conservatively positive.
There are254reachable model/role contexts:43*2=86 RAWcontexts and21*2=42
for each transformedmodel, total86+4*42=254.

Predictions:

1. All1,198complete cases /4,640surviving prefixes and fitted count/channel
   tables agree exactly with independent character loops and sequential formulas.
2. All254context normalizations/EOSbounds,10finite-plus-survival identities and
   every spelling-channel mass/preimage check pass; all16scientific fixtures pass.
3. Channel probabilities equal the frozen E263convention; old source/counts/
   mappings remain unchanged. No supplied canonical length or corpus repair.
4. Producer <=300s/peak512MiB; independent mathematics<=300s, prior-hash checking
   measured separately. CPU/per-model checkpoints, <20MB expected output.

Independent auditor must not import the new model or old producer probability
functions. Static frozen mappings are permitted; direct source-token loops
construct all tiers and spelling-choice counts. Retain any failure and do not
patch a registered version. A separate E329 registration is required before
native TRAIN scores, with current documentary exclusion union, original folds,
matched recomputed baselines if membership changes and no protected exposure.
