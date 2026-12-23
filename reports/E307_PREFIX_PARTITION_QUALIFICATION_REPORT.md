# E307: complete one-marker rule-prefix partition reference

Independent exact-original/labelled-path audit PASS; 4/4 registered gates PASS,64probability/moment vectors and8scientific fixtures pass. The new reference is binary64approximate, not an exact/global-error-certified decoder. [Protocol](../experiments/E307_prefix_partition_qualification_protocol.md); [validation](../results/E307/v1/validation.json). No historical/native/protectedtext enters this source-free qualification.

## Complete reference decomposition

A one-codepoint observation has exactlyone emitting writingaction. Background consumes a wholeoriginalword oflengthk<=B, a matchingrule consumes its exact fullspelling, or a literal consumes the observation's singlecharacter. The startingdenominator includes everyrule whose spellingmatches the original's prefix, even if it emits anotherunit. Group backgroundsource mass by(length,completeprefixrulemask), weight by epsilon/(1+M*k*epsilon+allmaskweights), then add distinct wholewordrule/literalpaths with the same properdenominator. Same-spelling/different-unit labels and three-way collisions remain distinct.

A forwardtrie traces only ruleprefixes. Every EOStermination adds its sourcewordmass to the currentmask. A letterdiverging from alltriechildren permanently rules out everylongerprefix, so every remainingcontinuation belongs to thatmask. Source backwardstopping kernels sum allt-more-character/EOS paths by their order-two contexts. This partitions allbounded inverseoriginals, including unobservedvocabularywords, without dictionaryconditioning or source-length renormalization. Full background/rule/literal/opportunity and lengthmoments follow from contributionmasses. One-action/opportunity and consumedlength conservation are checked.

Source counts/smoothing are exact before declared binary64 conversion. Complete source rows mustremainpositive/normalized. Positive prefix/terminal/continuation/writingmass below representable range raises numericalfailure; it cannot masquerade as unsupportedinput. Truly unsupportedqueries have no literal/unit/rulepath. Emptyquery is sourceEOS at BOS. This reference does not choose a mostprobable originalword or identify an unknown rule/source.

## Qualification and retained limits

Sixty original controls reuse twoE295artificial sources/fivewritingchannels×empty/a/b/x/y/z; fourUnicodecontrols include literal and composite-unit/nonmatching-rule effects. 462 complete exactforward originalterms and480 explicit sourceword/mask bindings are checked independently without trie/backward/producerprobabilityimports. Maximum absolutepartitionerror5.55e-17 versus1e-12limit; probabilityerror5.55e-17, logerror6.22e-15, normalizedmomenterror1.11e-16 versus1e-10limits. Normalization/action/length conservation1e-9; no thresholdchangedafteroutcomes.

Eightfixtures cover nested/nonmatchingprefixes, sharedspellingdifferentlabels, collisions, Unicode/empty, unsupported/longquery, invalidmodels, underflowfailure and fullpartitionmass. This qualifies the algebra/referenceimplementation onsmallcontrols; it doesnot guarantee historicalcost or certify longgraph rounding. Approximate equalities are explicitly separate from allpreserved exactresults.

Registered gates:

- all64_probability_and_moment_vectors_within_frozen_limits: **PASS**.
- all480_partition_words_EOS_normalization_conservation: **PASS**.
- all8_fixtures_and_positive_underflow_refusal: **PASS**.
- operational_300seconds_1GiB: **PASS**.

Producer0.157s, peak30.7MiB; numericalaudit0.120s; closedguard walltimes2.898/41.836s. 34,919 earlierhashes intact, no storageevent. CPUonly/noGPU/Azure/downloads/fitting/native/protectedcorpus/publication/contact/reset.

## Next decision

Register historical fixedTOP1prefixpartition/reference resources and a separate symbolic reverseautomaton/headstatecensus before selecting larger budgets. E306 complete backgroundone-marker result remainsvalid, but emptyrule118,431stateformula cannot be assumed for longerrules. Historical source/literals/markers and proposedrules wouldremain supplied; no language/key/sound/native meaning follows from this reference qualification.

## Plain-language explanation

**Question.** Can we check the whole probability calculation when spellingrules are included?

**Approach.** Group possibleoriginals by matchingrulebeginnings, count every remaining spelling through the source, and compare with exact enumeration onsmall examples.

**Findings.** All64answers and8tests pass with errorsbelow the limitschosen beforetesting.

**Limitations.** The language andrules are supplied and arithmetic isapproximate. This doesnot recover anunknownword or decipherVoynich.

**Next step.** Measure the fixedhistoricalrule case and its required searchstates before another resource run.
