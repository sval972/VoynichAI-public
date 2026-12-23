from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E171/v1');assert not (O/'report_validation.json').exists();p=Path('reports/E171_EXPORT32_MATH_REPORT.md');text=p.read_text(encoding='utf-8');D=load(O/'decoder_audits.json');t=load(O/'report_tables.json');expected=[[z['matrix'],str(z['T']),str(z['paths']),str(z['collapsed_sequences']),'yes' if z['beam_equals_exact_MAP'] else 'no'] for z in D];assert t['rows']==expected and t['header'] in text
for row in expected:assert text.count('| '+' | '.join(row)+' |')==1
assert '## Plain-language explanation' in text and load(O/'validation.json')['status']=='pass'
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (p.parent/link).exists(),link
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),numeric_table_cells=27,table_rows=9));print(load(O/'report_validation.json'))
