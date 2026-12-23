# E702 — Prospective paired unanchored continuous/space-aware control

E701 qualifies a space-aware heuristic, not a decipherment. Test new fixed long
known-source controls; earlier E695/E697/E700 grids stay CLOSED. No model, order,
alpha, alphabet, temperature, precision or outcome-dependent budget tuning.

Models are EXACT unchanged E700 BASE_CONTINUOUS_M2/WORD_SPACE_M2. Source is
unchanged E653/LR077 exposed DEVELOPMENT, not blind/native. New starts140000/
160000, exactly240WORDs each. Preserve rawbytes/originalwordcuts. Freeze two new
seed702 private opaque codebooks before selected values. No unseenletter
expansion/replacement: retainNOT_READY. One unit perletter/injective map only.
Alphabet/model/language family are supplied assumptions; no keyanchors/wordcuts/
dictionary/target/encoderseed enters search. Only observedkeys counted.

For eachwindow run BASE(E696) then SPACE(E701). Pair sameunits/alphabet and
optimizerseed702000+windowordinal. Both use FOURrestarts×4000proposals, fixed
5→0.05temperature and1e-10floating policy. This newprospective budget is based
on E701synthetic~9.3ms/1024letter scorecall, before newsourcevalues. It is not a
retry/shortening/resume of earlier cases. Bothobjectives receive identical initial
maps and random position/value/coin/temperature streams, checked independently;
acceptance and visitedkeys may differ. No crossquerykeystate.

Fourqueries/64000total proposals, alltraces/retainedkeys/texts kept. BASE candidates
rankedexactly; SPACE fixed256bit conservative possible-best-retained frontier.
Overlap nottie. Bestretained doesnotmean globallybest orunique. No earlystopon
truth, addedrestart, precisionraise or selectivequerydiscarding.

CPUestimated3–8minutes;600sphase stopcheck betweenqueries,256MiBoutput, marker
cache/E702_STOP_AFTER_CURRENT_QUERY. Save eachcompletedquery, retainunprocessed
IDs/censors; currentqueryhasfixed16000proposalbound. Notifybefore run with
duration/storage/checkpoints. Freezeoutputs before truthlabel evaluation.
Integrityhash reads mayinclude rawtruthbytes; no truthlabels parsedforinference.

Evaluation separates teacherobservedmap membership, bestretained key/text,
correctmapping count and positionwisecharactermatches (notedit-distanceCER).
BASE teacher score exact; SPACE teacher mass bound computedonlyafterfreeze.
Anyretainedwrongcandidateprovedabove teacher=>PRIOR_MISSELECTS_WITNESS.
Allretainedcandidatesprovedbelowteacher=>SEARCH_INSUFFICIENT_RETAINED.
Teacher onlypossible-best retainedkey=>TRUE_BEST_RETAINED; ambiguous/overlap
orders=>UNRESOLVED_MODEL_ORDER, nottie orfalseexclusion. Teacherfoundamong
retained reportedseparately. No predictedaccuracy/objectivesuperiority.
Nevercompare rawlikelihoodacrossmodels. No worddivision/meaningclaim here.

Independent audit reconstructs E651 selectedrawspans, privatebooks/encodings/
teacherroundtrip/candidatealphabet, checks exactfrozen modelprovenance, every
retainedkey/decodedstring/BASEscore/SPACEinterval, everyevaluation. Replay all
BASEproposals with independentdirectscores and SPACE with independentmatrix/
Fraction-grid oracle. Verify pairedinitialkeys/randomstreams. Numericalmismatch
retainedasUNCONFIRMED, no tolerancechanges. Auditmaytakefewminutes, checkpoint
eachquery; notifybefore secondpass. Savedfailed/unprocessed results remain.

Afterreport fixedgridCLOSED, no cap/model/window/keyexceptionrescue. Plain-language
report/state/localcommit. No protected/native/newsource/image/GPU/Azure/install/
externalcontact/publication/reset. STOP physicalDisk154/NTFS140 immediately.
