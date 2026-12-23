from pathlib import Path
from datetime import datetime,timezone
import json,sys,hashlib
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.museum_literal_digitization_v2 import inspect_metadata
from tools.E768_independent_policy import inspect_independent
p='data/metadata/E768_source_free_controls_v2.json';r=json.loads((root/p).read_text())
for path,h in r['bindings'].items():assert hashlib.sha256((root/path).read_bytes()).hexdigest()==h,path
results=[]
for c in r['cases']:
    body=bytes.fromhex(c['body_hex']);a=inspect_metadata(body,c['base']);b=inspect_independent(body,c['base'])
    assert a['identity_ready']==b['identity_ready']==c['identity'],(c['name'],'identity',a,b)
    assert a['pointer_ready']==b['pointer_ready']==c['pointer'],(c['name'],'pointer',a,b)
    if c['pointer']:
        assert a['selected']['href']==b['href']==c['href'],c['name']
        assert a['selected']['resolved_url']==b['resolved'] and [a['selected']['start'],a['selected']['end']]==b['span'],c['name']
    results.append(dict(name=c['name'],status='PASS',identity_ready=c['identity'],pointer_ready=c['pointer']))
out=root/'results/E768/v1';out.mkdir(parents=True,exist_ok=False)
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',source_free_cases=len(results),
    independent_control_implementation=True,shared_HTMLParser_urlsplit_unescape_assumptions=True,results=results,
    source_controls_sha256=hashlib.sha256((root/p).read_bytes()).hexdigest(),before_GET=True)
with (out/'policy_qualification_v2.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(dict(status='PASS',source_free_cases=len(results))))
