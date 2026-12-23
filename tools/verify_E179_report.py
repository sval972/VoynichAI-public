from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E179/v1');p=Path('reports/E179_PREQUENTIAL_CACHE_REPORT.md');text=p.read_text(encoding='utf-8');v=load(O/'validation.json');assert v['status']=='pass';keys=['conditions_verified','sequences_verified','prefixes_verified','serialized_states_verified','resumed_predictions_verified','extreme_controls_verified','fixture_tests','maximum_log_loss_difference','maximum_prefix_normalization_error','maximum_total_probability_error','maximum_same_count_order_difference','prior_unique_hash_checks'];rows=load(O/'report_tables.json')['rows'];assert len(rows)==len(keys)==12
for i,(row,k) in enumerate(zip(rows,keys)):
 assert row[1]==(f'{v[k]:.6e}' if 7<=i<=10 else str(v[k]));assert text.count('| '+' | '.join(row)+' |')==1
assert '## Plain-language explanation' in text and 'cannot identify adjacent copying' in text and 'full-text unreviewed' in text
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (p.parent/link).exists(),link
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),numeric_table_cells=12,table_rows=12));print(load(O/'report_validation.json'))
