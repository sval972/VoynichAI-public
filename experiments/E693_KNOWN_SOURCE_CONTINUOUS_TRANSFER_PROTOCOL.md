# E693: constructed known-source continuous-text transfer with explicit oracle anchors

E692qualifies finite common-key/W+inference. Transfer only to mechanically
encoded existing medical DEVELOPMENT text, not an authentic historical key
recovery or native use. Old wordaligned coverage cyclesE662–667 remain closed;
this tests a different unknown-boundary model, with no coverage-budget sweep.

Source: unchanged E653acceptedWORD sequence of LR077JK009278. DESIGNdictionary
and letter frequencies from exactly sequenceindices0..19999, frozen before
selected later values. FULLdictionary is unchanged E653full development word
inventory, explicitly ORACLE same-work coverage. Whole source already exposed;
not new blind VAL/FINAL. Fixed windows:indices20000..20023 and30000..30023,
24consecutive WORDcandidates each. Preserve all raw spans/word boundaries;
joining their letter projections is an explicit constructed control, not a
new historical continuous transcription. Never resample/replace a difficult
window. DESIGNalphabet must cover every selected character; otherwise retain
NOT_READY_UNSEEN_LETTER without expanding from probe.

Mechanical encoders, no changes after results:
LITERAL_ONLY: seeded private one-unit perletter bijection.
LITERAL_NULL: samelettermechanism, insert fixed nullunit after every4plaintext
characters; NULL preserves letter memory.
LITERAL_NULL_COPY: asabove, emit fixed COPYunit instead of literal unit for
each immediate repeated plaintext character, including across removed word
gaps. Copy eligibility is full DESIGNalphabet, not a historical consonantclaim.
First character is literal. Preserve actual COPY/null counts; zeroCOPY yields
no claimedCOPYcapability, no newwindow. Private labels are abstract fields, not
Voynich glyphs. Seed693codebooks fixed before encoding, paired across vocabulary
and anchor conditions; solver receives no seed or cross-query key state.

Anchorconditions K0/4/8/ALL: withhold the firstKDESIGNletters in decreasing
DESIGNfrequency (Unicode tieorder), ALLwithholds everyletter. Allremaining
literal mappings supplied as singleton domains: strong ORACLE key knowledge,
not independently discovered anchors. Domains for unknown observed units
contain ALLwithheld DESIGNletters, including those unobserved in that window,
plus NULL/COPY actions allowed by the encoder family. Special-role units are
not given their true action; severalunits maychooseNULL/COPY. Nonemptyliteral
values mustbedistinct. Exact teacheraction is guaranteedinitsdomain; inputs
are onlyobservedunitdomains, no unobservedkeypadding. Knownunobservedletter
anchor values remain excluded from unknownliteral pool as explicitoracle
alphabet knowledge. Report observed versus fullalphabetkeyscope separately.

Ciphergap annotations after every3encodedunits, independent of trueplaintext
wordcuts. Decoder lexical boundaries emitnocharacters/preservememory. Compare
E692continuous inference and its gapalignedcomparator, no modifiedsolver.
Two windows×threeencoders×fourK×twolexica=48pairedqueries, allretained.
Searchinputs isolated from truth/sourcewordcuts. Inputbuilder necessarily uses
teacherfor encoding/oracle domains, disclosed; algorithm receives neither
teacherkey nor target/order. Freeze query/truthroles and outputs beforeevaluation.

Perquery100000nodes, phase600s/256MiB, marker
cache/E693_STOP_AFTER_CURRENT_QUERY. Save completed result perquery, including
allfoundmaps/frontiers whennodecapped. No capraise/newanchor/dictionary/model/
window/gap tuning. Totalphasecut retains unprocessedqueries, never discard
uncertainty. CPUexpectedseveralminutes; notifyuser withcap/storage/checkpoints.

Evaluate true observed-map membership/recovery separately from distinctstring
recovery and originalsegmentation. FULLteacherletters mustbelongW+; evenifsearch
capped, known teachercompatibility proof is not algorithmicrecovery. DESIGNOOV
originalwords neednotexclude teacherletterstream: W+mayadmitanothersegmentation.
Report originalwordcoverage, whether intendedwordcuts areadmitted, exact
segmentationcount underteacherstream, everycompatiblewrongkey/string, aligned
comparator, nodecensors and unprocessedqueries. A uniquely compatiblewrongkey
inFULLcontradicts guaranteedteacherfeasibility and is acorrectnessfailure.

Newencoder/domain/preparationcode requires>=12sourcefreefixtures beforetransfer.
Keep E692solver frozen. Independentaudit reconstructs DESIGNaudit/counts,
allselectedrawbytes, seeded codebooks/actionfields/gaps/domains/teacherroundtrip,
allcompatiblepath/wordsegmentationcertificates and evaluation/censors. For
strongly anchored small candidate spaces, independently enumerate complete
maps/boundaries; forallotherqueries independently replay a separate prefix-
feasibility search with a different word-position representation under exact
savednodebudget, or auditallfoundproofs and leave completeness unconfirmed.
Do not label unaudited completeness asrecovery. Freezeoutputs beforeaudit.

P1mechanicalroundtrip/source/domains/no-target-leakage; P2FULLtrue map cannotbe
excluded by completecorrectsearch; P3allfoundmaps/certificates/evaluations
independentlyverify. No recoveryrate predicted. No native/protected/newsource/
image/LM/GPU/Azure/install/contact/publication/reset. STOPDisk154/NTFS140.
Plain report/state/seal/localcommit. No latercap/gridrescue ontheseinputs.
