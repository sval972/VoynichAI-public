# E993 — How much edit-cost agreement follows from character totals?

22October2026 UTC. Register before implementation or new cache decoding.

## Plain-language question and distinct purpose

E991'sforecastFalse was wrong: all21,275changed accepted words have identical
unrestricted and annotation-respecting minimum costs. E992localized mandatory
span endpoints despite many internal path ties. These are conditional exact
facts, not meanings or physical glyph readings. How much of E991's cost equality
can already be proved from character totals plus the supplied annotation-path
upper bound, without another unrestricted word-order alignment search?

This diagnoses the strength of an unexpectedly complete real-control agreement.
It is not another decoder, whole-word inverse/collision study, wrong-key toy,
cost/threshold search or repetition of the Casebook alignment. The exact
character-count diagnostic is not in E991/E992aggregates. Completed Markdown
keyword review found E102'sdifferent transition-multiset theorem; it does not
answer this question. A keyword miss is not proof of novelty or independence.

## Fixed mathematical certificate

For original scalar strings a,b of lengths n,m, let C=sum_c min(count_a(c),
count_b(c)). With the SAMEmatch0/substitution/insertion/deletion1model,

L_length=abs(n-m) <= L_counts=max(n,m)-C <= D <= Dspan.

Any path has x exact matches and costs max(n,m)-x+min(deletions,insertions).
Since x<=C, the count bound follows. It is sharp if arbitrary permutations of
both strings are allowed: match all common counts, substitute the disjoint
residues and insert/delete the length difference. This is a theorem/owned
control, not a corpus permutation experiment or a claim of scrambled writing.

If L_counts==Dspan, the existing annotation path and count lower bound squeeze
the global optimum to the same cost. This proves cost equality WITHOUT a new
unrestricted word-order search. The supplied annotation upper bound STILL
uses the source's order and span structure; do not call the whole certificate
order-free or conclude order irrelevant. D-L_counts>0 shows an additional
literal ordering cost beyond the sharp count relaxation, not a historical cause.

For every accepted occurrence report exact lengths/C/bounds, original frozen
E991D/Dspan/status and differences. Classify complete original costs as
LENGTH_SUFFICIENT if Dspan==L_length; HISTOGRAM_ONLY_SUFFICIENT if the first
fails and Dspan==L_counts; otherwise NOT_CERTIFIED_BY_THESE_TWO_BOUNDS.
Preserve original cost-unassessed records as COST_UNASSESSED; never backfill
an old censored D even if a new bound could imply its value. Lower-bound failure
does not imply absence of another certificate or evidence of semantics.

PRIMARY: more than half of ALL21,275changed accepted occurrences are certified
by these bounds. ForecastTrue, based on local marked replacements and identical
surroundings; exact prevalence UNKNOWN. The denominator is fixed, with identity
controls separate. With c censored original costs and k established certificates:
True if2k>N; False if2(k+c)<=N; otherwiseNone. No post-result threshold or sample.
Report complete/censored, both certificate classes, uncertified counts, summed/
max original-D-minus-count-bound and positive-order-cost occurrences by every
original class. No p-value, population/accuracy/novelty or independent-vote claim.

## Inputs and prior exposure

Reuse exact E013private cache/public redaction and E991's separate complete
producer/reference NUMERIC ledgers. No new DP on actual source readings.

- data/processed/E013/v1/aligned_records.jsonl.gz,3648268bytes/SHA256
  3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d;
- results/E013/v1/alignment_inventory.jsonl.gz,8574947bytes/SHA256
  5561006c399ae50f22ab9ac56fb508d391195fb3c750c884ff74be405b0d3d69;
- results/E991/v1/run/producer_ledger.jsonl.gz and reference_ledger.jsonl.gz,
  EACH10754198bytes/SHA256
  af2028de76cdffaffd7ff069b5922f6add34afb98458f8e45f7e5487e3acc6d1;
  decoded59236274bytes/SHA256
  51acbccbf7572c665f184c408b8dd224e626ff632066d666ff3d5726538ceea2,
  63226rows each. Same bytes do not make two independent historical witnesses.

Bounded source-history lookups UNKNOWN_IN_INDEX_COVERAGE are retained. Manual
E013/E014/E273/E984/E989/E990/E991/E992review proves extensive DEVELOPMENT/
potentially pretrained exposure, not fresh/pristine/independent material.
The selected Old Norse edition0.9.9/later entity definitions remain conditional
editorial evidence. No source XML/entity/handbook/catalogue/image/network,
new tokenization, normalization, filtering, smaller cohort, native or holdout.

All63226records/59158accepted/4068excluded and21615spans remain in source order,
with37883unchanged/21275marked_changed/0marked_unchanged. Reconstruct every
accepted reading/outside chunk/span exactly. Check full public redaction and
every old numeric row's ordinal/ID/path/byte anchors/decision/class/reading/
reason/flag hashes, and complete original ledger frame against its receipt.
All source decisions/uncertainty/event identities survive. Private cache stays
ignored/local-only; old public/ledger files unchanged, no clone-cache promise.

## Separate implementations and bounds

A uses streamed gzip/strictJSON plus Counter intersections; B uses separately
bounded zlib-member/byte-line reading plus sorted-scalar two-pointer matching.
Keep Unicode/case/combining/PUA/NUL/CRLF literal, never emit a character table,
word, span text or source-character identity. A uses original roleproducer
numeric costs; B uses rolereference. Preserve each input separately and compare
complete output numeric/hash ledger bytes, not hash-only grouping. Shared
source/schema/JSON/zlib/hash/runtime/observer/serialization are disclosed.

Reuse qualified original source-frame validators, independently reconstruct
annotation strings and numeric-row bindings in both roles. Every original
nonnull D/Dspan must be a strict nonnegative int; original completeness/gap/
compatibility must be internally consistent. Assert L_length<=L_counts<=D<=Dspan
when both costs complete. Partial original costs stay partial. Source before/
after hash/complete CRC/EOF, duplicate IDs/JSON/nonfinite/surrogates refuse.

Compressed<=16MiBeach; decoded<=256MiBeach; JSONLline<=1MiB/LFterminated;
<=100000rows. Valid concatenated gzip members/terminalzeros retained. Peractor
numeric output<=96MiBlogical in deterministic lossless gzip; scope256MiB with
16MiBreserve, frozen tracked release<=48MiB incl existing reference inputs.
Worker240s/controller600s; expected sequentialCPU1–3minutes, memory<=1GiBestimate.
Notify before actual run, end/reap children, preserve partial ledgers/receipts
and safely checkpoint without original-scope rerun or source/cap rescue.

## Qualification and closure

Owned exhaustive short strings compare both bounds with full edit oracle and
explicit small independent-permutation minima. Check sharpness, length-only,
count-only, uncertified order cost, annotation-incompatible, identity/empty,
Unicode/combining/PUA/NUL/CRLF, original cost censors, strict type/gap/refusals,
mixed-counterexample/censor majority intervals and exact half threshold.
End-to-end fixtures must check old numeric-row correspondence/frame/SHA/count,
source reconstruction/redaction/classes/exclusions/duplicates/GZIP/CRC/UTF8/
JSON/line/caps, no source text leakage, immutable outer, complete ledger bytes/
missing/mutation/no-overwrite, both-position real failure/missing/deadline/
disagreement, fresh True/False/None/refusal, real4096ASCII presentation and
plain-language/runtime reports. Reuse qualified active-tools/inert-archive rule.

Local registration commit, OP007checked stages, qualification/freeze/localrelease
commit/terminal launch, sole actual diagnostic, one common<=4096ASCII aggregate
view/exact original return, plain-language report/exposure/state/session/seal/
localcommit. Honest partial/truncation, no shortened/rerendered/omitted-peek rescue.
Close this finite bound diagnostic after its result; no new weights, permutations
on corpus, candidate expansion, native transfer or field-identity assertion.

Preserve292closed/26originalpartials/E901/E933nonpasses and all old exact
absences/raw/checksums/witnesses/uncertainty/frozen results/splits/exposures/
47TRAIN28VAL26FINALclosed holdouts/LFS/map/unrelated work. Structural fit is
not translation; no language/key/meaning/decipherment. GoalACTIVE/about1%remaining,
latest79%, completion reserve. No push/publish/contact/cloud/provision/reset.
