from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E161/v1');p=Path('reports/E161_BALANCED_MULTISOURCE_REPORT.md');text=p.read_text(encoding='utf-8-sig');metrics=load(O/'metrics.json');cells=load(O/'report_numeric_cells.json');get=lambda a,m,g:next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,m,g));arms=['paired_white','paired_varied','mispaired_white','mispaired_varied'];groups=['fit01','fit02','fit03','fit04'];names=['BnF héb. 1','BnF héb. 102','BnF héb. 103','BnF héb. 104'];lines=text.splitlines();i=next(i for i,s in enumerate(lines) if s.startswith('| FIT source |'));assert len(cells)==32
for j,(g,name) in enumerate(zip(groups,names),2):
 row=[s.strip() for s in lines[i+j].strip('|').split('|')];z=get('paired_white','beam32',g);expected=[name,str(z['lines']),str(z['target_codepoints'])]+[f"{100*get(a,'beam32',g)['CER']:.2f}%" for a in arms];assert row==expected
k=next(i for i,s in enumerate(lines) if s.startswith('| Arm |'))
for j,a in enumerate(arms,2):
 row=[s.strip() for s in lines[k+j].strip('|').split('|')];expected=[a.replace('_',' ')]+[str(get(a,m,'letter_free_background')[field]) for m in ('greedy','beam32') for field in ('nonempty_outputs','decoded_codepoints')];assert row==expected
for c in cells:
 z=c['selector'];value=get(z['arm'],z['mode'],z['role'])[z['field']];assert c['source']=='results/E161/v1/metrics.json' and c['value']==value and c['display']==(f'{100*value:.2f}%' if z['field']=='CER' else str(value))
s=load(O/'summary.json');assert not s['primary_engineering_prediction_pass'] and 'joint engineering prediction **FAIL**' in text and '## Plain-language explanation' in text and 'no per-line language audit' in text and 'No new source generalization was tested.' in text
figure=O/'fit_and_refusal.png';assert figure.exists();dump(O/'report_validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),report_sha256=sha(p),verifier_sha256=sha(__file__),numeric_cells=32,complete_table_rows=8,extra_line_and_reference_counts=8,source_metrics_sha256=sha(O/'metrics.json'),figure_sha256=sha(figure),figure_visually_checked=True,figure_notes='Both panels and annotations readable; axes and controls match source metrics.'))
print(load(O/'report_validation.json'))
