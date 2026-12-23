from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,prior_checks
O=Path('results/E129/v1');r=load('data/metadata/E129_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['inputs'].items():assert sha(p)==h
z=load(O/'completed.json');assert r['frozen_utc']<z['created_utc'];assert sha('tools/compile_prospective_companion.py')==z['compiler_sha256'];assert sha(z['companion'])==z['companion_sha256']
s=Path(z['companion']).read_text(encoding='utf-8');cells=load(O/'cells.json');tables=load(O/'tables.json');assert len(cells)==60 and len(tables)==16
for c in cells:
 assert sha(c['source'])==c['source_sha256'];v=load(c['source'])
 for k in c['selector']:v=v[k]
 assert v==c['value'] and format(v,c['format'])==c['display']
lines=[l for l in s.splitlines() if l.startswith('| IT_') or l.startswith('| ZL_')];assert len(lines)==16
for line,t in zip(lines,tables):
 fields=[x.strip() for x in line.split('|')[1:-1]];assert fields==t['label']+t['numeric_cells']
 assert [c['display'] for c in cells if c['table']==t['table'] and c['row']==':'.join(t['label'])]==t['numeric_cells']
assert '## Plain-language explanation' in s and 'not calibrated population confidence' in s
links=0
for target in re.findall(r'\]\(([^)]+)\)',s):
 if '://' not in target:assert (Path(z['companion']).parent/target).resolve().exists();links+=1
prior=prior_checks();dump(O/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),numeric_cells=60,tables=3,table_rows=16,links_checked=links,original_manuscript_sha256=sha('papers/boundary_prediction/v0.1/manuscript.md'),Arabic_companion_sha256=sha('papers/boundary_prediction/companions/arabic_v0.1.md'),prior_unique_hash_checks=len(prior),new_text_exposure=False));print(load(O/'validation.json'))