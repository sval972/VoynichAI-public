from pathlib import Path
import sys,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1037_io as io
def run(role,config,dest,owned=False):
 c=io.read(config);problem=c['problem'];fault=c.get('faults',{}).get(role)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert c==dict(problem=io.read(io.SPEC)) and config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json'
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 before=io.sha(problem['archive']['path']);status='COMPLETE';records=files=terminals=None;error=None
 try:
  from importlib import import_module
  records,files,terminals=import_module('tools.E1037_extract_'+role).project(problem,str(Path(dest).parent.as_posix())+'/'+role+'_payload',owned)
 except Exception as e:status='CONTRACT_REFUSAL';error=type(e).__name__
 finally:after=io.sha(problem['archive']['path']);same=before==after==problem['archive']['SHA256']
 projection=None if records is None else dict(complete_members=len(records),measured_total_bytes=sum(r['measured_bytes']for r in records),all_declared_sizes_CRCs_match=all(r['matches_declared_size_CRC']for r in records),primary=all(r['matches_declared_size_CRC']for r in records),text_or_record_parses=0,source_payload_human_views=0)
 if fault=='disagreement' and projection is not None:projection=dict(projection,primary='OWNED_FAULT')
 path=dest[:-5]+'_ledger.jsonl';raw=io.canonical(dict(records=records,projection=projection));assert len(raw)<=65536;io.local(path).open('xb').write(raw)
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,ledger=dict(path=path,bytes=len(raw),SHA256=io.sha(path)),files=files,native_terminals=terminals,archive_identity_after=same,private_error=error));return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
