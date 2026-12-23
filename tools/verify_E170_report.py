from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E170/v1');assert not (O/'report_validation.json').exists();p=Path('reports/E170_PUNCTUATION_CONTRACT_REPORT.md');text=p.read_text(encoding='utf-8');t=load(O/'report_tables.json');rows=load(O/'source_summaries.json');expected=[[z['source']]+[str(z[k]) for k in t['fields']] for z in rows];assert t['rows']==expected and t['header'] in text
for z in expected:assert text.count('| '+' | '.join(z)+' |')==1
assert '## Plain-language explanation' in text and load(O/'validation.json')['status']=='pass'
links=0
for a in re.findall(r'\]\(([^)]+)\)',text):
 if '://' in a:continue
 assert (p.parent/a).exists(),a;links+=1
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),numeric_table_cells=24,source_rows=4,local_links_checked=links));print(load(O/'report_validation.json'))
