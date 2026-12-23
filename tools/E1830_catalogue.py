"""Capture one preselected public Menota catalogue response."""
from hashlib import sha256
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results/E1830/catalogue'
REG = ROOT/'data/metadata/E1830_registration.json'
CODE = 'tools/E1830_catalogue.py'
PROTOCOL = 'experiments/E1830_INDEPENDENT_EXPANSION_EDITION_PROTOCOL.md'
URL = 'https://clarino.uib.no/korpuskel-api/rest?command=list-catalogue-documents&session-id=null&no-login=true&corpus=menota&start=0&end=9&sort-key=documentId&sort-reversed=false&filter=&doc-filter=1005'
CAP = 1024**2
ID = re.compile(r'(?:GKS[-_ ]*)?1005[-_ ]*fol',re.IGNORECASE)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,request,fp,code,message,headers,new_url):
        return None


def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,sort_keys=True,indent=2,ensure_ascii=False)
        f.write('\n')


def documents(value):
    found = []
    todo = [value]
    fields = {'id','document-id','document_id','documentid'}
    metadata = {'title','documenttitle','name','version','licence','license','rights','documentname','documentid'}
    while todo:
        x = todo.pop()
        if isinstance(x,list):
            todo.extend(reversed(x))
        elif isinstance(x,dict):
            identifiers = {v for k,v in x.items() if k.lower() in fields and isinstance(v,str) and ID.fullmatch(v)}
            if len(identifiers)==1:
                found.append(dict(document_id=next(iter(identifiers)),descriptors={
                    k:v[:320] for k,v in x.items() if k.lower() in metadata and isinstance(v,str)}))
            todo.extend(reversed(tuple(x.values())))
    return found


def classify(body,status,cutoff):
    if cutoff or status!=200:
        return dict(status='PARK_CATALOGUE_ACCESS',matches=[])
    try:
        matches = documents(json.loads(body))
    except (ValueError,RecursionError):
        return dict(status='PARK_CATALOGUE_FORMAT',matches=[])
    return dict(status='CATALOGUE_ID_READY' if len(matches)==1 else 'PARK_CATALOGUE_ID',matches=matches)


def qualify():
    body = b'{"rows":[{"documentId":"GKS-1005-fol","title":"owned test"},{"documentId":"AM-242-fol"}]}'
    assert classify(body,200,False)==dict(status='CATALOGUE_ID_READY',matches=[
        dict(document_id='GKS-1005-fol',descriptors=dict(documentId='GKS-1005-fol',title='owned test'))])
    assert classify(body,200,True)['status']=='PARK_CATALOGUE_ACCESS'
    assert classify(body,302,False)['status']=='PARK_CATALOGUE_ACCESS'
    assert classify(b'<html/>',200,False)['status']=='PARK_CATALOGUE_FORMAT'
    assert classify(b'{"rows":[]}',200,False)['status']=='PARK_CATALOGUE_ID'
    assert classify(b'[{"documentId":"1005-fol"},{"documentId":"GKS-1005-fol"}]',200,False)['status']=='PARK_CATALOGUE_ID'
    assert NoRedirect().redirect_request(None,None,302,None,None,None) is None


def worker():
    save(OUT/'network_intent.json',dict(url=URL,method='GET',attempt=1,redirects=False))
    opener = build_opener(NoRedirect)
    request = Request(URL,headers={'Accept':'application/json','User-Agent':'VoynichAI independent historical edition study'})
    try:
        response = opener.open(request,timeout=25)
    except HTTPError as error:
        response = error
    except (URLError,TimeoutError,OSError) as error:
        save(OUT/'response.json',dict(error_type=type(error).__name__,error=str(error),complete=False))
        return
    cutoff = False
    with response, (OUT/'response.bin').open('xb') as raw:
        save(OUT/'headers.json',dict(status=response.getcode(),final_url=response.geturl(),headers=list(response.headers.items())))
        assert response.geturl()==URL
        remaining = CAP
        while remaining:
            chunk = response.read(min(16384,remaining))
            if not chunk:
                break
            raw.write(chunk)
            remaining -= len(chunk)
        declared = response.headers.get('Content-Length','')
        if declared.isdecimal():
            cutoff = int(declared)!=CAP-remaining
        else:
            cutoff = not remaining
    save(OUT/'response.json',dict(complete=not cutoff,cutoff=cutoff))


def main():
    if sys.argv[1:]==['--owned']:
        qualify()
        print('OWNED_PASS')
        return
    commit = sys.argv[-1]
    reg = json.loads(REG.read_bytes())
    assert reg['url']==URL and reg['max_bytes']==CAP and reg['requests']==1
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==commit and len(commit)==40
    for path,digest in reg['bindings'].items():
        assert sha256((ROOT/path).read_bytes()).hexdigest()==digest
    for path in (CODE,PROTOCOL,REG.relative_to(ROOT).as_posix()):
        assert (ROOT/path).read_bytes()==subprocess.check_output(['git','show',f'{commit}:{path}'],cwd=ROOT)
    if '--worker' in sys.argv:
        worker()
        return
    save(OUT/'started.json',dict(freeze=commit,url=URL))
    timed_out = False
    try:
        code = subprocess.run([sys.executable,'-B',CODE,'--worker',commit],cwd=ROOT,timeout=60,check=False).returncode
    except subprocess.TimeoutExpired:
        timed_out,code = True,None
    body = (OUT/'response.bin').read_bytes() if (OUT/'response.bin').exists() else b''
    response = json.loads((OUT/'response.json').read_bytes()) if (OUT/'response.json').exists() else {}
    headers = json.loads((OUT/'headers.json').read_bytes()) if (OUT/'headers.json').exists() else {}
    result = classify(body,headers.get('status'),not response.get('complete') or code!=0 or timed_out)
    record = result|dict(freeze=commit,url=URL,http_status=headers.get('status'),timed_out=timed_out,
        worker_exit=code,response=response,body_bytes=len(body),sha256=sha256(body).hexdigest(),
        request_intent=(OUT/'network_intent.json').is_file(),catalogue_remaining=0)
    save(OUT/'complete.json',record)
    print(json.dumps(record,ensure_ascii=True))


if __name__=='__main__':
    main()
