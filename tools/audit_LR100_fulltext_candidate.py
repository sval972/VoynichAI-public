from pathlib import Path
from hashlib import sha256
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for name in ('LR100_preregistration','LR100_code_freeze','LR100_output_freeze','LR100_audit_code_freeze'):
    verify_bindings(load('data/metadata/'+name+'.json')['bindings'])
p=load('data/metadata/LR100_preregistration.json');r=load('results/LR100/v1/run_receipt.json')
assert r==load('data/raw/external_articles/LR100/receipt.json') and r['requested_url']==p['url']
assert r['get_attempts']==1 and r['fixtures']==15 and r['status']==500 and not r['article_admitted']
assert r['bytes']==0 and sha(r['raw_path'])==r['sha256']==sha256(b'').hexdigest()
assert r['stream']['complete'] and r['stream']['expected_length']==0 and r['stream']['eof_seen']
assert r['stream']['read_api']=='HTTPResponse.read1'
assert sha(r['stream']['error_graph_path'])==r['stream']['error_graph_sha256']
assert load(r['stream']['error_graph_path'])=={'graphs':[]}
assert not Path('results/LR100/v1/article_metadata_and_content.json').exists()
dump(Path('results/LR100/v1/independent_audit.json'),dict(all_complete=True,requests=1,
    http_status=500,body_bytes=0,article_admitted=False,full_body_read=False,
    entity_transport_complete_but_server_error=True,parser_fixtures=15,
    no_image_or_native_request=True,no_retry=True,source_availability_not_generalized=True))
