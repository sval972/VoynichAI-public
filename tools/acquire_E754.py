"""Exact metadata/PDF admission, with separately audited entity bytes."""
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
import sys,json,hashlib,subprocess,time,shutil,re
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from src.corpus.http_entity_retention import retain_http_entity,exception_graph
from src.corpus.inert_html_document import decode_document,DocumentNotReady
from src.corpus.article_pdf_route import select_pdf_route
def dump(p,obj):
    with (root/p).open('x',encoding='utf-8') as f:json.dump(obj,f,indent=2,ensure_ascii=False);f.write('\n')
def verify():
    for name in ['E754_preregistration.json','E754_code_freeze.json']:
        for p,h in json.loads((root/'data/metadata'/name).read_text())['bindings'].items():
            assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def get_entity(url,ordinal,kind):
    cap=524288 if kind=='HTML' else 16777216
    dest=root/f'data/raw/external_methods/E754/{ordinal:02d}_{kind}.bin'
    r=dict(utc=datetime.now(timezone.utc).isoformat(),url=url,kind=kind,GETs=1,byte_cap=cap,error=None,body_path=None)
    try:
        request=Request(url,headers={'User-Agent':'VoynichAI bounded source research','Accept':'text/html' if kind=='HTML' else 'application/pdf','Accept-Encoding':'identity'})
        try:response=build_opener(NoRedirect()).open(request,timeout=45)
        except HTTPError as exc:response=exc
        with response:
            length=response.headers.get('Content-Length')
            r.update(status=response.status,resolved_url=response.geturl(),headers=list(response.headers.items()),
                     content_type=response.headers.get_content_type(),declared_charset=response.headers.get_content_charset())
            r['stream']=retain_http_entity(response,dest,byte_cap=cap,expected_length=int(length) if length else None)
        r.update(body_path=dest.relative_to(root).as_posix(),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    except Exception as exc:
        r['error']=repr(exc);dump(f'data/raw/external_methods/E754/{ordinal:02d}_outer_error.json',exception_graph(exc))
        if dest.exists():r.update(body_path=dest.relative_to(root).as_posix(),bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    receipt=f'results/E754/v1/{ordinal:02d}_{kind}_receipt.json';dump(receipt,r)
    audit=subprocess.run([sys.executable,'-X','utf8',str(root/'tools/audit_E754_entity.py'),receipt],cwd=root,capture_output=True,text=True,timeout=20)
    dump(f'logs/E754_entity_audit_{ordinal:02d}.json',dict(returncode=audit.returncode,stdout=audit.stdout,stderr=audit.stderr));assert audit.returncode==0
    return r,json.loads((root/receipt).with_name(Path(receipt).stem+'_audit.json').read_text())
def worker():
    verify();(root/'results/E754/v1').mkdir(parents=True,exist_ok=False)
    (root/'data/raw/external_methods/E754').mkdir(parents=True,exist_ok=False)
    initial='https://www.persee.fr/doc/scrip_0036-9772_2008_num_62_1_3985'
    received,audit=get_entity(initial,1,'HTML');records=[received];route=None;pdf=None;reason=None;metadata=None
    if audit['admission']!='PASS':reason='HTML_ADMISSION_NOT_READY'
    else:
        try:
            decoded=decode_document((root/received['body_path']).read_bytes(),received['declared_charset'])
            metadata=select_pdf_route(decoded['text'],initial)
            freeze=dict(utc=datetime.now(timezone.utc).isoformat(),source=received['body_path'],sha256=received['sha256'],
                        encoding={k:v for k,v in decoded.items() if k!='text'},metadata=metadata,before_optional_PDF_GET=True,
                        article_argument_or_examples_reviewed=False)
            dump('results/E754/v1/delivery_metadata_freeze.json',freeze)
            if not metadata['identity_qualified']:reason='SOURCE_IDENTITY_NOT_READY'
            elif metadata['selected'] is None:reason='NO_LITERAL_QUALIFIED_PDF_ROUTE'
            else:route=metadata['selected']['resolved_url']
        except DocumentNotReady as exc:reason='STRICT_DECODE_NOT_READY';dump('results/E754/v1/decode_failure.json',dict(error=str(exc)))
    if route:
        received,audit=get_entity(route,2,'PDF');records.append(received)
        if audit['admission']!='PASS':reason='PDF_ADMISSION_NOT_READY'
        else:
            executable=shutil.which('pdfinfo');assert executable
            check=subprocess.run([executable,str(root/received['body_path'])],cwd=root,capture_output=True,text=True,timeout=20)
            dump('results/E754/v1/pdfinfo_receipt.json',dict(returncode=check.returncode,stdout=check.stdout,stderr=check.stderr,executable=executable))
            match=re.search(r'^Pages:\s*([0-9]+)\s*$',check.stdout,re.M)
            if check.returncode!=0 or match is None:reason='PDF_PAGECOUNT_NOT_READY'
            else:
                pages=int(match[1]);pdf=dict(source=received['body_path'],sha256=received['sha256'],pages=pages,
                                           qualified_pagecount=pages in [28,29],content_unread=True)
                if pages not in [28,29]:reason='INDETERMINATE_UNEXPECTED_PAGECOUNT'
    summary=dict(utc=datetime.now(timezone.utc).isoformat(),GETs=len(records),source_bytes=sum(r.get('bytes',0) for r in records),
                 route=route,PDF=pdf,stop_reason=reason,P1='PASS_DELIVERY_METADATA_ONLY' if route else 'NOT_READY',
                 P2=('PASS_ADMISSION_ONLY' if pdf['qualified_pagecount'] else 'INDETERMINATE_UNEXPECTED_PAGECOUNT') if pdf else 'NOT_READY',
                 full_content_read=False,page_or_image_views=0,no_native_or_protected_body=True,acquisition_finished=True)
    dump('results/E754/v1/acquisition_summary.json',summary);print(json.dumps(summary),flush=True)
def main():
    verify();start=time.perf_counter()
    try:
        p=subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).resolve()),'--worker'],cwd=root,capture_output=True,text=True,timeout=120)
        r=dict(utc=datetime.now(timezone.utc).isoformat(),timeout=False,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr,seconds=time.perf_counter()-start)
    except subprocess.TimeoutExpired as exc:r=dict(utc=datetime.now(timezone.utc).isoformat(),timeout=True,stdout=repr(exc.stdout),stderr=repr(exc.stderr),seconds=time.perf_counter()-start,positive_gate=False)
    dump('logs/E754_acquisition_supervisor.json',r);print(json.dumps(r),flush=True)
    if r['timeout'] or r['returncode']!=0:raise SystemExit(2)
if __name__=='__main__':worker() if '--worker' in sys.argv else main()
