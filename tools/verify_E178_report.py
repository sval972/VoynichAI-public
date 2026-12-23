from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E178/v1');assert not (O/'report_validation.json').exists();p=Path('reports/E178_FOLIO_CONFOUNDING_REPORT.md');text=p.read_text(encoding='utf-8');A=load(O/'aggregates.json');rows=[[z['matrix'],z['strength'],z['global_detections'],z['conditional_detections'],z['ready_hand_contrasts'],z['all_hands_support_ready'],f"{z['minimum_conditional_p']:.3f}",f"{z['maximum_conditional_p']:.3f}"] for z in A];assert load(O/'report_tables.json')==dict(aggregate_rows=rows)
for row in rows:assert text.count('| '+' | '.join(map(str,row))+' |')==1
for link in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in link:assert (p.parent/link).exists(),link
assert '## Plain-language explanation' in text and 'unidentified attribution, not evidence' in text and 'not a statistical false-positive claim' not in text and 'statistical false positive would confuse association' in text and load(O/'validation.json')['status']=='pass';dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),numeric_cells=48,rows=8,causal_and_semantic_limits_explicit=True));print(load(O/'report_validation.json'))
