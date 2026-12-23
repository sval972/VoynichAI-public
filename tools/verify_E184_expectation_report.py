from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E184/v1');assert not (O/'report_validation.json').exists();text=Path('reports/E184_ANALYTICAL_ALLOCATION_MEAN_REPORT.md').read_text(encoding='utf-8');records=load(O/'report_table_records.json');results=load(O/'case_results.json');lines=[s.split('|')[1:-1] for s in text.splitlines() if s.startswith('| ') and not s.startswith('| Generated')];assert len(lines)==len(records)==len(results)==18
for r,z,line in zip(records,results,lines):
 values=[z['allocations'],z['analytic']['total_nll_bits'],z['maximum_difference']];cells=[str(values[0]),f'{values[1]:.10f}',f'{values[2]:.12e}'];assert r==dict(case=z['case'],scope=z['scope'],values=values,cells=cells);assert [x.strip() for x in line]==[z['case'],z['scope']]+cells
assert '## Plain-language explanation' in text and 'does not provide a variance' in text and 'invented words only' in text
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (Path('reports')/link).exists(),link
dump(O/'report_validation.json',dict(status='pass',verifier_sha256=sha(__file__),report_sha256=sha('reports/E184_ANALYTICAL_ALLOCATION_MEAN_REPORT.md'),rows_verified=18,numeric_cells_verified=54));print(load(O/'report_validation.json'))
