from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E174/v1');assert not (O/'report_validation.json').exists();s=load(O/'summary.json');M=load(O/'metrics.json');sources=load(O/'source_summaries.json');full=s['accuracy_evaluated'];p=Path('reports/E174_LITERAL_CAL_REPORT.md');text=p.read_text(encoding='utf-8');qrows=[[z['source'],z['lines'],z['original_ready'],z['literal32_eligible'],z['ready_rows'],z['ready_reference_characters']] for z in sources]
def metric(a,m,g):return next(z for z in M if (z['arm'],z['mode'],z['role'])==(a,m,g))
rows=[];arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine')
for a in arms:rows.append([a]+[f"{100*metric(a,'beam32',g)['CER']:.4f}%" if full else 'not evaluated' for g in ('cal01','cal02')]+[sum(metric(a,'beam32',g)['exact_lines'] for g in ('cal01','cal02')) if full else 'not evaluated'])
white=[[a,m,sum(metric(a,m,'matched_white:'+g)['nonempty_outputs'] for g in ('cal01','cal02')) if full else 'not evaluated',sum(metric(a,m,'matched_white:'+g)['decoded_codepoints'] for g in ('cal01','cal02')) if full else 'not evaluated'] for a in arms for m in ('greedy','beam32')];assert load(O/'report_tables.json')==dict(qualification_rows=qrows,reading_rows=rows,white_rows=white)
for row in qrows+rows+white:assert text.count('| '+' | '.join(map(str,row))+' |')==1
assert '## Plain-language explanation' in text
if not full:assert text.count('**NOT EVALUATED**')==4 and 'bookkeeping, not a model accuracy result' in text
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (p.parent/link).exists(),link
assert load(O/'validation.json')['status']=='pass';dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),qualification_numeric_cells=10,conditional_numeric_cells=28 if full else 0,conditional_prediction_flags_explained=True,table_rows=14));print(load(O/'report_validation.json'))
