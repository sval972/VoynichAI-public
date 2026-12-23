# E684: exact prior ranking within a supplied conditional reader

E683CLOSED:1769rows810partial/959literal,958compatible/1mismatch;85source-only
singletons85exact/874multiple.15oldfalseuniquescorrectlybecomeambiguous.
Conditional79code sourcekey is supplied, Germanansweredition/documentarylabels
known, notkeyrecovery or Voynichlanguageidentification. No script/keyrulechange.

Question: can a frozen characterprior learned from earlieranswerpages select
legal supplied strings on laterpages, while preserving abstention and ties?
Allauthenticwork remains DEVELOPMENT/designerexposed. New MODELTRAIN/MODELPROBE
partition is algorithmic inputisolation, NOTnew blindprojectVAL/FINAL. Original
native47TRAIN/28VAL/26FINALprotectedscope unchanged; no nativeinput here.

MODELTRAIN: older E674numeric pageIDs1..73, BODYcandidates only. MODELPROBE:
74..105, BODYonly. Use existingE675LETTER_LITERAL_FOLD_V1projection unchanged,
including literal letters inside editorialmarkers. Not a purifiedGerman corpus.
Derive rowmask from E674metadata BEFORE readinganswercontent. Stream frozen
E675JSONLbyrowordinal: parse trainingrows only; skipproberawblobs unparsed in
trainingstage. Preserve mask/rowrefs/projectionhashes and skippedrow counts.
No probeletter/vocabulary/context may enter modelcounts or modelchoice.

Twofixedpriors, same explicit rational pseudocountalpha=1/10:
U0unigram and M2charactertrigram(order2). Alphabet=MODELTRAINprojectedcharacters
UNIONprojectedliteralcharacters of suppliedkey plus EOS/UNK; no probealphabet.
TwoBOScontexttokens forM2, reset perphysicalline; EOScountpertrainingline.
Probability=(10*count(context,symbol)+1)/(10*contextcount+V), contextemptyforU0.
Unseencontextsuniform; no backoff/grid/learnedweights. UNKmapsunseencharacters
but allsuppliedcandidateletters mustbe in the source-definedalphabet. Proper
end-of-string EOSfactor included. Score totalprobability, no mean/lengthtuning.

Freeze selectedtrainingartifact/countmodels BEFORE decoding. Exact Fraction
arithmetic for ranking, no floatinglogs decidingties. Onall1769source E683
lattices: ANYreachableunknown=>ABSTAIN_PARTIAL, no LMfill. Otherwise exact
Viterbi over(ciphermemory,LMcontext) with projectedliteralchunks, epsilonfor
literalspaces; sourcecontextstilltracksactualspaces. No beam/capheuristic.
Dedup sameprojectedstring acrosspaths; retain up to2distinctcooptimalstrings
perstate to distinguishuniqueversusmultiplebeststrings. Final EOSbeforeglobal
bestchoice. Unique top means unique underthisprior/relation, nothistoricaltruth.
Preserve ties(AMBIGUOUS_PRIOR_TOP), neverchoosearbitrarylexicalwinner asreading.

Saveallmodelpredictions/legalpathcertificates/exactrationaltopscore/statecounts,
including all810abstentions. Source-only topstrings frozen BEFORE loadingprobe
answer values for evaluation. Report train/probe/all denominators separately:
uniqueexact/uniquewrong/tieswith-or-withouttruth/abstain and providedrelation
mismatch. Do notdrop prior mistakes, uncertainrows ortheresidualpage51mismatch.
No choice betweenU0/M2 based onprobe; both fullfixedresults retained.

Qualification >=16fixtures and1024seed684sourcefreecases compare exactDP to
exhaustivealllegalstrings with independentrationalcountscorer. Include EOS
lengthchoice, alpha, unseencontexts/characters, multiletter/epsilon chunks,
correlatedrepeat, duplicatepathsameoutput, exactties, biasedpriorwrongtruth,
unknownabstention and stop/checkpoint. Independentaudit must check trainingmask
and allcounts, no probecountentry, allpredictedpathlegalities/topoptimality and
everyevaluation. Freezealloutputs beforeaudit; no sharedproducerLM/DP imports.

Predictions: P1DPmatchesfiniteoracle;P2training-only counts/sourcealphabet;
P3all85baseline singletons retain theirstrings underbothpositivepriors and
allpartialrowsabstain. No requiredunique/correctimprovement; LMcanpreferwrong.
No hypothesis that success here establishes key/language recovery or untargeted
native capability. E522/E540failedpriorcases remainclosed, no retuning them.

CPUfirst, expectedfewminutes/stage,600s/modelpredictionstage,128MiBartifacts;
checkpoint completedjoint-modelrows toJSONL, marker cache/E684_STOP_AFTER_CURRENT_LINE.
Notifyuser before predictionrun with estimate/storage/checkpointplan. Ifcensor,
retain unfinishedrows; no capraise/resultrescue. Disk154/NTFS140haltsall.
No newsource/images/nativeprotected/worddictionary/GPU/Azure/install/contact/
publication/reset. Plainreport, independent source/math audits, seal/localcommit.
