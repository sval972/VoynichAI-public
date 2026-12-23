_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E735 — One controlled unknown visible-key search with lexical joining

16 October 2026. Register before case selection, implementation and key-search
outcomes. New lexical/phonological constraint mechanism; NOT a larger cap/prior/
window rescue of E697/E702 or a native Sanskrit claim. No new source/corpus,
protected text, model training, dictionary lookup, GPU/Azure/reset.

FIXED SOURCE: E732readyrecords and E7342257EXPOSED_TRAIN_TYPES_ORACLE,
same1468compactrules/known52unit alphabet. Select FIRST (case,block_ordinal)
E732changed block with oldfixed-provider count>0, exactE734global actualcount,
surface length40..120units inclusive and12..22distinct units inclusive. If
none, NOT_READY; no fallback/case change. Freeze exact selection/inputs before
any search. Sourceannotations uncertain, but this is an artificial cipher
of a literal known unit stream, not historical word-truth evaluation.

Ciphertext is the unitstream canonically renamed by FIRST occurrence to
integerlabels0..m-1. This equality-pattern renaming loses no information for
a bijective substitution family. Reference visiblekey maps those labels back
to sourceunits; unobserved plaintext units are NOT recovered/keyvariables.
Family assumptions: known unit segmentation, knownlanguage/alphabet/rules,
transductive vocabulary ORACLE containing sourcewordtypes; no givenwordorder,
wordcount, boundaries or multiplicities. These assumptions are NOT established
for Voynich. Researcher sees reference; deterministic solver interface does
not receive it. No claim of researcherblindness/security isolation.

Three CPU phases with separately frozen outputs:
A correctness qualification with tiny exhaustive allinjectivekey references.
B FULL_REFERENCE_KEY control supplied to same solver; must yield exactly ONE
visiblekey and E734global inverse labelled-analysis count for selectedsurface.
If Bfails/censors, stop unknown phase and preserve failure.
search_input (cipherlabels,m,52unitnames,unordered2257wordtypes,1468rules,caps),
never sourceplaintext/referencekey/providersequence files. Freeze C outputs
BEFORE reference comparison. No likelihood/ranking training or truekey hints.

Compile same finite lexical emissions as qualified E734. Patternindex by
incomingprefix and intrinsic emitted-symbol equalitysignature; compare to
ciphertext substring signatures. A candidate extends a partial injective
cipherlabel->plaintextunit map consistently. State=(cipherposition,incoming
prefix,partialvisiblemap). Emptyemission only zeroidentity nonempty-prefix->
empty; assert DAG rank(position,empty-prefix indicator). Allpositive emitted
transitions advancecipherposition. Last prefixempty. Terminal key fullybound.
No cascade/sourcewordcount/providersequence constraints.

Fixed traversal: depthfirst over newly created states, candidates LONGEST
emission first, then canonicalwordstring/ruleID. No learnedprior, wordfrequency,
oracleplaintext comparison or score. State/edge merging retains labelled
derivations; all accepted full visiblekeys deduplicated as assignments.

RESOURCE CAPS each phase600s includingcompile,10000states/100000edges per
search; compiler1000000records/1000000trienodes. No capincrease, secondcase,
alternative traversal/keydomain, languageprior or postoutcome rule rescue.
Preserve full explored graph/frontier/expanded flags/limitdecision. Checkpoint
graph each1000expanded states with frozeninput/code hashes; allinsideproject.
64MiB phase artifact budget. ExpectedCPUunder5min; no unattended longrun.

If graph completes, exactdistinctvisiblekey count and perkey labelled-analysis
counts. If capped, exactcounts=NULL, report only valid accepted-key/derivation
LOWER BOUNDS from the retained partial DAG. Recompute forward pathweights in
that DAG; never mislabel unexpanded frontier as no-solution. Retain all key
assignments, one path certificate per acceptedkey (compressed); do not choose
a preferred decipherment. Sourcekeypresence evaluated AFTER unknownfreeze.

P0 fixtures/independentgraph audit pass; fullknownkeycontrol equals E734count;
unknownworker has no reference input. P1 at leastone valid fullybound visiblekey
found withincaps. P2 sourcevisiblekey amongfound candidates. If Ccensored and
P2fails, SEARCH_INSUFFICIENT, not model/language rejection; knowncontrol proves
sourcekey feasible. If Ccomplete but sourcekeyabsent, correctness failure.
Report uniqueness only when Ccomplete. Multiple wordanalyses under one key
remain distinct from multiplekeys/meanings. No native/script/translation claim.

Fixtures: injective consistency, repeated-symbol patterns, nonbijective reject,
unknownwordboundaries/emptyright/zeroidentity, repeatedwordreuse, keydedup versus
analysiscount, complete/partialmap reference equality, graph/time/compilecaps,
partial-DAG lowerbound certificates and tiny allinjectivekeys/word-rule products.
Freeze code beforequalification; audit must not import unknownmatcher/search
helpers. Independently verify selection/renaming, compilebindings, everystate/
edge/acceptedkey/witness and DAG weights; for completegraphs check transition
completeness via separately computed repeat-distance patterns/unification.
For censoredgraphs certify retained lowerbounds only, not unexploredsolutions.
Check knownkey arm against E734 and independentknown-unit inverse count.

Plain-language report, source/exposure unchanged, local seal/commit. Close this
ONE case at statedcaps even if search insufficient; no genericciphertoy expansion.
