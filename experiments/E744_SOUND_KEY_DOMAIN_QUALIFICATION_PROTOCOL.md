# E744 — Sound relaxed-path and injective-domain pruning, source-free qualification

16 October2026. Register before implementation/results. NEW pruning mechanism,
not larger keysearch cap, changed traversal/prior, E735retry or nativeassumption.
Qualification ONLY fixed finite source-free cases, no natural wordlist/cipher,
sourcecorpus/protectedtext/image/metadata-origin or referencekeyfiles.

Given known alphabet/finitewordtypes/joiningrules and anonymouscipherlabels, build
a relaxed position/pending-prefix DAG. Candidatewordemissions preserve local
equalitypatterns and obey current cipherlabel->unitdomains, but occurrences in
different words neednotyet agree globally. Backwardco-reachability is computed
before retaining rootreachableedges; emptyemission rank handled explicitly.

For eachcipherPOSITION, collectunit support across ALLroot-to-terminal viable
edgescoveringthatposition. For eachLABEL, intersect supports across itsoccurrences.
Every trueglobalkey/path survives. Then retain onlylabel/value pairs belonging
to at leastone fullinjectivematching ofdomains. Matching is a necessaryconstraint,
not proof of a commonwordpath. Iterate these2soundconstraints tofixpoint orcaps.
Ifcomplete relaxation hasno path/emptylabeldomain/no perfectmatching, a NO_KEY
certificate for thesuppliedfinitefamily is valid. FIXPOINTwithnonemptydomains is
NOT a solution oruniquenesscertificate. No probabilities/likelihoods/ranking.

Graphcaps10000backwardcells ANDreachable states,1Mretainededges;8passes,60s.
Incompletegraphs NEVERsupplynegative/pathsupportpruning. Return last fully
certifiedstage domains, preserve incomplete table/graph/cursor and allcompleted
stage traces. No capraise afteroutcomes. These are relaxation resources, not
equal-budget comparisons to E735's assignmentstates. Compiler caps1Mrecords/nodes.

Qualify a separatelynamed copy of the oldunknownkeysolver with ONLY optional
domainmembership/complete-relaxed-edge filters added. OriginalE735code frozen
unchanged; originalbatchtraversal/state10k/edge100k unchanged. Copy/diff receipt
beforetests. A missing/censoredrelaxation gives no edgefilter; never use a partial
graph as an exclusionmask. All globalinjectivekey checks stillrequired.

Fixed case matrix (alphabets abc except A=ab; rules shownu|v->w):
A W={a,b}, C=01, R=none;
B W={a,bb}, C=00;
C W={a,ab,bb}, C=00;
D W={a,b}, C=0, R=a|a->c;
E W={a,b}, C=00, R=a|empty->c;
F W={ab}, C=00;
G W={ab,ba}, C=010;
H W={a,bb}, C=01;
I W={ab,bc,ca}, C=0102.
No altered/replacementcase ifaqualifierfails. I specificallychecksthat local
pathsupport+injectivedomains canremainconsistent while no fullkeyexists.

P0 every key from independentallinjectiveassignment+literalword/rule recurrence
survivesallcertifieddomains/edgefilters; prunedandunpruned completefinitekeysets
equalexactreference. P1 at leastone fixture loses impossible domainvalues.
P2 I staysrelaxationFIXPOINT yet has no actualkey (honestouterapproximation).
Intentionaltime/cell/edge/passcensors returnhonestranges/lastcertifieddomains,
not no-solution. Fixtures alsoemptycipher/zeroidentity/emptyright, repeatedlabels,
initialdomains/Hallconstraints/inputvalidation, compositionaliteration and maskuse.

Saveinputs/compiledrecords/allstagetraces/DAGs/domainremovals/keycertificates and
directreferencekeysets. Independent checker importsnoproducerpruner/search helpers:
rebuildword/ruletransitions, allsmallinjectivekeys, graphs/supportintersections/
matchingpruning andkeycertificates. No claim ofcipherbenchmark/newlanguage/native
recovery; no expansionofoldgenericwrongcribgrid. Plainlanguage report, stagefreeze,
scientifictests, clean guards/localcommit. CPUexpectedseconds<60s, <16MiBoutputs,
noGPU/Azure/network/install/reset. Freshnaturalcontrol needsseparate registration;
E735case excluded fromanysubsequentuse. Close qualification matrix afteraudit.
