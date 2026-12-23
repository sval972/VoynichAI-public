from pathlib import Path
from datetime import datetime,timezone
import sys,time,unittest,urllib.request,urllib.error
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.primary_article_text import extract
p=load('data/metadata/LR062_preregistration.json');verify_bindings(p['bindings']);binding=load('data/metadata/LR062_ordinary_article_binding.json');verify_bindings(binding['bindings']);suite=unittest.defaultTestLoader.discover('tests',pattern='test_primary_article_text.py');test=unittest.TextTestRunner(verbosity=2).run(suite);assert test.wasSuccessful() and test.testsRun==4;out=Path('literature/raw/LR062');target=out/'primary_article_v1.html';receipt=out/'primary_article_v1_receipt.json';assert not target.exists() and not receipt.exists();URL=p['first_URL'];started=time.monotonic();record=dict(URL=URL,utc=datetime.now(timezone.utc).isoformat(),verified_TLS=True,no_retry=True,ordinary_retrieval_after_web_reader_failure=True)
class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if newurl!=URL:raise ValueError('Different article/login redirect refused')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
try:
    request=urllib.request.Request(URL,headers={'User-Agent':'VoynichAI bounded primary documentary review','Accept-Encoding':'identity','Accept':'text/html'})
    with urllib.request.build_opener(Redirect()).open(request,timeout=30) as response:
        record.update(HTTP_status=response.status,final_URL=response.geturl(),headers=dict(response.headers));assert response.status==200 and response.headers.get('Content-Type','').lower().startswith('text/html');data=response.read(2097153);assert len(data)<=2097152 and time.monotonic()-started<=60
    target.write_bytes(data);record.update(status='SAVED_PRIMARY_HTML_NO_ASSETS',raw_path=target.as_posix(),bytes=len(data),sha256=sha(target));text=extract(data.decode('utf8'));dump(out/'primary_article_v1_text.json',dict(source_SHA256=sha(target),text=text,article_containers=1,fixtures=4,no_scripts_or_images_executed=True))
except Exception as error:record.update(status='REFUSED_OR_UNAVAILABLE',error=dict(type=type(error).__name__,message=str(error)))
record['seconds']=time.monotonic()-started;dump(receipt,record);print({k:record[k] for k in ['status','HTTP_status','bytes','seconds'] if k in record})
