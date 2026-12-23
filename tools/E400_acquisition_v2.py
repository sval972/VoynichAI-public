from pathlib import Path
from urllib.parse import urlsplit,urljoin
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError,URLError
from datetime import datetime,timezone
import time,re,json,hashlib
WHEEL='pyarrow-20.0.0-cp313-cp313-win_amd64.whl'
def wheel_metadata(obj):
    if obj.get('info',{}).get('version')!='20.0.0':raise ValueError('Wrong package version')
    a=[r for r in obj.get('urls',[]) if r.get('filename')==WHEEL]
    if len(a)!=1:raise ValueError('Missing or duplicate wheel')
    w=a[0];u=urlsplit(w.get('url',''));h=w.get('digests',{}).get('sha256','');n=w.get('size')
    if u.scheme!='https' or u.hostname!='files.pythonhosted.org' or u.username or u.password or not u.path.endswith('/'+WHEEL):raise ValueError('Unexpected wheel host/path')
    if not re.fullmatch('[0-9a-f]{64}',h) or type(n) is not int or not 0<n<=67108864:raise ValueError('Invalid digest/size')
    return dict(url=w['url'],sha256=h,size=n,filename=WHEEL)
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
def allowed(url):
    u=urlsplit(url);h=u.hostname or ''
    return u.scheme=='https' and not(u.username or u.password) and ((h=='pypi.org' and u.path=='/pypi/pyarrow/20.0.0/json' and not u.query) or h in ['huggingface.co','files.pythonhosted.org'] or h.endswith('.huggingface.co') or h.endswith('.hf.co'))
def transfer(url,path,cap,expected_revision=None,max_redirects=4,deadline=300):
    path=Path(path);assert not path.exists();path.parent.mkdir(parents=True,exist_ok=True)
    chain=[];error=None;start=time.perf_counter();total=0;digest=hashlib.sha256();complete=False;expected_server_digest=None
    with path.open('xb') as out:
        for step in range(max_redirects+1):
            if not allowed(url):error='UNAPPROVED_REDIRECT_HOST';break
            try:
                try:r=build_opener(NoRedirect()).open(Request(url,headers={'User-Agent':'VoynichAI personal research source preservation'}),timeout=30)
                except HTTPError as e:r=e
            except (URLError,TimeoutError) as e:error=type(e).__name__+': '+str(e);break
            with r:
                heads={k:r.headers[k] for k in ['Content-Type','Content-Length','Date','Location','X-Repo-Commit','X-Linked-Etag','X-Xet-Hash','ETag'] if k in r.headers}
                rec=dict(url=url,status=r.code,public_headers=heads,utc=datetime.now(timezone.utc).isoformat());chain.append(rec)
                if step==0 and expected_revision is not None and heads.get('X-Repo-Commit')!=expected_revision:error='REPOSITORY_REVISION_MISMATCH_OR_ABSENT';break
                if step==0:
                    x=heads.get('X-Linked-Etag','').strip('"')
                    if re.fullmatch('[0-9a-f]{64}',x):expected_server_digest=x
                if r.code in [301,302,303,307,308]:
                    if step==max_redirects or 'Location' not in heads:error='REDIRECT_LIMIT_OR_MISSING_LOCATION';break
                    url=urljoin(url,heads['Location']);continue
                if r.code!=200:error='HTTP_'+str(r.code);break
                try:
                    while True:
                        if time.perf_counter()-start>deadline:error='TRANSFER_DEADLINE';break
                        chunk=r.read(min(1048576,cap+1-total))
                        if not chunk:complete=True;break
                        out.write(chunk);digest.update(chunk);total+=len(chunk)
                        if total>cap:error='BODY_CAP';break
                except (URLError,TimeoutError) as e:error=type(e).__name__+': '+str(e)
                break
    return dict(chain=chain,path=path.as_posix(),bytes=total,sha256=digest.hexdigest(),expected_server_sha256=expected_server_digest,complete=complete,error=error,seconds=time.perf_counter()-start)
def projection_fixture(root):
    import pyarrow as pa,pyarrow.parquet as pq
    p=Path(root)/'synthetic_projection.parquet';assert not p.exists()
    table=pa.table(dict(id=['s0','s1'],role=['TRAIN','FINAL'],text=['SENTINEL_NOT_REQUESTED_A','SENTINEL_NOT_REQUESTED_B'],im=[b'NOT_AN_IMAGE_A',b'NOT_AN_IMAGE_B']))
    pq.write_table(table,p,row_group_size=1)
    f=pq.ParquetFile(p);requested=['id','role'];seen=[]
    for i in range(f.num_row_groups):
        z=f.read_row_group(i,columns=requested);assert z.column_names==requested;seen.extend(z.to_pylist())
    assert seen==[dict(id='s0',role='TRAIN'),dict(id='s1',role='FINAL')]
    return dict(status='pass',requested_columns=requested,returned_columns=requested,row_groups=f.num_row_groups,synthetic_only=True,no_real_rows_read=True)
