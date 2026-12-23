"""Deterministic fixed-cap index walk with separately audited received entities."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
from PIL import Image
import sys,json,hashlib,subprocess,time
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
from src.corpus.inert_html_document import decode_document,DocumentNotReady
from src.corpus.word_note_selector import select_word_note
def dump(p,obj):
    with (root/p).open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2,ensure_ascii=False);f.write('\n')
def verify():
    for name in ['E753_preregistration.json','E753_code_freeze.json']:
        for p,h in json.loads((root/'data/metadata'/name).read_text())['bindings'].items():
            assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def get_entity(url,ordinal,kind):
    cap=131072 if kind=='HTML' else 524288
    destination=root/f'data/raw/external_methods/E753/{ordinal:02d}_{kind}.bin'
    r=dict(utc=datetime.now(timezone.utc).isoformat(),url=url,GETs=1,kind=kind,
           byte_cap=cap,error=None,body_path=None)
    try:
        q=Request(url,headers={'User-Agent':'VoynichAI bounded source research','Accept':'text/html' if kind=='HTML' else 'image/gif,image/png,image/jpeg','Accept-Encoding':'identity'})
        try:response=build_opener(NoRedirect()).open(q,timeout=45)
        except HTTPError as e:response=e
        with response:
            length=response.headers.get('Content-Length')
            r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),
                     content_type=response.headers.get_content_type(),declared_charset=response.headers.get_content_charset())
            r['stream']=retain_http_entity(response,destination,byte_cap=cap,expected_length=int(length) if length else None)
        r.update(body_path=destination.relative_to(root).as_posix(),bytes=destination.stat().st_size,
                 sha256=hashlib.sha256(destination.read_bytes()).hexdigest())
    except Exception as e:
        r['error']=repr(e);dump(f'data/raw/external_methods/E753/{ordinal:02d}_outer_error.json',exception_graph(e))
        if destination.exists():r.update(body_path=destination.relative_to(root).as_posix(),bytes=destination.stat().st_size,sha256=hashlib.sha256(destination.read_bytes()).hexdigest())
    receipt=f'results/E753/v1/{ordinal:02d}_{kind}_receipt.json';dump(receipt,r)
    audit_process=subprocess.run([sys.executable,'-X','utf8',str(root/'tools/audit_E753_entity.py'),receipt],cwd=root,capture_output=True,text=True,timeout=15)
    dump(f'logs/E753_entity_audit_{ordinal:02d}.json',dict(returncode=audit_process.returncode,stdout=audit_process.stdout,stderr=audit_process.stderr))
    assert audit_process.returncode==0
    audit=json.loads((root/receipt).with_name(Path(receipt).stem+'_audit.json').read_text())
    return r,audit
def worker():
    verify();(root/'results/E753/v1').mkdir(parents=True,exist_ok=False)
    (root/'data/raw/external_methods/E753').mkdir(parents=True,exist_ok=False)
    url='http://www.martinellus.de/snt2/notae/capita.htm';visited=[];pages=[];selected=None;reason=None;records=[];image=None
    for ordinal in range(1,5):
        r,a=get_entity(url,ordinal,'HTML');records.append(r)
        if a['admission']!='PASS':reason='TECHNICAL_ADMISSION_NOT_READY';break
        body=(root/r['body_path']).read_bytes()
        try:decoded=decode_document(body,r['declared_charset'])
        except DocumentNotReady as exc:
            reason='DECODE_NOT_READY';dump(f'results/E753/v1/{ordinal:02d}_decode_failure.json',dict(error=str(exc),source=r['body_path']));break
        visited.append(url);selection=select_word_note(decoded['text'],url,visited=visited)
        page=dict(utc=datetime.now(timezone.utc).isoformat(),url=url,source=r['body_path'],source_sha256=r['sha256'],decoded=decoded,selection=selection)
        path=f'results/E753/v1/{ordinal:02d}_page_freeze.json';dump(path,page);pages.append(path)
        if selection['selected'] is not None:
            selected=dict(page_freeze=path,**selection['selected']);break
        if selection['next_url'] is None:reason='NO_FORWARD_ELIGIBLE_LINK';break
        url=selection['next_url']
    if selected:
        dump('results/E753/v1/selected_row_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_image_GET=True,selected=selected))
        r,a=get_entity(selected['image_url'],len(records)+1,'IMAGE');records.append(r)
        if a['admission']=='PASS':
            try:
                with Image.open(root/r['body_path']) as im:
                    assert im.format in ['GIF','PNG','JPEG'] and getattr(im,'n_frames',1)==1
                    assert 0<im.width<=2048 and 0<im.height<=2048
                    rgba=im.convert('RGBA');rgba.load();dest=root/'results/E753/v1/view.png'
                    with dest.open('xb') as f:rgba.save(f,format='PNG')
                    image=dict(source=r['body_path'],format=im.format,width=im.width,height=im.height,
                               source_sha256=r['sha256'],rgba_sha256=hashlib.sha256(rgba.tobytes()).hexdigest(),
                               view_path=dest.relative_to(root).as_posix(),view_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),views_used=0)
            except Exception as exc:reason='IMAGE_NOT_READY';dump('results/E753/v1/image_decode_failure.json',dict(error=repr(exc)))
        else:reason='IMAGE_ADMISSION_NOT_READY'
    elif reason is None:reason='NO_COMPLETE_ROW_AT_HTML_CAP'
    summary=dict(utc=datetime.now(timezone.utc).isoformat(),HTML_GETs=sum(r['kind']=='HTML' for r in records),
                 image_GETs=sum(r['kind']=='IMAGE' for r in records),source_bytes=sum(r.get('bytes',0) for r in records),
                 page_freezes=pages,selected=selected,image=image,stop_reason=reason,
                 no_source_or_branch_rescue=True,source_role='KNOWN_SCRIPT_TRAIN_DEVELOPMENT',
                 native_or_protected_body=False,scope_acquisition_finished=True)
    dump('results/E753/v1/acquisition_summary.json',summary);print(json.dumps(summary,ensure_ascii=False),flush=True)
def main():
    verify();start=time.perf_counter()
    try:
        p=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--worker'],cwd=root,capture_output=True,text=True,timeout=180)
        r=dict(utc=datetime.now(timezone.utc).isoformat(),timeout=False,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr,seconds=time.perf_counter()-start)
    except subprocess.TimeoutExpired as e:r=dict(utc=datetime.now(timezone.utc).isoformat(),timeout=True,stdout=repr(e.stdout),stderr=repr(e.stderr),seconds=time.perf_counter()-start,positive_gate=False)
    dump('logs/E753_acquisition_supervisor.json',r);print(json.dumps(r),flush=True)
    if r['timeout'] or r['returncode']!=0:raise SystemExit(2)
if __name__=='__main__':worker() if '--worker' in sys.argv else main()
