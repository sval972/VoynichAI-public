from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','metadata_visibility_amendment']:verify_bindings(load('data/metadata/LR082_'+n+'.json')['bindings'])
webpaths=[p.as_posix() for p in sorted(Path('results/LR082/v1/WEB').glob('*.json'))];assert len(webpaths)==3;rows=[load(p) for p in webpaths];assert sum(len(x['args'].get('open',[]))+len(x['args'].get('click',[])) for x in rows)==7
text='\n'.join(x['result'] for x in rows);requests=[]
for name in ['train','valid','test']:
    url='https://github.com/leitro/Decipher-from-Pixels-Copiale/raw/refs/heads/main/copiale_gt/'+name+'.gt';assert url in text;requests.append(dict(artifact_id=name,role='TRUTH_ONLY_DEVELOPMENT',url=url))
old=Path('tools/fetch_LR080_sources.py').read_text(encoding='utf8');new=old.replace('LR080_request_freeze','LR082_request_freeze').replace("limits=load('data/metadata/LR080_preregistration.json')","limits=p['limits']").replace("base=Path('data/raw/authentic_ciphers/LR080')","base=Path('data/raw/authentic_ciphers/LR082_manifests')").replace("results/LR080/v1/source_fetches.json","results/LR082/v1/source_fetches.json")
new=new.replace("for item in p['requests']:\n","for item in p['requests']:\n    if Path('cache/LR082_STOP_AFTER_CURRENT_FILE').exists():break\n")
ast.parse(new);q=Path('tools/fetch_LR082_manifests.py');assert not q.exists();q.write_text(new,encoding='utf8');paths=webpaths+['tools/prepare_LR082_requests.py',q.as_posix(),'data/metadata/LR082_preregistration.json','data/metadata/LR082_metadata_visibility_amendment.json'];p=Path('data/metadata/LR082_request_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),before_raw_http_requests=True,bindings={x:sha(x) for x in paths},requests=requests,allowed_redirect_hosts=['github.com','raw.githubusercontent.com'],limits=dict(max_redirects=3,timeout_seconds=30,max_each_bytes=1048576,max_total_bytes=3145728,work_role='AUTHENTIC_CIPHER_CONTROL_DEVELOPMENT_ENTIRE_WORK'),mutable_main_routes_no_pinned_commit=True,metadata_opens_used=7,remaining_metadata_opens_closed=True,no_images_or_source_code_requested=True))
