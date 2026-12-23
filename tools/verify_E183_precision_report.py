from pathlib import Path
from decimal import Decimal
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E183/v2');assert not (O/'report_validation.json').exists();records=load(O/'report_table_records.json');text=Path('reports/E183_RECURRENT_PRECISION_REPORT.md').read_text(encoding='utf-8');lines=[s.split('|')[1:-1] for s in text.splitlines() if s.startswith('| ') and not s.startswith('| Arm')];assert len(lines)==8;M=load(O/'matrix_manifest.json');D=load(O/'decimal_comparisons.json');cells=0
for record,line in zip(records,lines):
 line=[x.strip() for x in line];assert line[0]==record['key'];a=record['key']
 if record['table']=='float':
  z=[m for m in M if m['arm']==a];values=[len(z),sum(not m['original_1e_10_gate_pass'] for m in z),max(m['maximum_emission_difference'] for m in z),max(m['maximum_hidden_difference'] for m in z),sum(m['greedy_changed'] for m in z)];expected=[str(x) if type(x) is int else f'{x:.12e}' for x in values]
 else:
  z=next(q for q in D if q['arm']==a);values=[z['matrix'],z['precision_difference'],z['vector_maximum_reference_difference'],z['scalar_maximum_reference_difference']];expected=[str(values[0]),values[1],f'{values[2]:.12e}',f'{values[3]:.12e}'];assert line[-1]==str(z['vector_greedy_agrees'] and z['scalar_greedy_agrees'])
 assert record['values']==values and record['cells']==expected and line[1:1+len(expected)]==expected;cells+=len(expected)
assert cells==36 and '## Plain-language explanation' in text and 'original E177 1e-10 gate remains failed' in text and 'not an unbiased' in text
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (Path('reports')/link).exists(),link
dump(O/'report_validation.json',dict(status='pass',verifier_sha256=sha(__file__),report_sha256=sha('reports/E183_RECURRENT_PRECISION_REPORT.md'),rows_verified=8,numeric_cells_verified=36,original_gate_failure_preserved=True));print(load(O/'report_validation.json'))
