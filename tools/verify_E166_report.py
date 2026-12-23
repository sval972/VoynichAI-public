from pathlib import Path
from collections import Counter
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E166/v1');assert not (O/'report_validation.json').exists();p=Path('reports/E166_CAL_QUALIFICATION_FAILURE_REPORT.md');text=p.read_text(encoding='utf-8');ss=load(O/'source_summaries.json');c=[z for z in load('results/E159/v1/selected_cohort.json') if z['role']=='CAL'];t=load(O/'report_tables.json');expected=[[z['source_id'],c[i]['exact_documentary_key'][1],str(z['lines']),str(z['text_eligible']),str(z['geometry_ready']),str(z['ready_rows']),str(z['ready_reference_characters']),str(z['multiple_mask_pixels'])] for i,z in enumerate(ss)];assert t['rows']==expected and t['header'] in text and '## Plain-language explanation' in text and '**Reading transfer and reading-cost predictions were not evaluated.**' in text
for row in t['rows']:assert text.count('| '+' | '.join(row)+' |')==1
for z in load(O/'qualification_reason_counts.json'):
 C=load(O/z['source']/'line_contract.json');assert z['source_lines']==len(C) and z['eligibility_failures']==dict(sorted(Counter(k for r in C for k in r['eligibility']['reasons']).items())) and z['all_preserved_exclusion_or_geometry_reasons']==dict(sorted(Counter(k for r in C for k in r['reasons']).items()))
s=load(O/'summary.json');assert not s['full_evaluation_completed'] and not s['qualification_gate_pass'] and s['outputs']==0 and s['model_updates']==0;assert load(O/'validation.json')['status']=='pass';dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),numeric_table_cells=12,table_rows=2,reading_predictions_not_evaluated=True));print(load(O/'report_validation.json'))
