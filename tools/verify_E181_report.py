from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E181/v1');p=Path('reports/E181_PAGE_ALLOCATION_CONTROL_REPORT.md');text=p.read_text(encoding='utf-8');expected=[]
for c in load(O/'case_results.json'):
 for z in c['scopes']:expected.append([c['case'],z['scope'],str(z['allocations']),str(z['tail_count']),f"{z['exact_conditional_tail']:.8f}",f"{c['observed']['folio_weighted_bits']:.8f}"])
assert load(O/'report_tables.json')==dict(rows=expected) and load(O/'validation.json')['status']=='pass'
for row in expected:assert text.count('| '+' | '.join(row)+' |')==1
assert '## Plain-language explanation' in text
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (p.parent/link).exists()
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),numeric_table_cells=40,table_rows=10));print(load(O/'report_validation.json'))
