from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for name in ('LR099_preregistration','LR099_code_freeze','LR099_output_freeze','LR099_audit_code_freeze'):
    verify_bindings(load('data/metadata/'+name+'.json')['bindings'])
p=load('data/metadata/LR099_preregistration.json');r=load('results/LR099/v1/run_receipt.json')
assert r==load('data/raw/external_metadata/LR099/receipt.json') and r['requested_url']==p['url']
assert r['get_attempts']==1 and r['fixtures']==12 and r['status']==404 and not r['definition_admitted']
assert r['bytes']==0 and sha(r['raw_path'])==r['sha256']==hashlib.sha256(b'').hexdigest()
assert r['stream']['complete'] and r['stream']['expected_length']==0 and r['stream']['eof_seen']
assert r['stream']['read_api']=='HTTPResponse.read1'
assert sha(r['stream']['error_graph_path'])==r['stream']['error_graph_sha256']
assert load(r['stream']['error_graph_path'])=={'graphs':[]}
assert not Path('results/LR099/v1/api_definition.json').exists()
dump(Path('results/LR099/v1/independent_audit.json'),dict(all_complete=True,requests=1,
    http_status=404,body_bytes=0,source_admitted=False,api_route='NOTREADY',
    HTTP_entity_transport_complete_but_error_status=True,parser_fixtures=12,
    no_article_or_image_request=True,no_retry=True))
