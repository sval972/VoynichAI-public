# E306 prospective historical one-marker complete forward reference/resource protocol

Registration requires independently audited/sealed E305 numerical qualification and completed independently audited/sealed E304 exact-resource failure. Original unexecuted design preserved. This narrows to the known-source BACKGROUND_ONLY one-codepoint marker case, not a rule-bearing recovery study. All original source130codepoints/30units/EOS/counts/alpha/bound8/epsilon0.001 remain. No source normalization, native/protectedtext, learned weights or decoded word.

## Exact algebra before numerical implementation

With no rules and a one-codepoint marker observationu, every supported nonliteral path consists of exactlyone background action consuming the entire nonempty original of lengthk<=8. All source words of a givenk have the same writing probability epsilon/(1+M*k*epsilon), independent of their spelling. Ifu is a source character, the originalwordu additionally has a distinct literal path1/(1+M*epsilon). Therefore Z=sum(k=1..8)P_source(length=k)*epsilon/(1+M*k*epsilon)+P_source(word=u)/(1+M*epsilon) whenliteralexists. Literal/background collision paths are both counted; every nonmatching emitted unit still contributes to denominator M. Exact source length probability is obtained by forward Markov transfer with properEOS at the end, not truncating the source or conditioning a dictionary.

Each length's background numerator determines chosen_background[unit_index*8+k-1], the length posterior contribution and context(k,empty_mask). The literal contribution has lengthone/context(1,empty_mask). Thus exact full writing moments can be derived from length masses as an independent counterpart to reverse log inference. Every complete path has one writing action; total actions/opportunitiesone and total consumed expectation matches length expectation. No source-transition moments requested.

For order-two source with A130 and bound8, emptyruleautomaton makes reachable states depend only on original length and its firsttwo characters. PositiveEOS/source transitions and wildcard action reach all heads: actionstates1+A+7*A²=118,431 andgrowthstatesA+7*A²=118,430. Literalcollision adds a parallel path to an alreadyexisting head, not a new state. Both statecounts exceed original60,000actioncap; growth200,000already sufficient. A prospective130,000action/200,000growth cap suffices mathematically here, unlike arbitrary larger thresholds. Formula does not extend to longer observations or historical rules with longer spellings.

## Independent numerical reference plan

Construct source counts directly from frozen E301 training words, no decoder/source-helper imports. Requiredprobabilities (10*count+1)/(10*rowtotal+131) exactformula alpha0.1. Save allA contextidentities. NumPybinary64 forwarddistribution: firstletter vector; secondletter jointmatrix; interiortransitions tensorP(next=k|i,j), transfernew[j,k]=sum_i old[i,j]*P(k|i,j). At everylength calculateEOSmass by appropriateBOS/interiorEOSrow; retain stopmass and survivingmass, not perlength renormalization. All probabilityrowscheckedpositive/normalized. This is independent algebra/vectorizedforwardapproximation, not certified exact rational arithmetic on the full historical source.

Before large source cases qualify reference on both E295 smallsources ×observations'x' and'a', units('x','a'),bound8/background0.001/emptyrules. Compare to independently enumerated exactforwardoriginals/actions,4cases/2,044originals, literal collisionincluded; prospective absolute log/probability/moment tolerance1e-10. Large comparison newfrozenabsolute log/moment tolerance1e-8 and probability/conservation1e-9, matching support/counters exactly. No post-outcome thresholdchange. Emptyhistoricalprobability independently exact. No largeapproximationerrorcertification or wordmode claims.

After E305qualification freeze fourresourcecases: emptyevidence, same shortestmarker evidence, emptyfullmoments, same shortestmarker fullmoments, freshsource/modelpercase; percase180seconds512MiB, worker900seconds, action130,000growth200,000. Store every completed logresult, the independent complete forward length-reference and resource failure/time/memory outcomes. Compare all nonempty completed scientific outputs to the independent reference and exact predicted counts. Fourgates: fourtiny-reference controls pass; allfour resourcecasescompletepositive; bothnonemptycounts/mass/length/moments agree withinfrozenlimits; total900seconds/peak1GiB/noincompleteresultaszero. AnylimitretainedandjointreadinessFAIL.

Independent audit reconstructs forward probabilities again without reference-producer helper, exactsmallsourceenumeration, algebraic background/literal contributions and every fullmoment, finite supportedlogZ/displayunderflow semantics/resource/counter/normalization. Unknown originals are marginalized, but no language/literal/rule discovery or semanticinterpretation occurs.

CPU expected severalminutes/up to15minutes/under100MB output; notifyhumanbeforelaunch with checkpoint/caps/physicalstorageguard. GPU/Azure not needed. Allartifactsinsidefolder/plainreport/localcommit. If this narrowly known-source case succeeds, register shortestmarker with fixedrules and an independently qualified larger-reference decomposition before broader fitting; do not generalize from background-only success.

## Plain-language explanation

**Question.** Can the first nonempty historical probability calculation be checked by a different method and made practical?

**Approach.** Use a special case where all words of the same length share the same writing probability, calculate length probabilities forward, and compare with the general reverse calculation.

**Findings.** None yet. Algebra predicts the old state limit is too small for this specific case.

**Limitations.** The special case has no learned spelling rules and supplies the historical source language. A probability calculation is not a recovered word or a manuscript translation.

**Next step.** Qualify the numerical method first, then freeze this narrow independently checkable resource experiment.

## Frozen operational and input bindings

Fourcaseorder:empty evidence,shortestmarker evidence,empty fullmoments,shortestmarker fullmoments. Watch every1,024automatontransitions plus afterconstructor/scoring; singleoperations may overshoot and are retained. Case180seconds512MiB,worker900seconds,action130,000/growth200,000. ReferenceNumPyversion pinned atregistration;producer/audit singleBLASthread. Only frozen E301study_input and original E295source-free fixtures. Complete saved source snapshot must equal E269; new source codepoints/word counts unchanged. Tinyreference qualification is performed before historical resources; auditor independently reconstructs allcounts/forwardlengths/algebra with a different NumPycontraction. Incompletecase cannot be included aszeroorpartialscientificanswer. Reports include bothexactqualification/tinyreference provenance anduncertifiedbinary64 historicalapproximationlimits.
