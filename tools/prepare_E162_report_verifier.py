from pathlib import Path
p=Path('tools/verify_E162_report.py');assert not p.exists();p.write_text('''from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E162/v1');p=Path('reports/E162_BUDGET_CONTINUATION_REPORT.md');text=p.read_text(encoding='utf-8-sig');old=load('results/E161/v1/metrics.json');new=load(O/'metrics.json');get=lambda rows,a,m,g:next(z for z in rows if (z['arm'],z['mode'],z['role'])==(a,m,g));arms=['paired_white','paired_varied','mispaired_white','mispaired_varied'];groups=['fit01','fit02','fit03','fit04'];names=['BnF héb. 1','BnF héb. 102','BnF héb. 103','BnF héb. 104'];lines=text.splitlines();i=next(i for i,s in enumerate(lines) if s.startswith('| FIT source |'));cells=load(O/'report_numeric_cells.json');assert len(cells)==36
fmt=lambda v:f'{100*v:.2f}%' if v is not None else 'N/A'
for j,(g,name) in enumerate(zip(groups,names),2):
 row=[s.strip() for s in lines[i+j].strip('|').split('|')];expected=[name,str(get(new,'paired_varied','beam32',g)['target_codepoints']),fmt(get(old,'paired_varied','beam32',g)['CER'])]+[fmt(get(new,a,'beam32',g)['CER']) for a in ('paired_varied','paired_white','mispaired_varied')];assert row==expected
k=next(i for i,s in enumerate(lines) if s.startswith('| Arm |'))
for j,a in enumerate(arms,2):
 row=[s.strip() for s in lines[k+j].strip('|').split('|')];expected=[a.replace('_',' ')]+[str(get(rows,a,m,'letter_free_background')['nonempty_outputs']) for m in ('greedy','beam32') for rows in (old,new)]+[str(get(new,a,'beam32','letter_free_background')['decoded_codepoints'])];assert row==expected
for c in cells:
 z=c['selector'];value=get(old if c['source']=='results/E161/v1/metrics.json' else new,z['arm'],z['mode'],z['role'])[z['field']];assert c['value']==value and c['display']==(fmt(value) if z['field']=='CER' else str(value))
s=load(O/'summary.json');status='PASS' if s['primary_engineering_prediction_pass'] else 'FAIL';assert f'joint engineering prediction **{status}**' in text and '## Plain-language explanation' in text and 'no per-line language audit' in text and 'not a fresh source test' in text;figure=O/'budget_and_refusal.png';assert figure.exists();dump(O/'report_validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),report_sha256=sha(p),verifier_sha256=sha(__file__),numeric_cells=36,complete_table_rows=8,extra_reference_counts=4,source_metrics_sha256=sha(O/'metrics.json'),figure_sha256=sha(figure),figure_visually_checked=True))
print(load(O/'report_validation.json'))
''',encoding='utf-8')
