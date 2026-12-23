from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E187/v1');assert load(O/'validation.json')['status']=='pass';s=load(O/'summary.json');p=Path('reports/E187_NESTED_REPETITION_QUALIFICATION_REPORT.md');assert not p.exists()
t='''# E187 — Nested literal repetition controls pass known-answer checks

2026-10-03. Invented texts only. Mathematical qualification, not a manuscript finding or decipherment.

## Question, method and results

Page vocabulary, line vocabulary and immediate word order are distinct. This study qualifies fixed controls that redistribute labeled word occurrences within page×length×boundaryrole or line×length×boundaryrole. Roles single/first/interior/last keep boundary geometry fixed. We count identical complete-token pairs at all within-line positions and at immediate same-line neighbors. There is no edit-distance rule, selected word, sound mapping or cross-line pair.

For a pair drawn without replacement from one stratum, equality probability uses the number of ordered equal-word donor pairs divided by the number of all ordered donor pairs. Separate strata are independently permuted, giving a corresponding cross-stratum probability. Summing rational expectations supplies a mean without assuming pair independence. Exhaustive occurrence permutations independently qualify the formula. Duplicate resulting texts remain in their correct occurrence weights.

| Invented case | Scope | Allocations | Observed all-pairs | Expected all-pairs | Observed adjacency | Expected adjacency | Word-movable slots |
|---|---|---:|---:|---:|---:|---:|---:|
'''
for z in s['results']:
 vals=[z['allocations'],z['observed']['all_pairs'],z['expected']['all_pairs']['value'],z['observed']['adjacent'],z['expected']['adjacent']['value'],z['word_movable_slots']];cells=[str(vals[0]),str(vals[1]),f'{vals[2]:.9f}',str(vals[3]),f'{vals[4]:.9f}',str(vals[5])];t+='| '+z['case']+' | '+z['scope']+' | '+' | '.join(cells)+' |\n'
t+='''
All24rational mean comparisons over553occurrence allocations are exactly equal, and all47line-control allocations preserve the all-pair count. All four registered control predicates pass. The between-lines case demonstrates clustering relative to a page control; the mixed-lines case demonstrates suppressed adjacency relative to a line control. Neither effect uniquely identifies meaning or a production mechanism. Mobility can be zero even when labeled duplicate occurrences can permute.

12scientific fixtures pass. The independent verifier reconstructs literal cases/roles/strata and every donor ledger, counts equality directly over pairs, and derives equality probabilities from explicit allowable donor-position pairs. It does not import production pair code or case helpers. Original draft arithmetic total653was corrected to553before registration/outcomes; draft versions remain preserved. No new storage events, native/global corpus reads, source acquisition or held-out exposure.

## Interpretation and limits

The all-pair statistic measures within-line repeated-token concentration; it ignores order. The adjacency statistic measures literal neighbor repetition, rather than near-copying or character-edge coupling. Length/role conditioning deliberately narrows what can vary; immobile support remains in reports. These source-free examples qualify arithmetic and named controls, not the assumption that real manuscript words are exchangeable or that transcribed words are historically correct. No covariance, variance, exact manuscript tail or semantics follow from an expected count.

## Plain-language explanation

**Question.** Can we tell the difference between words sharing a line and words being placed immediately next to copies of themselves?

**Approach.** We made short invented texts and tried every permitted rearrangement. One control keeps a page's words fixed; another keeps each line's words fixed. Both preserve word lengths and line-end roles. We checked a formula for the average against those complete rearrangements.

**Findings.** The formula matches exactly in all24comparisons. The examples show that line clustering and immediate repetition can differ, including cases with less neighboring repetition than the control expects.

**Limits.** These are invented texts, so no result yet describes Voynich. Even a later manuscript difference could arise from writing habits, grammar, layout or transcription rather than revealing a translation.

**Next step.** Separately register a TRAIN-only use of the existing sealed manuscript archives, with two-sided comparisons, fixed permutations, explicit mobility and correction for multiple comparisons. Keep reserved text closed and report all outcomes.

[Protocol](../experiments/E187_source_free_pairs_protocol_v1.md), [validation](../results/E187/v1/validation.json), [complete case results](../results/E187/v1/summary.json), [future design](../experiments/E187_design_brief.md).
'''
p.write_text(t,encoding='utf-8');lines=[x.split('|')[1:-1] for x in t.splitlines() if x.startswith('| ') and not x.startswith('| Invented')];assert len(lines)==12
for line,z in zip(lines,s['results']):
 vals=[z['allocations'],z['observed']['all_pairs'],z['expected']['all_pairs']['value'],z['observed']['adjacent'],z['expected']['adjacent']['value'],z['word_movable_slots']];cells=[str(vals[0]),str(vals[1]),f'{vals[2]:.9f}',str(vals[3]),f'{vals[4]:.9f}',str(vals[5])];assert [x.strip() for x in line]==[z['case'],z['scope']]+cells
for link in re.findall(r'\]\(([^)]+)\)',t):
 if '://' not in link:assert (p.parent/link).exists(),link
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_and_table_audit_sha256=sha(__file__),rows_verified=12,numeric_cells_verified=72,scientific_verifier='tools/verify_E187_source_free_pairs.py'));print(dict(report=p.as_posix(),rows=12))
