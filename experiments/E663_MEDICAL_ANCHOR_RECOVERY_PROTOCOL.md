# E663: supplied-word recovery and reading fresh medical composite-sign controls

Fresh DEVELOPMENT control experiment, dependent on complete auditedE662.
Artificial native signs map to1/2/4plaintext characters in C1/C2/C4, different
from old E644/E648direction. Uses known oracle WORDlabels, not discovered
Voynich meanings. No native transfer, failed-gate rescue or historical claim.

## Fixed input arms, no answer leakage into fitting

For each C1/C2/C4use K=0,1,2,4,8,16first labeled E662anchor pairs:18matched
query arms. Input pack contains ONLYquery/control IDs, original full native
unit inventory, public design plaintext-character alphabet, maximum expansion
1/2/4, and selected Kunit-sequence/plaintext pairs. No teacher values, unused
anchor labels, probe plaintext, scoring truth, greedy encoding recipe or
dictionary word alternatives are supplied to the recovery function.
The public alphabet is known for this known-language control, not a native
language identification. Root construction/source exposure already disclosed;
logical input separation is not double-blind research.

Add three fixed K4_WRONG_FIRSTnegative-clue arms. Replace only the first
plaintext label with the earliest DESIGNword(other than any original16anchors)
having the same literal length AND canonical character-equality pattern,
retaining all unit sequences and the other three labels. No alternate selection
if no such word: mark that arm NOTREADY and preserve reason. Teacher fails the
wrong pair; an alternate fitted key may still exist. Do not call a false-word
fit a solver correctness failure or automatically a correct reading.

Freeze generated query pack/selection/audit before fitting. Preserve exact labels,
source indices, teacher-omitted fields and wrong-label construction separately.
No selection by apparent solvability, unit coverage or later prediction outcome.

## Fixed model and solver

One injective native-unit->nonempty literal plaintext string of length1..Lover
the public design alphabet. No UDconstraint: a single composite sign and its
single-character signs may read to the same word. Global available codeword
count D=sum(A^j,j1..L)must cover ALLoriginal native units, including unobserved.
Old src/statistics/unit_expansion_crib.py::solve_cribs stays unchanged; wrapper
checks global capacity, then calls it with max_nodes250000,max_solutions256.
Any node/solution cap is CENSORED, even if valid witnesses were returned.
Complete zero excludes only that fixed supplied-word model. A returned partial
key assigns exactly observed anchor units, not the full inventory.
K0has one empty observed restriction and many full completions; never a unique
full key. D<count(units)is complete impossible before a local solver call.

Keep all returned observed-unit maps, counters, status and literal witnesses.
First returned map is the only first-map predictor, no truth-based selection/
repair/padding. Verify full completion capacity perm(D-b,M-b)for every partial.
COMPLETEone observed map is not a unique full key when unused assignments remain.

COMMON_OBSERVEDmap includes only observed unit/value bindings equal across ALL
returned solutions, and is available only if enumeration COMPLETEand nonempty.
It is a certified restriction of every fitted key under this artificial model.
No common-map claim from a censored list, nor automatic unused-unit filling
even if domain capacity could force one. K0common map empty and explicitly
unconstrained. This is not a set of jointly decoded words under guessed semantics.

## Predictions and scoring, only after recovery freeze

Use E662WORKER_INPUTprobe native-unit sequences; recover without reading probes.
Freeze all fitting outputs before any probe predictions or teacher audit.
Then generate FIRST_MAPand COMMON_OBSERVEDpredictions by literal map
concatenation, abstaining whenever a probe native unit is unassigned. Unavailable
certified map, no returned key and TEACHER_UNDEFINEDare separate statuses,
never silently dropped or scored as confirmed failures.

Score canonical encodings for all20000probe word occurrences per query; also
all-single SURFACE_ALIASencodings ONLYwhere different from canonical. Preserve
original source references, exact predictions, missing units, statuses. Report
both type and occurrence denominators by ANCHOR_TYPE/DESIGN_OTHER_TYPE/
NEW_AFTER_DESIGN, clearly one exposed work with repeated words/queries.
Teacher maps/answers enter only post-fitting audit/scoring, not fitting.
P1every witness satisfies every supplied word/global capacity.
P2every teacher-correct COMPLETEquery includes the teacher observed restriction;
all COMMON_OBSERVEDdeterminate probe readings then must be EXACT.
P3informed prediction: K16yields at least one exact NEW_AFTER_DESIGNreading
in each scheme using FIRST_MAP; may fail, no native transfer gate.
P4all unassigned units cause abstention, no arbitrary padding.
Wrong-word arms are scored separately, not expected impossible in advance.

## Scientific qualification and limits

Before medical fitting, qualify wrapper over all14binary unit words length1..3
x30binary plaintext strings length1..4 xL1,2,4 =1260single equations, plus
128seed663two-equation cases for each L=384, totaling1644.
Independent enumeration of all full injective keys over two units and all
binary codewords length1..Lchecks exact observed-restriction solution sets and
full completion counts. Use high qualification-only solution/node caps so no
censorship expected; mismatch/false known negative halts controls.
Fixtures include empty K0/nonunique full key, global inventory capacity,
solution/node censorship, wrong labels, partial observed maps, common observed
bindings only after complete enumeration, injective non-UDaliases and strict
abstention. Prediction code changes need scientific tests.

CPU<=600s/phase, <=256MiB outputs. Fixed21query ledger includes NOTREADYarms,
checkpoint each query, stop marker cache/E663_STOP_AFTER_CURRENT_QUERY.
Notify before sustained machine-bound work; no GPU/Azure needed.
Preserve all caps/failures/negative results. Freeze outputs before independent
literal/finite audit. Plain-language report and local commit. No native/protected
text/image, downloads, publication/contact, reset or closed-gate extension.

