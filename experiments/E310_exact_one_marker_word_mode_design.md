# Prospective exact one-marker original-word mode design

UNREGISTERED/UNEXECUTED design while E309 fixed-rule resource study is prepared. Selection/qualification requires its independent outcome. Current probability/moment engines deliberately return nooriginalword. Add wordselection only as a distinct proved/qualified method; do not reinterpret old likelihoods as translations. Allsource/literal/marker/rule information remains supplied; no native/protectedtext or semanticclaim.

For the one-marker family, writingprobability is constant over each(length,fullprefixrulemask) group except finitelymany specialwords: the observation's literalword and whole spellings ofrules emitting thatobservation. Backgroundscore is epsilon/(1+M*length*epsilon+allmaskweights). Therefore everygeneric group contributes only its source-most-probable word as a candidate; allspecialwords must also be included. Rescore everycandidate by the exactsum of its background/rule/literalpaths using qualifiedE301fixedwordq, not bestwritingpath. The maximum over thiscomplete candidate set is the exactwordmode. A bestpath through a writingtransducer is generally not a bestword; collisionpaths must stillsum.

Source-continuation Viterbikernels V_t(context)=max_c P(c|context)V_(t-1)(shift(context,c)), V_0=EOS, use exactFractionproducts/comparisons and lexicographicUnicodetie-breaking. Unlike evidenceaddition, max uses no huge leastcommonmultiple across thousands ofalternatives. Eachproduct contains atmostB+1sourcefactors, so rationaldenominators may remain manageable. This is a proposed resourceinference, not measured runtime.

Further exactsharing: contexts with the same complete sourceprobabilityrow and same secondcontextsymbol have identicalEOS/maxcontinuation recurrence and optimaltails. Intern their value/computation, retaining everycontextidentity. Same row alone is insufficient because shifting depends on secondcontextsymbol. SourceBOS sentinelNone remains separate from literalcodepoints. Qualification must verify bothvalues/tie-tail reconstruction against unsharedexactDP, invalidsources/source-mutationisolation, Unicode/shortword/EOS boundaries and contradictoryfuturecontexts sharing rowbutdifferentsecondchar. No float for winnerselection or approximate ties.

Combine exactsourceprefix factors with V_t on eachtriedivergence. EveryEOSterminated prefix and everydivergentcharacter/tail corresponds to the alreadyprovedcompleteprefixmaskpartition; pergroup choose sourceprobability maximum and Unicodetie. Fullspecialwords and allcollisionpaths thenrescore at exactq. Candidatecounts are compact due to provedconstantwritingfactor, not a beam/dictionary or discardeduncertainty. Emptyquery has onlyemptyword, despite sourcevocabularyexcludingempty.

Beforeanyexecution freeze exhaustiveartificialcontrols for allone-codepoint/emptyobservations, nestedprefixrules, nonmatchingruledenominators, same-spellingdifferentlabels, literal/rule/backgroundcollisions, Unicode and exactties. Independently enumerate everyoriginalword up toB, exactπ(word)*q(observed|word), completewordtie set/lexwinner and exactwinningjointmass. Separate maximumwordprobability from mostlikelysinglepath; include fixturewhere these differ. Reuse completeE307evidence onlyfor a labelled approximateposterior denominator; exactmode/winningmass mustnotbealtered by binary64 rounding. No calibratedposterior/refusal claim until a laterfrozenknown-source recovery/refusal test.

Onlyafterindependentqualification register a small historicalone-marker mode/source-kernel resource measurement, preserving knownsource/rules and missingsemanticidentification. Thenconsider longerobservations: their qdepends on multiplepathmasks/remaininglength, so thisone-marker group proofdoesnotgeneralize by swapping Viterbi into the prior sum. Joint unknownspelling/source/literal learning remains a separate scientificchallenge.

## Plain-language explanation

**Question.** Can we choose the mostprobable complete originalword, while correctlyadding allways thatword couldproduce thesymbol?

**Approach.** Prove whichgroups share a writingscore, find eachgroup's mostprobable sourceword exactly, include collisionwords separately, andcompare to exhaustiveexamples.

**Findings.** None. Thisis a proposednextcapability, not a recoveredword.

**Limitations.** It handlesoneemittedsymbol and supplies the source/rules. Even a correctmode in thesecontrols is not Voynichdecipherment.

**Next step.** After currentresourceaudit, register exactword-mode qualification and a separate historicalresourcepilot.
