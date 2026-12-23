from pathlib import Path
import sys,json,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E175/v1');assert not (O/'report_validation.json').exists();p=Path('reports/E175_NATURAL_CORNER_REPORT.md');text=p.read_text(encoding='utf-8');A=load(O/'annotations.json');M=load(O/'metrics.json');outputs=[json.loads(z) for z in (O/'outputs.jsonl').read_text(encoding='utf-8').splitlines()];arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');modes=('greedy','beam32');lookup={(z['index'],z['arm'],z['mode']):z for z in outputs};fields=('visible_writing_or_marks','edge_binding_or_outside_paper','faint_or_undecidable','apparently_writing_free_paper');summary=[[z['arm'],z['mode'],z['candidate_nonempty'],z['provisionally_writing_free_cases'],z['provisionally_writing_free_nonempty'],'assessable, provisional only' if z['provisional_refusal_assessable'] else 'unassessable'] for z in M];cases=[];margins=[]
for a in A:
 answers=[]
 for arm in arms:
  for mode in modes:
   z=lookup[a['key'],arm,mode];answers.append(' '.join(f'U+{cp:04X}' for cp in z['predicted_codepoints']) or 'empty');margins.append(dict(case=a['key'],arm=arm,mode=mode,selected_minus_empty_log_probability=z['selected_minus_empty_log_probability']))
 cases.append([a['key'],', '.join(k for k in fields if a['annotation'][k])]+answers)
assert load(O/'report_tables.json')==dict(summary_rows=summary,case_rows=cases,probability_records=margins)
for row in summary+cases:assert text.count('| '+' | '.join(map(str,row))+' |')==1
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (p.parent/link).exists(),link
assert '## Plain-language explanation' in text and 'does not establish that either answer is invented text' in text and 'original strict floating-point verifier failed' in text and load(O/'validation.json')['status']=='pass';dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),summary_numeric_cells=24,case_transcripts_checked=128,probability_records_checked=128,rows=24,zero_denominator_unassessable=True,failed_verification_preserved=True));print(load(O/'report_validation.json'))
