from pathlib import Path
from collections import Counter
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E258/v1');s=load(O/'summary.json');v=load(O/'validation.json');rows=load(O/'native_fixed_cases.json');assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E258_cut_necessity.py') and (v['fixtures'],v['independent_partition_cases'],v['independent_barrier_subset_checks'],v['independent_native_records'],v['independent_native_cuts'],v['original_both_witness_references'])==(87,171990,1175706,6,44,50)
g=[check_guard(t) for t in ('E258_cut_necessity_v1','E258_independent_cut_necessity_v1')];table=[];mandatory=[];nativesupported=nativegaponly=0
for row in rows:
    r=row['result'];c=Counter(a['role'] for a in r['cut_roles']);table.append(f"| {row['locus_id']} | {row['model']} | {r['total_labelled_paths']} | {r['minimum_crossed_cuts']} | {c['MANDATORY_CROSSING']} | {c['OPTIONAL_CROSSING']} | {c['NEVER_CROSSED']} | {c['NO_COMPLETE_PATH']} |")
    nativesupported+=bool(r['total_labelled_paths']);nativegaponly+=bool(r['minimum_crossed_cuts'])
    for cut in r['cut_roles']:
        if cut['role']=='MANDATORY_CROSSING':mandatory.append(dict(locus_id=row['locus_id'],model=row['model'],cut_index=cut['cut_index'],left_token=r['original_tokens'][cut['left_token_index']],right_token=r['original_tokens'][cut['right_token_index']]))
table='\n'.join(table);joint='PASS' if s['joint_descriptive_pass'] else 'FAIL';x=load(O/'sourcefree_summary.json')['illustrations']['positive_minimum_no_mandatory'];gates='\n'.join(f"| {k} | {'PASS' if value else 'FAIL'} |" for k,value in s['predictions'].items());p=Path('reports/E258_CUT_NECESSITY_AND_FIXED_PILOT_REPORT.md');assert not p.exists();p.write_text(f'''# E258 — A required crossing count need not identify a required gap

2026-10-04. All correctness checks pass; joint descriptive predictions **{joint}**. The exact source-free inventory contains{s['sourcefree_totals']['positive_minimum_no_mandatory_cases']}cases where every complete path crosses at least one recorded gap, yet no individual gap is crossed by every path. E256's minimum number and one chosen partition must therefore not be read as proof that those particular gaps are mandatory.

## Exact question and qualification

For a positive-path literal component graph, every complete path either passes the vertex at a recorded cut or has exactly one edge spanning it. Avoiding-path count is forward[cut]*backward[cut]; crossed-path count is total minus avoiding. The separate complete-path sum over viable crossing edges must agree. Mandatory means avoiding zero and total positive; optional means both positive; never means crossing zero and total positive. A zero-path line is NO_COMPLETE_PATH, **not** vacuously mandatory. An integer histogram counts labelled paths by total cuts crossed, including edges crossing multiple cuts.

All63nonempty subsets of a,b,aa,ab,ba,bb,126binarystrings oflength1–6, and every retained-cut subset were tested:171990book/string/cut-set cases. One-letter pieces have two distinct label choices, two-letter pieces one. These labels are arithmetic multiplicities, not sound values. Independent interval-partition enumeration reproduces each entire histogram, minimum and every cut role/viable edge count. Independently imposed barrier subsets agree on1175706restricted path counts. No probability or distinct-whole-text count is claimed.

The first retained illustration has literal string `{x['text']}`, bookmask{x['book_mask']}, recorded cuts{x['result']['recorded_word_cuts']}, minimum{x['result']['minimum_crossed_cuts']}, with no individually mandatory cut. Full illustrative paths/counts are retained in sourcefree_summary.json; the focused scientific fixture supplies the simpler alternatives ab+c versus a+bc. Such ambiguity is a mathematical possibility, not an estimate of its prevalence in the manuscript.

## Exactly three old source-guided pilot lines

Only the three E255failure-slot complete retained concordant lines entered, selected in that earlier image pilot before E258outcomes. Both witnesses' unchanged50original reference dictionaries are saved, with identical literal tokens evaluated once perbook: sixrecords/44cut records. No replacement or favorable new line, witness merge, fullnativeaggregate, new image inspection or correction.

| Retained line | Book | Labelled complete paths | Minimum cuts crossed | Mandatory cuts | Optional cuts | Never crossed | No complete path cuts |
|---|---|---:|---:|---:|---:|---:|---:|
{table}

{nativesupported}/6line/book records have a complete counterfactual path;{nativegaponly}/6require positive crossings. These are three adaptive physical lines from two groups, not sixindependent passages. The source-free ambiguity incidence above does not transfer to them. Mandatory-gap locators, if any, are saved separately without plaintext labels; unsupported records yield no physical crossing requirement to inspect. Minimum None records explicitly remain unsupported.

E255's visual assessment remains unchanged: firsttwo source-guided candidate groups have visible neighboring gaps but exact minim counts/units are unresolved; the third mark's standalone status/extent/boundaries remains unresolved. Even a model-mandatory crossing at a visible gap would describe a component requirement, not disprove the existence of that gap. A writing system could distribute a component across a physical space, or the fixed table/reading could be wrong. Distinguishing those alternatives requires independent physical and historical evidence, not automatic word joining.

## Predictions and independent audit

| Frozen descriptive prediction | Result |
|---|---|
{gates}

All87overlapping fixtures pass:14new contracts plus73retained boundary/diagnosis/graph fixtures. Production forward histogram/cut-role arithmetic is independently checked with exhaustive small partitions/barrier DPs. For sixnative records, independently rebuilt E201books, whole-codeword forward/backward arithmetic, polynomial convolution and per-cut forbidden-edge DPs agree. All50both-witness references match original E255and both separate E256view records; total/zero-crossing/minimum counts match E256exactly. All44cut roles/edgecounts, splitTRAIN, source hashes, predictions and prior seals pass. Large native partitions are not exhaustively enumerated, and visual judgments are not independently verified by this arithmetic.

Guarded primary{g[0]['seconds']:.2f}s/audit{g[1]['seconds']/60:.2f}min; no physical storage events. Alloutputs remain project-local. No new corpus/image download, nativevalidation/test/CAL/FINAL, spelling/table repair, sound/key/sourcefit/semantic interpretation, GPU, Azure, reset, contact or publication.

## Decision and next step

Retain cut-specific roles, with zero-path and optional cases explicit. Do not infer necessity from one lexicographically chosen E256certificate. The specific fixed-table barrier relaxation is now characterized on these old pilot lines; broader grammar adoption remains unsupported and the original E205strict gates stayfailed. Prioritize independently justified writing-unit evidence and externalsemantic predictions, while E257/E259separately test practice key-search basins and source-order sensitivity. A larger native image or grammar proposal needs a new frozen physical question and sampling rule.

## Plain-language explanation

**Question.** If a table needs to cross a space to fit a line, can we tell which space it must cross?

**Approach.** We counted all permitted paths and checked each stored space separately. We first tested the arithmetic exhaustively on tiny generated strings, then on the same three manuscript lines already inspected.

**Findings.** Sometimes a crossing is required somewhere, but different paths cross different spaces. The table distinguishes unavoidable crossings, optional ones, and lines that still have no permitted reading.

**Limitations.** These are requirements of a fixed practice table applied to a transcription. They do not establish the writer's units or the meaning of the line; uncertain handwriting stays uncertain.

**Next step.** Use exact requirements only as explicit diagnostic questions, and seek independent evidence for the physical writing units before proposing a decipherment.

[Protocol](../experiments/E258_cut_necessity_protocol_v1.md), [fixed cases](../results/E258/v1/native_fixed_cases.json), [generated inventory](../results/E258/v1/sourcefree_summary.json), [audit](../results/E258/v1/validation.json).
''',encoding='utf-8');dump(O/'mandatory_gap_locators.json',mandatory);dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),table_rows=6,native_supported=nativesupported,native_gap_only=nativegaponly,mandatory_cut_locators=len(mandatory),plain_language=True,no_new_visual_adjudication_or_vacuous_necessity=True));note=f'E258 cutnecessity mathPASS/descriptive{joint}:171990enumeratedcases/1175706barrierchecks,positive-minimum without mandatorygap{s["sourcefree_totals"]["positive_minimum_no_mandatory_cases"]}cases. Sixunchangedpilotrecords/{nativesupported}supported/{nativegaponly}gap-only,44cuts/50originalrefs/87fixtures exact;no physicalunit ortranslationclaim.'
n=seal('E258',p.as_posix(),note,['src/statistics/component_cut_necessity.py','tests/test_component_cut_necessity.py'],'exact cut-specific roles and crossed-cut histogram; three adaptive old source-guided pilot lines, no new image adjudication');print(dict(status='sealed',paths=n,native_supported=nativesupported,native_gap_only=nativegaponly))
