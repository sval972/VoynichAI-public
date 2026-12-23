from pathlib import Path
from datetime import datetime,timezone
import sys,json,time,unittest,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.iiif_manifest_metadata import parse_manifest

def main():
    p=load('data/metadata/LR094_preregistration.json')
    verify_bindings(p['bindings']);verify_bindings(load('data/metadata/LR094_code_freeze.json')['bindings'])
    suite=unittest.defaultTestLoader.discover('tests',pattern='test_iiif_manifest_metadata.py')
    result=unittest.TextTestRunner(verbosity=1).run(suite);assert result.wasSuccessful()
    raw=Path('data/raw/external_metadata/LR094');out=Path('results/LR094/v1')
    assert not raw.exists() and not out.exists();raw.mkdir(parents=True);out.mkdir(parents=True)
    start=time.perf_counter();receipt=dict(requested_url=p['url'],utc=datetime.now(timezone.utc).isoformat(),get_attempts=1,fixtures=result.testsRun,no_image_request=True)
    body=b'';failure=None
    try:
        request=urllib.request.Request(p['url'],headers={'Accept':'application/ld+json, application/json','User-Agent':'VoynichAI/0.1 (local scholarly metadata study)'})
        try:response=urllib.request.urlopen(request,timeout=p['timeout_seconds'])
        except urllib.error.HTTPError as error:response=error
        with response:
            receipt.update(status=response.status,final_url=response.geturl(),headers=dict(response.headers))
            mime=response.headers.get_content_type();receipt['content_type']=mime
            if mime.startswith('image/'):failure='Image response refused before body read'
            else:
                body=response.read(p['body_cap']+1)
                if len(body)>p['body_cap']:body=body[:p['body_cap']];failure='Body cap exceeded; retained prefix only'
            if response.status!=200:failure=f'HTTP {response.status}'
    except Exception as error:failure=type(error).__name__+': '+str(error)
    (raw/'body.bin').write_bytes(body);receipt.update(bytes=len(body),sha256=sha(raw/'body.bin'),seconds=time.perf_counter()-start,failure=failure)
    if not failure:
        try:
            doc=json.loads(body.decode('utf-8-sig')); parsed=parse_manifest(doc)
            dump(out/'manifest_metadata.json',parsed);receipt['parsed_successfully']=True
        except Exception as error:receipt['parsed_successfully']=False;receipt['parse_error']=type(error).__name__+': '+str(error)
    else:receipt['parsed_successfully']=False
    dump(raw/'receipt.json',receipt);dump(out/'run_receipt.json',receipt)
    print(json.dumps(receipt,ensure_ascii=False))

if __name__=='__main__':main()
