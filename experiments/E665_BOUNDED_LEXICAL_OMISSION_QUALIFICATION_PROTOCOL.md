# E665: source-free sound propagation with bounded dictionary omissions

AfterE664, qualify a new explicit model before any medical/native transfer.
E664's strict resource fails on real words missing from the finite dictionary.
Allow at most Bmissing DICTIONARYMEMBERSHIPS counted across DISTINCTnative
word TYPES; aliases are separate native constraints even if decoded identically.
OOVmeans outside the fixed resource, not linguistic nonsense or a reading error.
No new writing/word boundary, null, unit merge, decoder direction or key search.

Keep finite unit inventory, public plaintext alphabet, injective nonempty
unit codewords length1..L, fixed partial seed and original global domain capacity.
All native word types remain constraints. Source-word reuse is permitted;
no UDor native-word-to-plaintext-type injectivity assumption.

## A necessary global omission bound

At a current partial map, partition original native word types into:
fully known; exactly onedistinct unknown unit u(possibly repeated); multiunknown.
Fully known expanded words absent from resource contribute b0unavoidable misses.
For each ugroup of Nuword types, compute COMPLETElegal support set S_wfor each
word using exact finite dictionary membership and preserving existing bindings.

For codevalue cin union Uuof the group's supports, local misses
mu(c)=Nu-number of support sets containing c.
EVERYlegal codevalue outside Uuhas Nu misses. Preserve an explicit OTHERclass
of size (D-bound_units)-|Uu|, where D=sum(|alphabet|^j,j1..L).
No explicit string enumeration of a huge domain or arbitrary padding.
OTHERvalues already bound to another unit are excluded; all remaining global
codeword choices are legal at the fixed partial-map level.

du=min local misses across union values and nonempty OTHERclass.
LB=b0+sum(du)is a necessary lower bound on total misses because these word-type
groups are disjoint. Other unknown-unit ownership and multiunknown constraints
are relaxed, so LB<=actual misses for any full extension.
If LB>B(or b0>Bbefore all supports), MODEL_EXCLUDEDwith a checked bound proof.
For a candidate c, it remains possible only if LB-du+mu(c)<=B.
OTHERis allowed only if nonempty and LB-du+Nu<=B.
A unit is forced ONLYif exactly one explicit union value survives and OTHERis
NOTallowed. No claim of forcing from a union singleton when an unrepresented
codevalue remains legal. Two forced units sharing a value contradict injectivity.

Commit simultaneous forced bindings after a complete round, never overwrite.
Iterate<=64rounds; preserve all supports, counts, OTHERsizes/bounds and forces.
COMPLETE_WITNESSonly when all word constraints fully assigned and actual misses<=B,
plus unused global codeword capacity. PROPAGATION_STALLEDmakes no fit/negative
claim. Any support/budget cap CENSORED, last committed map preserved.
No score maximization/majority vote, probability, outlier selection after fitting,
clue repair, empty-codeword exception or claim every dictionary gap is an error.

## Qualification and predictions

All43partial binary injective maps on2units/6length<=2codewords x64resource
subsets of{a,b,aa,ab,ba,bb} x16constraint subsets of{[0],[1],[0,1],[0,0]}
xEVERYB0..number_of_selected_native_types =132096questions.
Independent enumeration of ALL30full keys checks exact bounded-miss feasibility.
Every negative must have zero extensions; every forced binding must occur in
every feasible full key; every COMPLETE_WITNESSmust have at least one.
Audit complete local supports, miss counts, OTHERcardinality, bounds and
all preserved original word/type memberships without producer imports.
At B0 compare status/final bindings to qualifiedE664strict method on all44032
corresponding questions; differences must be explained as mathematical bugs/
scope differences, never hidden revised outcomes. Original experiment unchanged.

Additional1024fixed-seed L1/L4cases: same E664branch inputs but choose Bby fixed
seed665104/665404uniform0..word-type-count. Re-enumerate all binary full keys;
include explicit long repeated4-character value and OTHERsingleton-blocks-force
fixtures. Main source-free targetcases132096+1024; qualify before any large use.

P1no false exclusions/invalid forces; P2positive certificates/OTHERbounds complete;
P3B0parity with E664strict method; P4increasing Bmust not EXCLUDEa previously
feasible full key, checked against exact key sets. No prediction that this
relaxation recovers a real key or that a larger Bwill improve useful coverage.
A later transfer registration must state its omission budget source. An oracle
count of missing types is additional information, never a real native prior.

CPU600s/phase, <=256MiB outputs, checkpoint cases, stopmarker
cache/E665_STOP_AFTER_CURRENT_CASE. Preserve every failed/censored result and
all originalE664artifacts. Plain-language report/local commit. No medical/native
outcomes in qualification, no protected source/image, GPU/Azure/download/
publication/contact/reset or closed-gate rescue.

