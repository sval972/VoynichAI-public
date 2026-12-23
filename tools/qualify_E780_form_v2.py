from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E780_form_inventory_v2 import analyze
from tools.E780_form_reference_v2 import reference_analyze
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
for p,h in json.loads((R/'data/metadata/E780_phaseA_amendment_v2.json').read_text())['bindings'].items():assert sha(p)==h,p
options=''.join('<option value="'+n+'">'+n+'</option>' for n in ['identifier','title','date','year','volume','creator','mediatype'])
good='<html><h1>Advanced Search returning JSON, XML, and more</h1><form action="/advancedsearch.php" method="get"><input name="q"><select name="fl[]">'+options+'</select><select name="sort[]"><option value="identifier asc">Identifier</option></select><input name="rows"><input name="page"><input name="output" value="json"></form></html>'
cases=[(good,True),(good.replace('name="q"','name="other"'),False),(good.replace('value="volume"','value="notvolume"'),False),(good.replace('identifier asc','title asc'),False),(good.replace('value="json"','value="xml"'),False),(good.replace('method="get"','method="post"'),False),(good.replace('/advancedsearch.php','/other.php'),False),(good.replace('name="q"','name="q" name="q"'),False),('<html><title>Client Challenge</title></html>',False),('<html><script>'+good+'</script></html>',False),(good.replace('Advanced Search returning JSON, XML, and more','Other site'),False),('é\r\n'+good.replace('action="/advancedsearch.php"','action="advancedsearch.php"'),True),(good.replace('name="output" value="json"','name="output" value="j&#115;on"'),True)]
fixtures=[]
for text,expected in cases:
    a=analyze(text.encode('utf8'));b=reference_analyze(text.encode('utf8'));assert a==b and bool(a['ready_form_indices'])==expected,(a,b)
    for f in a['forms']:
        for entry in [f]+f['controls']+[o for c in f['controls'] for o in c['options']]:assert text[entry['start']:entry['end']]==entry['literal']
    fixtures.append(dict(body_hex=text.encode('utf8').hex(),expected_ready=expected,producer=a,independent=b))
paths=['tools/E780_form_inventory_v2.py','tools/E780_form_reference_v2.py','tools/qualify_E780_form_v2.py','tools/freeze_E780_form_code_v2.py','tools/run_E780_form_source_v2.py','tools/audit_E780_form_source_v2.py']
for p in paths:ast.parse((R/p).read_text(),filename=p)
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',before_preparation_GET=True,fixtures=fixtures,bindings={p:sha(p) for p in paths},shared_stdlib_HTMLParser_assumption=True,controls_not_actual_source_identity=True)
with (R/'results/E780/v1/form_qualification_v2.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(dict(status='PASS',form_cases=len(fixtures),before_GET=True)))
