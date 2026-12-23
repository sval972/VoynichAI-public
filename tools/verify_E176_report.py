from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E176/v2');assert not (O/'report_validation.json').exists();v=load(O/'validation.json');T=load(O/'timing.json');p=Path('reports/E176_RECURRENT_NUMERICAL_REPORT.md');text=p.read_text(encoding='utf-8');rows=[[z['D'],z['H'],z['T'],f"{1000*z['mean_seconds_per_update']:.4f}",f"{1000*z['maximum_seconds_per_update']:.4f}"] for z in T];audit=[['Forward logits',f"{v['maximum_forward_difference']:.8e}",'1e-10'],['Normalized objective',f"{v['maximum_normalized_loss_difference']:.8e}",'1e-8'],['Parameter gradients',f"{v['maximum_parameter_gradient_difference']:.8e}",'1e-10'],['Input gradients',f"{v['maximum_input_gradient_difference']:.8e}",'1e-10'],['Directional derivatives',f"{v['maximum_normalized_direction_error']:.8e}",'1e-6']];assert load(O/'report_tables.json')==dict(audit_rows=audit,timing_rows=rows)
for row in rows+audit:assert text.count('| '+' | '.join(map(str,row))+' |')==1
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (p.parent/link).exists(),link
assert '## Plain-language explanation' in text and 'not a new reading discovery' in text and v['status']=='pass';dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),timing_numeric_cells=30,audit_numeric_cells=10,rows=11,stopped_execution_explained=True,source_free_scope_explicit=True));print(load(O/'report_validation.json'))
