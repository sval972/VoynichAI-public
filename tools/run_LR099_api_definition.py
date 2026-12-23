from pathlib import Path
from datetime import datetime,timezone
import sys,time,urllib.request,urllib.error,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.http_entity_retention import retain_http_entity
from src.corpus.xml_trace import parse_wadl

def main():
    p=load('data/metadata/LR099_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/LR099_code_freeze.json')['bindings'])
    suite=unittest.defaultTestLoader.discover('tests',pattern='test_xml_trace.py')
    tests=unittest.TextTestRunner(verbosity=1).run(suite);assert tests.wasSuccessful()
    raw=Path('data/raw/external_metadata/LR099');out=Path('results/LR099/v1');assert not raw.exists() and not out.exists();raw.mkdir(parents=True);out.mkdir(parents=True)
    target=raw/'response_body.bin';start=time.perf_counter();r=dict(utc=datetime.now(timezone.utc).isoformat(),requested_url=p['url'],get_attempts=1,fixtures=tests.testsRun,errors=[],stream=None,no_article_or_image_request=True)
    request=urllib.request.Request(p['url'],headers={'Accept':'application/xml, application/vnd.sun.wadl+xml','Accept-Encoding':'identity','User-Agent':'VoynichAI/0.1 (public service-definition metadata study)'})
    try:
        try:response=urllib.request.urlopen(request,timeout=p['timeout_seconds'])
        except urllib.error.HTTPError as error:response=error
    except Exception as error:r['errors'].append(type(error).__name__+': '+str(error));target.write_bytes(b'')
    else:
        with response:
            r.update(status=response.status,headers=dict(response.headers),final_url=response.geturl(),content_type=response.headers.get_content_type())
            length=response.headers.get('Content-Length')
            if length and not length.isdigit():r['errors'].append('Invalid declared length')
            r['stream']=retain_http_entity(response,target,byte_cap=p['body_cap'],expected_length=int(length) if length and length.isdigit() else None,chunk_size=p['chunk_size'])
            if not r['stream']['complete']:r['errors'].append('Incomplete transfer')
            if response.status!=200:r['errors'].append('HTTP'+str(response.status))
            if response.headers.get('Content-Encoding') not in (None,'identity'):r['errors'].append('Unexpected content encoding')
    r.update(bytes=target.stat().st_size,sha256=sha(target),raw_path=target.as_posix())
    if not r['errors']:
        try:
            parsed=parse_wadl(target.read_bytes());dump(out/'api_definition.json',parsed);r['definition_admitted']=True
        except Exception as error:r['errors'].append(type(error).__name__+': '+str(error));r['definition_admitted']=False
    else:r['definition_admitted']=False
    r['seconds']=time.perf_counter()-start;dump(raw/'receipt.json',r);dump(out/'run_receipt.json',r)
    print('Definition admitted',r['definition_admitted'],'bytes',r['bytes'],'errors',r['errors'])

if __name__=='__main__':main()
