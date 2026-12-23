from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E798_contract import reading_payload
read=lambda p:json.loads((R/p).read_text())
def main():
    assert read('results/E798/v1/independent_audit.json')['status']=='PASS_SCOPED_BANDINI_DIGITIZER_METADATA'
    g=read('logs/storage_resume_2026_10_03/E798_independent_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
    path='results/E798/v1/run/ledger.json';t,reason=reading_payload(read(path));directory=R/'results/E798/v1/index_reading';directory.mkdir(exist_ok=False);chunks=[]
    if t is not None:
        for start in range(0,len(t),8000):
            part=t[start:start+8000];p=directory/f'chunk_{len(chunks):03d}.txt'
            with p.open('x',encoding='utf8') as f:f.write(part)
            chunks.append(dict(index=len(chunks),path=p.relative_to(R).as_posix(),start_character=start,end_character=start+len(part),characters=len(part),sha256=hashlib.sha256(part.encode()).hexdigest()))
    plan=dict(utc=datetime.now(timezone.utc).isoformat(),after_terminal_audit=True,ready=t is not None,reason=reason,characters=len(t) if t is not None else None,chunks=chunks,source_index_path=path,source_index_sha256=hashlib.sha256((R/path).read_bytes()).hexdigest(),index_payload_sha256=hashlib.sha256(t.encode()).hexdigest() if t is not None else None,no_file_or_body_download=True)
    with (directory/'plan.json').open('x',encoding='utf8') as f:json.dump(plan,f,indent=2);f.write('\n')
    print(json.dumps(dict(ready=plan['ready'],reason=reason,characters=plan['characters'],chunks=len(chunks))))
if __name__=='__main__':main()
