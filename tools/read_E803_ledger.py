from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E803_io as io
from tools.E803_contract import payload
def main():
 a=io.read('results/E803/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_WILLIS_PRIMARY_CATALOGUE_RECORDS'
 g=io.read('logs/storage_resume_2026_10_03/OP_E803_final_audit_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
 path=io.BASE+'/ledger.json';text,reason=payload(io.read(path));base=io.local('results/E803/v1/catalogue_reading');base.mkdir(exist_ok=False);chunks=[]
 if text is not None:
  for start in range(0,len(text),6000):
   part=text[start:start+6000];p=base/f'chunk_{len(chunks):03d}.txt'
   with p.open('x',encoding='utf8',newline='\n') as f:f.write(part)
   chunks.append(dict(index=len(chunks),path=p.relative_to(io.R).as_posix(),start_character=start,end_character=start+len(part),characters=len(part),sha256=hashlib.sha256(part.encode()).hexdigest()))
 io.write('results/E803/v1/catalogue_reading/plan.json',dict(utc=io.now(),after_terminal_audit=True,ready=text is not None,reason=reason,characters=len(text) if text is not None else None,chunks=chunks,source_path=path,source_sha256=io.sha(path),payload_sha256=hashlib.sha256(text.encode()).hexdigest() if text is not None else None))
 print(json.dumps(dict(ready=text is not None,reason=reason,characters=len(text) if text is not None else None,chunks=len(chunks))))
if __name__=='__main__':main()
