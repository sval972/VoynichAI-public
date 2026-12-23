"""One exact user-supplied rule-document capture; no old source scope reopened."""
from hashlib import sha256
from pathlib import Path
import json
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.E1489 import read_limited,NoRedirect,base
URL='https://www.ic.unicamp.br/~stolfi/voynich/00-EXPORT/00-06-07-word-grammar/txt.n.html'
REG='data/metadata/E1494_registration.json'
OUT='results/E1494'
PROTOCOL='experiments/E1494_STOLFI_PRODUCTIONS_READINESS_PROTOCOL.md'

def capture(commit):
    reg=base.load(REG)
    assert reg['url']==URL and reg['authority']['actual_user_supplied_url']==URL
    assert reg['authority']['scope']=='New exact requested production document only; old root scopes stay closed'
    assert len(commit)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==commit
    for path in (REG,'tools/E1494.py',PROTOCOL):
        assert sha256(subprocess.check_output(['git','show',f'{commit}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    base.write(OUT+'/original_request_started.json',dict(url=URL,freeze_commit=commit))
    start=time.monotonic();target=ROOT/'literature/raw/E1494/original_entity.bin';target.parent.mkdir(parents=True,exist_ok=True)
    metadata=dict(url=URL,freeze_commit=commit)
    try:
        opener=urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
        request=urllib.request.Request(URL,headers={'User-Agent':'VoynichAI local source-bound grammar research'})
        with opener.open(request,timeout=30) as response:
            metadata.update(status_code=response.status,final_url=response.geturl(),headers=list(response.headers.items()))
            assert response.status==200 and response.geturl()==URL
            n,h=read_limited(response,target,2*1024**2,start)
            assert response.headers.get_content_type() in ('text/html','application/xhtml+xml')
        base.write(OUT+'/original_capture_complete.json',metadata|dict(outcome='ORIGINAL_HTML_CAPTURED',bytes=n,sha256=h,path=str(target.relative_to(ROOT)),managed_opens_retired=2,seconds=time.monotonic()-start))
    except BaseException as error:
        if isinstance(error,urllib.error.HTTPError):
            metadata['headers']=list(error.headers.items())
            try:read_limited(error,target,2*1024**2,start)
            except BaseException as retention:metadata['retention_error']=type(retention).__name__
        base.write(OUT+'/original_capture_failure.json',metadata|dict(error_type=type(error).__name__,error=str(error),received_bytes=target.stat().st_size if target.exists() else 0,sha256=base.sha(str(target.relative_to(ROOT))) if target.exists() else None,original_requests_remaining=0,managed_exact_URL_opens_maximum=2))
        raise

if __name__=='__main__':capture(sys.argv[sys.argv.index('--freeze-commit')+1])
