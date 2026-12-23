from pathlib import Path
import sys,os,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1011_common_v3 as io
def run(role,config,dest,owned=False):
 c=io.read(config)
 if owned:assert io.local(config).is_relative_to(io.local(io.BASE+'/qualification')) and io.local(dest).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.inputs();assert config==io.BASE+'/actual_config.json' and dest==io.BASE+'/run/'+role+'.json' and set(c)=={'inputs'}
 fault=c.get('faults',{}).get(role)
 if fault=='failure':return 17
 if fault=='missing':return 0
 if fault=='deadline':time.sleep(2)
 from importlib import import_module
 parser=import_module('tools.E1011_parser_'+role).parse
 ledger=dest[:-5]+'_ledger.jsonl';output=io.local(ledger);records=[];status='COMPLETE';error=None
 try:
  with output.open('xb') as stream:
   for index,e in enumerate(c['inputs'][role]):
    f=io.local(e['path']);assert type(e['ordinal']) is int and e['ordinal']==index and e['slot']==1 and f.stat().st_size==e['bytes']<=65536 and io.sha(e['path'])==e['SHA256']
    raw=f.read_bytes();v=parser(raw);assert len(raw)==e['bytes'] and io.sha(e['path'])==e['SHA256']
    record=dict(ordinal=index,source_SHA256=e['SHA256'],source_bytes=e['bytes'],parse=v);b=io.canonical(record)
    remaining=4*2**20-stream.tell();stream.write(b[:remaining+1])
    if len(b)>remaining:raise io.Bound('ledger_bytes')
    records.append(v)
  assert len(records)==8
 except (AssertionError,OSError,ValueError,io.Bound) as e:status='UNAVAILABLE';error=dict(kind=type(e).__name__,detail=str(e))
 if fault=='ledger_mutation':
  with output.open('ab') as f:f.write(b' ')
 if fault=='ledger_truncation':
  with output.open('r+b') as f:f.truncate(max(0,output.stat().st_size-1))
 grammatical=[v['grammar'] for v in records];primary=None if status!='COMPLETE' or None in grammatical else all(grammatical)
 summaries=[v['summary'] for v in records]
 secondary=None if primary is not True else all(s['field3_nonnegative'] and s['field3_nondecreasing'] and s['distinct_positive_within_block_gaps']>=2 for s in summaries)
 projection=dict(primary=primary,secondary=secondary,documents=[dict(ordinal=i,grammar=v['grammar'],summary=v['summary'],error=v['error']) for i,v in enumerate(records)])
 if fault=='disagreement':projection['secondary']='owned_fault'
 io.write(dest,dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),status=status,projection=projection,ledger=dict(path=ledger,bytes=output.stat().st_size,SHA256=io.sha(ledger)),private_error=error))
 return 0
if __name__=='__main__':sys.exit(run(sys.argv[1],sys.argv[2],sys.argv[3],len(sys.argv)==5 and sys.argv[4]=='OWNED'))
