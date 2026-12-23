# Prospective one-marker rule-bearing complete reference

UNREGISTERED/UNEXECUTED design, conditional on E306 independent outcome. No new source/data/tokenization is adopted. The known source, emittedunits and frozen uniform TOP1 proposals remain supplied; source language/literal/marker identity is not inferred. This reference would extend the independently checked one-marker background calculation to fixed spellingrules before any larger resource run or fitting.

For a one-codepoint observationu every path has exactlyone writingaction: background consumes the entire originalword (lengthk<=B), a supplied rule consumes an originalword identical to its fullspelling, or literal consumes originalwordu oflengthone. The denominator at the sole startingposition depends onk and the full setmask of rules whose spellings are prefixes of that originalword, including those emitting different units. Thus marginalize background mass by(lengthk,prefixmask), not an arbitrary dictionary:

Z_background=sum(k,mask)P_source(length=k,prefixmask)*epsilon/(1+M*k*epsilon+sum(mask)lambda).

Add each distinct rulepath whose emittedunit==u, originalword==its spelling, using its sourceword mass and the same full prefixmask denominator. Add the literal sourcewordu path if present, preserving rule/background/literal collisions. Distinct rule labels remain separate and no false proposal is deleted by answers. This formula does not generalize to multi-action observations without another decomposition.

## Complete prefix partition without word enumeration

Build a forward prefixtrie of all rulespellings. At a node retainprefixsource mass, its order-two context, depth and all completed prefixrulelabels. TerminatingatEOS contributes to(length=depth,currentmask). Recurse through triechildcharacters. A sourcecharacter outside the triechildren permanently diverges from every longer rule prefix; all remainingcontinuations therefore have the currentmask, even though their actual letters vary.

Precompute exact source stopping kernelsS_t(context)=P(source emits exactlyt morecharacters thenEOS|context), t0..B: S_0=EOSprobability; S_t(i,j)=sum_c P(c|i,j)S_(t-1)(j,c). NumPybinary64 backwardtensorcontraction produces everyinteriorcontext kernel, and distinctBOS contexts follow their originalrows. For eachdivergent character and remaininglengtht, sourceprefixmass*P(char|ctx)*S_t(nextctx) contributes to the partition. This covers allsourcewords, including unobserved vocabularywords, without folding spelling or renormalizing lengths. No wholeword enumeration or sourceoracle is supplied to inference.

Allpartitionsnonnegative, and summing everymask at eachlength must equal an independently computed forwardlengthmass. Cumulative sourceprefix probability/EOS fractions should be retainedexact until explicit conversion, so tiny prefixmass support cannot silently vanish. Sourceprobabilities remain proper/infiniteoutside the observation's boundedpreimage; this is an exactalgebra/numericalapproximation reference, not a conditioned finitelexicon.

From eachpartition/background/rule/literal contribution derive original-length posterior, chosenrule/background/literalmoments and completeopportunitycontext(k,mask)counts. Totalwritingactions/opportunitiesone and consumedlength expectation conserved. Unknown spellingrulelearning is not performed by this construction; it only qualifies inference under frozenknown proposals.

## Qualification before historical computation

Register exhaustive tinycontrols covering nested/overlapping prefixrules, severalunits emitting sameobservation, nonmatchingunitrules still in denominator, Unicode, duplicate spellings with different units, sourceprobability/EOS boundaries and literal/rule/background collisions. Compare everypartition to explicit originalword enumeration and everyprobability/moment to E295 forwardlabelledpaths with prospectively fixed approximate tolerances. Preserve zero/incomplete/dropped-small-display distinctions. No thresholdrelaxation or corpus-dependent control design after outcomes.

Only afterqualification register historicalpartition/reference resource work; independent auditor must reconstruct the triepartition/backwardstopping recursion without importing this producer. Check allmasks sum to priorindependentforwardlengthmass, compare exactnative-free source snapshot and every completed reversevector/finite-difference score. This can independently check a complete fixedruleone-marker sum, whereas arbitrary partialword diagnostics cannot.

Separately count reachable automaton/headstates at depths1..8 before selecting resourcecaps. E306's118,431 formula applies to the emptyruleautomaton; longer historicalrules may requireadditional automatonstates not determined by the firsttwo headletters. A frozen symbolic census can determine necessarycounts without modelprobabilities or outcomes, then justify a newcap before anyscoring. Do not rerun a guessed largebudget or claim memory/speed from dimensions alone.

## Plain-language explanation

**Question.** Can we independently check the whole calculation when spellingrules are added?

**Approach.** Group originals by which rules match their beginnings, then sum every remaining spelling through a separate source calculation.

**Findings.** None. This is a proposed reference, not executed code or a newly discovered rule.

**Limitations.** The source language and candidate rules remain supplied, and the special case has onlyone emitted symbol. It does not recover an unknown originalword or decipher Voynich.

**Next step.** Qualify complete rule-prefix partitions on artificial examples before a separately registered historical resource comparison.
