# E734 — Remove the supplied word sequence under explicit vocabulary oracles

16 October 2026, after E733 and BEFORE new inverse outcomes. Distinct known-unit
inverse control, not a larger E727toygrid, E732refit or E731readiness rescue.
No unknown key/native/language/translation/held-out-generalization claim.

INPUT: all534 unchanged E732records; score only its526READY cases, preserving
the8not-run dispositions. Use SAME fixed E730ASCII_SPACELESS1468rules plus
optionalidentity, known52unit alphabet, and originalactual/negative surfaces.
No new corpus/source, alias/normalization/rule/negative, globalDCSlookup,
frequency/ranking fit, GPU/Azure/reset. QAflagsemantics remainUNKNOWN.

TWO fixed vocabulary-oracle scopes:
LOCAL_TYPES_ORACLE: unordered unique unit-word types in that block's supplied
Uwords, NO order/count/multiplicity restriction supplied to decoder.
EXPOSED_TRAIN_TYPES_ORACLE: union of unique unit-word types in ALL526READY
blocks, sourcecase/group/pair/word-index origins and rawstrings linked. No
frequency pruning/weighting. Both are deliberately transductive vocabulary
ORACLES, not independent training dictionaries or historical word truth.
Originalwordforms/boundaries served to construct these vocabularies; only
unordered type sets reach the inverse decoder. Provider sequence is excluded
from search decisions, used AFTER search only for comparison/diagnostics.
Source annotation generation may involve corpus-wide lookup; no new protected
text is opened and no independent held-out lexical-generalization is claimed.

INVERSE RELATION: unknown nonempty sequence of words from the selected finite
lexicon, unrestricted reuse/multiplicity. Same disjoint incoming-prefix/outgoing-
suffix decomposition and empty-right internal/final rules as E732. Last outgoing
prefix empty. No known word count/boundaries, bagcounts, morphology, fullsplitter,
semantic ranking or sourcewordsequence hint. Count all LABELLED lexical-rule
analyses exactly, not distinct meanings, translations or wordsequences.

Compile candidate transitions per possible incomingprefix: each lexical word
and matching rule emits its retained middle+replacement. Preserve duplicate
rule labels. Discard only rules whose outgoingprefix starts no lexicon word.
Index emissions by a trie; sort candidates by emissionlength, canonicalword
string and ruleID. Zero emission only optionalidentity consuming an entire
nonempty incomingprefix; it resets incomingprefix toempty. Allother emissions
positive. Assert DAG rank (surfaceposition, empty-prefix indicator), so no
infinite invisible-word loop. Empty lexicon words/duplicate IDs/unknown units
reject. Empty word sequence never accepted.

Per vocabulary/surface query: exact reachablegraph/count, one canonicalfirst
word/rule/emission witness if positive. Perquery caps10000states/100000edges;
compiler caps1000000candidate records/1000000trie nodes. Explicit CENSORED/
countnull at cap, with limitdecision/counters/frontier summary, no unique/no-
solution inference. No capincrease, dictionary pruning or rescue. Retain
compiler input hashes/recordcount/index summary; independent audit rebuilds.

Providercomparison for ACTUAL targets: old E732count M is ALL derivations for
its supplied unit-word sequence. Since both oracle lexicons contain that
sequence's types, an exact inversecount N must satisfy N>=M. If M>0 and N==M,
the supplied unit-word sequence is unique RELATIVE TO THISLEXICON/RELATION
(may have multiple rule paths); if N>M, an alternative unit-word sequence
exists. M=0,N>0 means a reading alternative to the provider, not a proved error
or correct translation. Do NOTcall N the number of distinct wordsequences.

The first returned witness is chosen without provider information. Additionally
when N>M, attempt one alternative witness by excluding the providersequence
AFTER main search. This diagnostic may use a synchronized known-sequence
counter, separately capped10000states/100000edges; if censored preserve exact
maincount but mark the extra witness unavailable. Countdifference remains
the existence certificate. No posthoc ranking/choice of a preferred reading.

Reuse each fixed E732negative unchanged under BOTH lexicons. Negative acceptance
now tests flexibility without a supplied word sequence; it is still one
artificial control class, not a natural false-positive/translation error rate.

P0 correctness tests/independent exact audit pass and all exact actual N>=oldM.
P1 at leastone previous compatible target has N>M underEXPOSED_TRAIN_TYPES.
P2 at leastone previous incompatible target has N>0 underEXPOSED_TRAIN_TYPES.
P3 at leastone frozennegative has N>0 underEXPOSED_TRAIN_TYPES. These deliberately
probe ambiguity/flexibility, not improved prediction accuracy. Failures/censors
retained; no changes after results. Report allquery/status/quality/layer/identity
strata, provideruniqueness, witnessagreement, positiveactual/negativecounts,
and caps. Exposed annotation data not blinded linguistic truth.

Qualify with positive/negative/ambiguous lexical segmentation, source empty-
right rule, zeroidentity emission, repeated word reuse, emptysequence rejection,
duplicate IDs/words/unknownunits, compiler/query/diagnostic censors, provider-
sequence count subtraction, and tiny direct finite products bounded2*N+2words.
No new large toy sweep. Freeze code BEFOREqualification/inverse outcomes;
freeze outputs before independent audit. Verifier imports no producer inverse/
compiler helper, independently builds flat emissiondictionary and backward
counts using direct substring keys (producer trie/forwardreachablegraph).
Check every exactcount/mainwitness/providercomparison and alternate witness,
all source vocabulary origins and unchanged populations/negatives. Censored
queries retain no count claims; audit does not certify an unfinished search.

Expected localCPU1–5minutes/phase,600s/64MiB artifact cap; guard and checkpoint
each phase, retain partial run on failure. No long unattended run planned.
Plain-language report/localcommit. Close fixedscope; unknown sound/key/language
and semantic grounding remain separate future questions.
