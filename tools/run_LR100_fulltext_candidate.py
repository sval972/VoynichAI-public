from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.http_entity_retention import retain_http_entity
from src.corpus.jats_source_trace import parse_jats,identity_matches

def main():
    p=load('data/metadata/LR100_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/LR100_code_freeze.json')['bindings'])
    tests=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover('tests',pattern='test_jats_source_trace.py'));assert tests.wasSuccessful()
    raw=Path('data/raw/external_articles/LR100');out=Path('results/LR100/v1');assert not raw.exists() and not out.exists();raw.mkdir(parents=True);out.mkdir(parents=True)
    target=raw/'response_body.bin';start=time.perf_counter();r=dict(utc=datetime.now(timezone.utc).isoformat(),requested_url=p['url'],get_attempts=1,fixtures=tests.testsRun,errors=[],stream=None,candidate_route_only=True)
    request=urllib.request.Request(p['url'],headers={'Accept':'application/xml, text/xml','Accept-Encoding':'identity','User-Agent':'VoynichAI/0.1 (local public scholarly text research)'})
    try:
        try:response=urllib.request.urlopen(request,timeout=p['timeout_seconds'])
        except urllib.error.HTTPError as error:response=error
    except Exception as error:r['errors'].append(type(error).__name__+': '+str(error));target.write_bytes(b'')
    else:
        with response:
            r.update(status=response.status,headers=dict(response.headers),final_url=response.geturl(),content_type=response.headers.get_content_type())
            length=response.headers.get('Content-Length')
            if length and not length.isdigit():r['errors'].append('Invalid Content-Length')
            r['stream']=retain_http_entity(response,target,byte_cap=p['body_cap'],expected_length=int(length) if length and length.isdigit() else None,chunk_size=p['chunk_size'])
            if not r['stream']['complete']:r['errors'].append('Incomplete transport')
            if response.status!=200:r['errors'].append('HTTP'+str(response.status))
            if response.headers.get('Content-Encoding') not in (None,'identity'):r['errors'].append('Unexpected content encoding')
    r.update(bytes=target.stat().st_size,sha256=sha(target),raw_path=target.as_posix())
    if not r['errors']:
        try:
            parsed=parse_jats(target.read_bytes())
            if not identity_matches(parsed,p['pmcid'],p['doi'],p['title']):raise ValueError('Primary article identity mismatch')
            for key in ('text_nodes','elements'):savegz(out/(key+'.jsonl.gz'),parsed.pop(key))
            dump(out/'article_metadata_and_content.json',parsed);r['article_admitted']=True
        except Exception as error:r['errors'].append(type(error).__name__+': '+str(error));r['article_admitted']=False
    else:r['article_admitted']=False
    r['seconds']=time.perf_counter()-start;dump(raw/'receipt.json',r);dump(out/'run_receipt.json',r)
    print('Article admitted',r['article_admitted'],'bytes',r['bytes'],'errors',r['errors'])

if __name__=='__main__':main()
