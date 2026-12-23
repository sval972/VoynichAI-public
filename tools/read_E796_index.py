"""Prepare bounded chunks of the admitted index after terminal audit; no fetches."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text())
def payload(a):
    if a.get('P2')!='TREE_PAGE_SCHEMA_WITH_EMPTY_NODE_LABEL_ONLY' or not a.get('complete_index'):return None,'SCHEMA_NOT_READY'
    rows=[dict(kind='page',**r) for r in a['pages']]+[dict(kind='node',**r) for r in a['nodes']]
    text=json.dumps(rows,ensure_ascii=True,separators=(',',':'))
    if len(rows)>5000 or len(text)>400000:return None,'READING_BOUND_EXCEEDED'
    return text,None
def main():
    a=read('results/E796/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_LOCAL_EMPTY_NODE_INDEX'
    g=read('logs/storage_resume_2026_10_03/E796_independent_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    t,reason=payload(read('results/E796/v1/run/00_analysis.json'));directory=R/'results/E796/v1/index_reading';directory.mkdir(exist_ok=False)
    chunks=[]
    if t is not None:
        for start in range(0,len(t),8000):
            part=t[start:start+8000];p=directory/f'chunk_{len(chunks):03d}.txt'
            with p.open('x',encoding='utf8') as f:f.write(part)
            chunks.append(dict(index=len(chunks),path=p.relative_to(R).as_posix(),start_character=start,end_character=start+len(part),characters=len(part),sha256=hashlib.sha256(part.encode()).hexdigest()))
    plan=dict(utc=datetime.now(timezone.utc).isoformat(),after_terminal_audit=True,ready=t is not None,reason=reason,characters=len(t) if t is not None else None,chunks=chunks,source_index_path='results/E796/v1/run/00_analysis.json',source_index_sha256=hashlib.sha256((R/'results/E796/v1/run/00_analysis.json').read_bytes()).hexdigest(),index_payload_sha256=hashlib.sha256(t.encode()).hexdigest() if t is not None else None,no_page_image_or_body_request=True)
    with (directory/'plan.json').open('x',encoding='utf8') as f:json.dump(plan,f,indent=2);f.write('\n')
    print(json.dumps(dict(ready=plan['ready'],reason=reason,characters=plan['characters'],chunks=len(chunks))))
if __name__=='__main__':main()
