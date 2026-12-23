from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E182/v1');assert not (O/'report_validation.json').exists();s=load(O/'summary.json');records=load(O/'report_table_records.json');text=Path('reports/E182_TRAIN_PAGE_ALLOCATION_REPORT.md').read_text(encoding='utf-8');data=[s.split('|')[1:-1] for s in text.splitlines() if s.startswith('| ') and not s.startswith('| View')];assert len(data)==len(records)==18;cells=0
for r,line in zip(records,data):
 z=s['views'][r['view']];line=[x.strip() for x in line]
 if r['table']=='contrast':
  q=z['scopes'][r['scope']];values=[q['permutations'],q['tail_count'],q['conditional_tail'],q['mean_null_minus_observed_bits'],q['mean_null_pooled_bits_per_character']-q['observed_pooled_bits_per_character'],q['movable_slots'],q['physical_groups_with_movable_slots'],q['single_page_physical_groups']];prefix=[r['view'],r['scope']];expected=[str(x) if type(x) is int else f'{x:.8f}' for x in values]
 else:values=[z['slots'],z['characters'],len(z['observed']['page_nll_bits']),len(z['observed']['folio_bits_per_character'])];prefix=[r['view']];expected=[str(x) for x in values]
 assert r['values']==values and r['cells']==expected and line==prefix+expected;cells+=len(expected)
assert cells==120 and s['all_predictions_pass'] and '## Plain-language explanation' in text and 'resolution floor' in text and 'not a translation' in text
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (Path('reports')/link).exists(),link
dump(O/'report_validation.json',dict(status='pass',verifier_sha256=sha(__file__),report_sha256=sha('reports/E182_TRAIN_PAGE_ALLOCATION_REPORT.md'),table_rows_verified=18,numeric_cells_verified=120));print(load(O/'report_validation.json'))
