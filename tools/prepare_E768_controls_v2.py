"""Preserve failed v1; rename only the helper colliding with HTMLParser.offset."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,ast
root=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
old='src/corpus/museum_literal_digitization.py';new='src/corpus/museum_literal_digitization_v2.py'
code=(root/old).read_text();assert code.count('def offset(self):')==1 and code.count('self.offset()')==3
fixed=code.replace('def offset(self):','def source_offset(self):').replace('self.offset()','self.source_offset()')
ast.parse(fixed)
with (root/new).open('x',encoding='utf-8') as f:f.write(fixed)
q=(root/'tools/qualify_E768_policy.py').read_text().replace('from src.corpus.museum_literal_digitization import','from src.corpus.museum_literal_digitization_v2 import')
q=q.replace('E768_source_free_controls.json','E768_source_free_controls_v2.json').replace("out/'policy_qualification.json'","out/'policy_qualification_v2.json'")
ast.parse(q)
with (root/'tools/qualify_E768_policy_v2.py').open('x',encoding='utf-8') as f:f.write(q)
r=json.loads((root/'data/metadata/E768_source_free_controls.json').read_text())
for p,h in r['bindings'].items():assert sha(p)==h,p
r['bindings'].update({new:sha(new),'tools/prepare_E768_controls_v2.py':sha('tools/prepare_E768_controls_v2.py')})
r['active_module']=new;r['version_utc']=datetime.now(timezone.utc).isoformat()
r['original_controls_sha256']=sha('data/metadata/E768_source_free_controls.json')
r['failed_version_preserved']=dict(module=old,sha256=sha(old),reason='HTMLParser instance offset integer shadows helper method',
    log='logs/storage_resume_2026_10_03/E768_policy_qualification_v1.log')
with (root/'data/metadata/E768_source_free_controls_v2.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(dict(status='V2_HELPER_NAME_ONLY',cases_unchanged=len(r['cases']))))
