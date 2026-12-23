"""Separate source/byte implementation. Does not import the new producer or parse PDF."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E799_reference import select,initial,decision
from tools.E798_reference import metadata
B='results/E799/v1/admission';RAW='data/raw/external_methods/E799'
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def digest(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def check_super(stem):
    x=read(stem+'_supervisor.json');launch=read(stem+'_launch.json');assert x['child_ended'] and x['child_pid']==launch['child_pid'] and x['parent_pid']==launch['parent_pid'] and x['command']==launch['command']
    for label in ['stdout','stderr']:
        row=x[label+'_raw'];assert digest(row['path'])==row['sha256'] and (R/row['path']).stat().st_size==row['bytes']
    return x
def main():
    bindings={}
    for name in ['preregistration','code_freeze']:
        for p,h in read('data/metadata/E799_'+name+'.json')['bindings'].items():assert digest(p)==h,p;bindings[p]=h
    rows=[]
    for old in read('results/E798/v1/independent_audit.json')['requests']:
        if old['index']>=2:
            p=f"data/raw/external_methods/E798/{old['index']:02}_entity.bin";raw=json.loads((R/p).read_bytes());rows.append(dict(index=old['index'],identifier=old['identifier'],analysis=metadata(raw,old['identifier'])))
    s=select(rows);assert s==read(B+'/selection.json');reg=read('data/metadata/E799_preregistration.json');assert s['entry']==reg['metadata_file_entry']
    n=read(B+'/network_summary.json')['planned_requests'];assert n in [1,2];url=initial(s);results=[];ready=False;source=None
    for i in range(n):
        stem=B+f'/{i:02}_network';sup=check_super(stem);start=read(B+f'/{i:02}_network_start.json');assert start['pid']==sup['child_pid'] and start['url']==url and start['index']==i
        receipt=R/B/f'{i:02}_receipt.json'
        if not receipt.exists():
            assert sup['timeout'] or sup['returncode']!=0;results.append(dict(index=i,incomplete_child=True));break
        r=read(receipt.relative_to(R));body=b''
        assert r['url']==url and r['method']=='GET' and r['GET_attempts']==1 and r['headers_sent']['Accept-Encoding']=='identity' and r['proxy_handler']=='EMPTY_DIRECT_NO_PROXY' and r['credentials_or_cookies'] is False
        if r['body_path']:
            assert r['body_path']==RAW+f'/{i:02}_entity.bin';body=(R/r['body_path']).read_bytes();assert len(body)==r['bytes'] and hashlib.sha256(body).hexdigest()==r['sha256'];bindings[r['body_path']]=r['sha256']
        d=decision(r,body,s,url);assert d==read(B+f'/{i:02}_decision.json');results.append(dict(index=i,url=url,decision=d,bytes=len(body)))
        if sup['timeout'] or sup['returncode']!=0:assert not d['PDF_entity_ready'];break
        if d['PDF_entity_ready']:assert i==n-1;ready=True;source=r['body_path'];break
        if i<n-1:assert d['redirect_target'] and not d['access_or_challenge_stop'];url=d['redirect_target']
    for p in (R/B).rglob('*'):
        if p.is_file():bindings[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    out=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_ENTITY_PROVENANCE',PDF_ready=ready,source_path=source,requests=results,bindings=bindings,before_any_PDF_parser=True,no_retry_or_repair=True)
    with (R/B/'entity_audit.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps(dict(status=out['status'],PDF_ready=ready,requests=n)))
if __name__=='__main__':main()
