from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E797_contract import reading_payload
from tools.E781_contract import strict_json
read=lambda p:json.loads((R/p).read_text())
def main():
    assert read('results/E797/v1/independent_audit.json')['status']=='PASS_SCOPED_LITERAL_WORK_METADATA_URL_RECORDS'
    g=read('logs/storage_resume_2026_10_03/E797_independent_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    base='results/E797/v1/run';ma=read(base+'/00_analysis.json') if (R/base/'00_analysis.json').exists() else {};ua=read(base+'/01_analysis.json') if (R/base/'01_analysis.json').exists() else None
    sources={};m=None;v=None
    for i,a in [(0,ma),(1,ua)]:
        if a and a.get('P1')=='COMPLETE_JSON_ENTITY_ONLY':
            path=f'data/raw/external_methods/E797/{i:02d}_entity.bin';body=(R/path).read_bytes();sources[path]=hashlib.sha256(body).hexdigest()
            if i==0:m=strict_json(body)
            elif a.get('P2')=='URL_ITEM_SCHEMA_ONLY':v=strict_json(body)
    t,reason=reading_payload(ma,m,ua,v);directory=R/'results/E797/v1/metadata_reading';directory.mkdir(exist_ok=False);chunks=[]
    if t is not None:
        with (directory/'payload.json').open('x',encoding='utf8') as f:f.write(t)
        for start in range(0,len(t),8000):
            part=t[start:start+8000];p=directory/f'chunk_{len(chunks):03d}.txt'
            with p.open('x',encoding='utf8') as f:f.write(part)
            chunks.append(dict(index=len(chunks),path=p.relative_to(R).as_posix(),start_character=start,end_character=start+len(part),characters=len(part),sha256=hashlib.sha256(part.encode()).hexdigest()))
    plan=dict(utc=datetime.now(timezone.utc).isoformat(),after_terminal_audit=True,ready=t is not None,reason=reason,characters=len(t) if t is not None else None,chunks=chunks,source_bindings=sources,source_index_path='results/E797/v1/metadata_reading/payload.json' if t is not None else None,source_index_sha256=hashlib.sha256(t.encode()).hexdigest() if t is not None else None,index_payload_sha256=hashlib.sha256(t.encode()).hexdigest() if t is not None else None,no_page_image_or_body_request=True,destinations_followed=0)
    with (directory/'plan.json').open('x',encoding='utf8') as f:json.dump(plan,f,indent=2);f.write('\n')
    print(json.dumps(dict(ready=plan['ready'],reason=reason,characters=plan['characters'],chunks=len(chunks))))
if __name__=='__main__':main()
