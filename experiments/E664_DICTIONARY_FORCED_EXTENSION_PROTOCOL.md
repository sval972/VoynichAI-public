_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E664: sound dictionary extension, with an incomplete-resource control

Registered only after auditedE663. New known-source composite-sign DEVELOPMENT
experiment, not native transfer or an E648solver rescue. Ask whether unlabeled
word constraints safely extend common observed maps, and whether a finite
incomplete dictionary rejects an actually correct seed.

## Twelve frozen cases

C1/C2/C4 xseed from E663K4or K16COMMON_OBSERVED xdictionary:
FULL_MEDICAL=all36948E653literal source word types;
DESIGN_ONLY=the6104distinct E662design-prefix types, sorted literal Unicode.
No other resource, teacher-guided filtering or repair. Seed/input inventories,
public output alphabet and maximum chunk length1/2/4unchanged.
Seeds are source-label-derived conditional maps, not discovered native values.

Adaptation input: canonical artificial sign words for source indices20000..29999,
WITHOUTplaintext labels, teacher values or source sequence vocabulary answers.
Dictionary word TYPEstrings are a permitted lexical resource, not paired labels.
Deduplicate identical sign sequences only for identical constraints; retain all
occurrence/source references. Distinct sign words may share a plaintext word.
Do not impose word-type injectivity/UD. Unit codewords remain injective.

Prediction: indices30000..39999(10000occurrences), canonical plus different
all-single aliases, seed baseline and extended map. These windows were already
exposed/evaluated DEVELOPMENTinE663; this is not a newly hidden holdout.
Keep original source novelty roles plus new AFTER_ADAPTATION_TYPEindicator from
actual adaptation answers only in POST-FITscoring, never feature/input design.
Related source versions remain one work group. No source boundary/normalization
changes, selected exceptions or actual source correction.

## Propagation, necessary constraints and checkable traces

One constant injective native-unit->nonempty literal string length1..Lover the
public alphabet; global codeword capacity covers the ENTIREoriginal inventory.
Given current partial map, scan ALLadaptation sign-word TYPESin deterministic
tuple order each round:

- Zero unassigned units: its literal expansion must occur in the resource.
  Missing expansion certifies exclusion of this seed/resource model.
- Exactly ONEdistinct unassigned unit u(possibly repeated): compute all legal
  values for uthat make the word an exact resource member, preserving every
  existing binding/injective ownership/alphabet/length bound.
- Two or more distinct unassigned units: retain as unresolved, not evidence
  of fit/absence, and do not choose an arbitrary word/key.

For each u, intersect supports from ALLone-unassigned word constraints.
A singleton is forced under the model; no preferred first dictionary candidate.
Empty intersection excludes this seed/resource model. Two singleton units
forced to the same value contradict injectivity. Commit simultaneous forced
bindings ONLYafter a COMPLETEround with no contradiction. Never overwrite a
seed/earlier forced binding. Iterate<=64rounds; finite progress<=inventory size.

Initial support for a unit's first word is complete by source-word length
buckets, prefix/raw slicing and exact full expansion. Retain all initial values
and one original dictionary word ID per value. Later words filter the current
set by exact membership; retain evaluated word IDs and removed-value lists,
so no value eliminated twice needs duplicate storage. An independent auditor
checks complete initial support and every membership filter/removal, all fully
known words, forced singleton/intersection/collision and bound-map preservation.

Statuses: MODEL_EXCLUDEDwith a checked seed-relative proof; COMPLETE_WITNESS
only if every adaptation word is fully assigned and exact resource member
(global unused-unit capacity supplies an extension); PROPAGATION_STALLEDif no
new forced value but unresolved words remain; CENSOREDfor any round/check budget.
Stalled is not a fitted key or a proof of incompatibility. Multiunknown words
are not dropped from the full model; this method simply has not decided them.
Complete source relative-exclusion is not a language or teacher-key exclusion.

Resource caps per case:5000000candidate/membership checks,200000word steps,
64rounds; any cap preserves trace/last committed map and CENSORED(no negative/
forced singleton claim from unfinished support). CPUphase600s target checked
between bounded cases; checkpoint each case. Stop marker
cache/E664_STOP_AFTER_CURRENT_CASE. <=256MiB; notify before sustained CPU work.

## Qualification and predictions

Before medical use, all43injective partial binary maps on2units/6nonempty
binary codewords length<=2 x64subsets of{a,b,aa,ab,ba,bb} x16constraint subsets
of{[0],[1],[0,1],[0,0]} =44032source-free cases.
Enumerate all30full injective keys directly. Every MODEL_EXCLUDEDmust have
zero full extensions; every committed binding must agree with EVERYfeasible
full extension, and COMPLETE_WITNESSmust have one. Stalled may remain ambiguous
or globally inconsistent. Independently verify all support/refutation traces.
Fixtures cover repeats, source reuse under non-UD, batch ownership conflict,
empty resources/constraints, omitted dictionary word, multiunknown stalling,
budget censorship and seed preservation. No first-match forced-key shortcut.

P1FULLresource never rejects these true-teacher seeds; all committed FULLvalues
equal the teacher, which fits every adaptation word.
P2informed prediction: at least one FULLcase gains assigned units and exact
future readings over its seed; may fail, no native transfer gate.
P3informed prediction: at least one DESIGN_ONLYcase excludes its seed/resource
despite actual teacher-correct seed; this demonstrates resource-relative scope,
not a wrong exclusion proof. P3may fail.
P4all FULLdeterminate future extended-map readings exact, abstain on missing units.
No truth assurance for incomplete-resource conditional assignments.
Do not predict with an excluded model as if it had a valid decoder; preserve
MODEL_EXCLUDEDavailability separately from seed baseline and abstention.

Freeze code/qualification/input before propagation, outputs before audit/truth.
freeze before scoring. Report type/token/source roles and every failed/censored
case, no pooled causal/language ranking. Plain-language report and local commit.
No native/protected text/image, new download/GPU/Azure/publication/contact/reset,
optical extension or revision of earlier frozen scores.

