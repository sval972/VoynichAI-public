from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
OUT=Path('results/E119/v1');reg=load('data/metadata/E119_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['inputs'].items():assert sha(OUT/'roadmap_before.md' if p=='experiments/ROADMAP.md' else p)==h
completed=load(OUT/'completed.json');assert reg['frozen_utc']<completed['created_utc'];assert sha('tools/compile_arabic_companion.py')==completed['compiler_sha256'];text=Path(completed['companion']).read_text(encoding='utf-8');assert sha(completed['companion'])==completed['companion_sha256'];cells=load(OUT/'cells.json');tables=load(OUT/'tables.json');assert len(cells)==76 and len(tables)==16
for c in cells:
 assert sha(c['source'])==c['source_sha256'];x=load(c['source'])
 for k in c['selector']:x=x[k]
 assert x==c['value'] and format(x,c['format'])==c['display']
rows=[line for line in text.splitlines() if line.startswith('| INCLUSIVE |') or line.startswith('| UNMARKED_PARAGRAPHS |')];assert len(rows)==16
for line,t in zip(rows,tables):
 fields=[x.strip() for x in line.split('|')[1:-1]];label=t['row'].split(':');assert fields[:len(label)]==label;assert fields[len(label):]==t['numeric_cells'];assert [c['display'] for c in cells if c['table']==t['table'] and c['row']==t['row']]==t['numeric_cells']
assert '## Plain-language explanation' in text and 'not a clean fixed-alphabet' in text
links=0
for target in re.findall(r'\]\(([^)]+)\)',text):
 if '://' not in target:assert (Path(completed['companion']).parent/target).resolve().exists();links+=1
prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),numeric_cells=76,tables=3,table_rows=16,links_checked=links,original_manuscript_sha256=sha('papers/boundary_prediction/v0.1/manuscript.md'),prior_unique_hash_checks=len(prior),new_text_exposure=False,main_holdout_used=False));print(load(OUT/'validation.json'))
