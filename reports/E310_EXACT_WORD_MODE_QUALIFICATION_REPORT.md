# E310: exact complete one-marker original-word mode

Independent exhaustive sourceword/continuation/partition audit PASS; 4/4 registered gates PASS,64exactwordmode/support/winningmass vectors and8scientific fixtures pass. This adds originalwordselection for empty/one-codepointobservations under a supplied source/writingfamily, without changing oldevidence engines. [Protocol and complete-cover proof](../experiments/E310_exact_word_mode_qualification_protocol.md); [validation](../results/E310/v1/validation.json). No historical/native/protectedtext or unknownlanguage result.

## Exact word selection, distinct from best writing path

For a one-marker observation, backgroundwritingprobability is constant inside each(original length,completeprefixrulemask)group. Its source-mostprobableword is a sufficient genericcandidate. Wholewordrule spellings emittingthequery and itsliteralword are finiteexceptions; allare included separately. Eachcandidate is rescored by exactsourceprior times the sum of allitswritingpaths—background/rule/literal collisions and nonmatchingruledenominators retained. Thus choosing over thiscomplete candidateset yields an exactwordmode; it is a proof-basedreduction, not a vocabulary/beam/heuristicpruning.

Sourcecontinuationmaximums use exactFractionproducts/comparisons/Unicodelexicographic ties and properEOS. Sharingcomputations requires identicalcompleteprobabilityrow **and** identicalsecondcontextsymbol. Row-onlysharing canchange futurefactors; a fixture checks that distinction. Everycontextidentity and fixedtransition remain retained and outsidesource mutation cannotchangethesevalues. Unlike summedevidence, maximization doesnotcombine thousands ofdifferent rationaldenominators by addition, so it is a plausible separatelymeasureable resourceapproach. No historicalspeedclaim fromthese tinyexamples.

The returned originalword is themaximum total wordjointmass, not a maximumindividualpath. A fixture has threepaths fororiginala totaling1/10; originalb's singlebestpath3/40 exceeds eacha-path1/30. Correctwordmode is a, whereas bestwritingpath wouldselectb. Summingpaths beforechoosingword therefore matters. An extremeexactpositive wordjointmass belowfloatdisplayrange remainspositive andsupported with the correctmode; no approximatewinner or floatingtie threshold.

Emptyquery's onlyinverseoriginal is emptyword withsourceEOS, even thoughtrainingwordcounts donot containempty. Truly unsupportedquery returnsnomode/zerojointmass onlyafter completecover. No totalsevidence, posterior or calibratedconfidence is returned; approximateevidence remainsa separate qualifiedmethod. Longerobservations have multiplewritingactions and donotinheritthis one-markerproof.

## Independent qualification

All64E307sourcefreecontrols preserve inputrules/weights/background/sourcealpha. Exactforward enumeration checks462 originalterms/128 labelledpaths, allcandidatepriors/q/jointmasses, exactglobal lexwinner/support/winningmass. Independent enumeration fromeveryrequiredsourcecontext checks1,428 maximumcontinuations/tails and sharedrow+secondsymbol classes; 356 completeprefixgroup modes match exactboundedwordenumeration. Eightfixtures also include nested/nonmatchingrules, Unicodelex ties, source-mutationisolation, unsupported/invalidlongqueries and extremeunderflow. No numericaltolerance forwinningword/mass/ties; allcomparisons exact.

Registered gates:

- all64_exact_global_word_modes_support_winning_mass: **PASS**.
- all_context_continuation_and_prefix_group_modes_exact: **PASS**.
- all8_fixtures_word_vs_path_underflow_source_isolation: **PASS**.
- operational_300seconds_1GiB: **PASS**.

Producer0.212s, peak23.7MiB; independentnumericalaudit0.241s, closedguard walltimes2.956/41.998s. 35,033 priorhashes intact/no storageevent. CPUonly/noGPU/Azure/download/fitting/native/protectedtext/publication/contact/reset. Newnotes useactualUTCdate through a retaineddatewrapper; legacyhelper and alloldnotes/archives/manifests unchanged.

## Next decision and limits

Register a smallhistoricalone-marker exactmode/sourcekernelresourcepilot and independently check its completecandidatecover/continuation maxima before anybroaderrecovery. Mode in a suppliedknownlanguage control is not an unknownmanuscriptreading. Source/literal/ruleidentification, longerquerymarginal-wordsearch and independentsemanticvalidation remain unresolved; E301/E304resourcefailures, E294recoveryfailures and allsourceversions remainpreserved.

## Plain-language explanation

**Question.** Can we choose the mostprobable wholeword that existed before abbreviation, while addingevery way it couldproduce thesymbol?

**Approach.** Prove a complete smallcandidateset, calculate sourcewordmaximums exactly, sumallwritingpaths for eachword andcompare with exhaustiveexamples.

**Findings.** All64wordselectionexamples and8scientificchecks pass exactly. A testconfirms that choosing thebestindividualpath canselect thewrongword.

**Limitations.** Theseare artificialexamples withsource/rules supplied, and onlyoneemittedsymbol. Thisdoesnot identifyVoynichletters/language/meaning.

**Next step.** Measure exactwordselection on a smallknownhistorical source, with independentchecks and preserveduncertainty.
